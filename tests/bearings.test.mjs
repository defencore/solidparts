import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { test } from 'node:test'
import { strFromU8, unzipSync } from 'fflate'
import { createIndex, matchingVariant, search } from '../src/model.ts'
import { collect } from '../tools/catalog.mjs'

const {catalog} = await collect()
const index = createIndex(catalog)
const families = catalog.items.filter(p => p.family === 'bearing')

async function openModel(part, path, code) {
  const file = join('catalog', part.group, path.slice('data/'.length))
  const doc = JSON.parse(strFromU8(unzipSync(await readFile(file))['document.json']))
  const values = Object.fromEntries(doc.params.map(p => [p.name, p.expr]))
  const table = doc.configs
  assert.equal(table.active, code, file)
  assert.equal(table.rows.length, part.variants.length, file)
  assert.deepEqual(table.rows.find(r => r.name === code)?.cells,
    table.columns.map(col => values[col.param]), file)
  return values
}

test('bearing numbers select the exact native model, envelope and housing tool', async () => {
  const numbers = new Set()
  assert.ok(families.length >= 14)
  for (const part of families) {
    for (const v of part.variants) {
      const number = v.options['Bearing number']
      assert.ok(number && !numbers.has(number), number)
      numbers.add(number)
      const result = search(index, {q:number})[0]
      assert.equal(result?.item.id, part.id, number)
      assert.equal(result.variant.id, v.id, number)
      const params = await openModel(part, v.model, number)
      assert.equal(params.Bore, v.specs.Bore)
      assert.equal(params.OuterDiameter, v.specs['Outside diameter'])
      assert.equal(params.Width, v.specs.Width)
      assert.ok(parseFloat(params.Bore) > 0 && parseFloat(params.OuterDiameter) > parseFloat(params.Bore))
      assert.equal(v.edit.rows, part.variants.length)
      for (const key of ['Bore', 'OuterDiameter', 'Width']) assert.ok(v.edit.names.includes(key), v.model)
      if (part.id.includes('thrust')) {
        assert.equal(v.seat['Axial space'], params.Width)
      } else {
        const tool = await openModel(part, v.seatModel, number)
        assert.equal(tool.SeatDiameter, params.OuterDiameter)
        assert.equal(tool.SeatDepth, params.CupWidth || params.RingWidth || params.Width)
        assert.equal(parseFloat(tool.DiameterAllowance), 0)
      }
    }
  }
  assert.ok(numbers.size >= 350)
})

test('bearing lookup supports ordered dimensions, suffixes, fractional sizes and legacy URLs', () => {
  for (const [q, part, id] of [
    ['підшипник 608', 'ball-bearing', '608'],
    ['8 × 22 × 7', 'ball-bearing', '608'],
    ['608 2Z', 'shielded-ball-bearing', '608zz'],
    ['608-2RS', 'sealed-ball-bearing', '6082rs'],
    ['NU 206', 'cylindrical-roller-bearing', 'nu206'],
    ['LM 8 UU', 'linear-ball-bearing', 'lm8uu'],
    ['GE 20 ES', 'spherical-plain-bearing', 'ge20es'],
    ['AXK 1528', 'needle-thrust-bearing', 'd15'],
    ['F8-16M', 'thrust-ball-bearing', 'd8'],
    ['голчастий Ø3 × 6,5 × 6', 'drawn-cup-needle-bearing', 'hk0306'],
    ['1x3x1', 'miniature-ball-bearing', '681'],
    ['200х360х58', 'cylindrical-roller-bearing', 'nu240'],
  ]) {
    const hit = search(index, {q})[0]
    assert.equal(hit?.item.id, part, q)
    assert.equal(hit.variant.id, id, q)
  }
  assert.deepEqual(search(index, {q:'підшипник 22×8×7'}), [])
  const hits = search(index, {group:'motion/bearings', bore:'20 mm',outside:'47 mm',width:'14 mm'})
  assert.ok(hits.some(x => x.variant.id === '6204'))
  const target = families.find(p => p.id === 'ball-bearing')
  assert.equal(matchingVariant(target, {Bore:'20 mm','Outside diameter':'47 mm',Width:'14 mm'}).id, '6204')
})
