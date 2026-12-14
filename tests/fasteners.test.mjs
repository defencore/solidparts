import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { test } from 'node:test'
import { strFromU8, unzipSync } from 'fflate'
import { createIndex, matchingVariant, search } from '../src/model.ts'
import { collect } from '../tools/catalog.mjs'

const { catalog } = await collect()
const index = createIndex(catalog)
const items = new Map(catalog.items.map(item => [item.id, item]))
const strip = items.get('pilot-test-strip')

function checkSize(mm, expected, url) {
  assert.ok(Math.abs(mm - parseFloat(expected)) < 1e-5, url + ': ' + mm + ' mm vs ' + expected)
}

function source(item, url) {
  const base = 'data/' + item.id + '/'
  assert.ok(url?.startsWith(base), url)
  return readFile(join('catalog', item.group, item.id, url.slice(base.length)))
}

async function parameters(item, url) {
  const files = unzipSync(await source(item, url), { filter: f => f.name === 'document.json' })
  const { params, configs } = JSON.parse(strFromU8(files['document.json']))
  const values = Object.fromEntries(params.map(p => [p.name, p.expr]))
  const active = configs.rows.find(row => row.name === configs.active)
  assert.deepEqual(active?.cells, configs.columns.map(col => values[col.param]), url)
  assert.ok(configs.rows.length >= item.variants.length, url)
  return values
}

test('ISO designations and Ukrainian names select the requested fastener and size', () => {
  const cases = [
    ['ISO1207 M3x10', 'slotted-cheese-head', 'm3-10'],
    ['ISO 1580 M5x16', 'slotted-pan-head', 'm5-16'],
    ['ISO 2009 M6×20', 'slotted-countersunk', 'm6-20'],
    ['ISO 7380-2 M4x12', 'flanged-button-head', 'm4-12'],
    ['гвинт з буртиком М3х10', 'flanged-button-head', 'm3-10'],
    ['висока гайка М10', 'high-hex-nut', 'm10'],
    ['тонка гайка без фаски M4', 'unchamfered-hex-nut', 'm4'],
    ['гайка з нейлоновою вставкою M8', 'nylon-lock-nut', 'm8'],
    ['саморіз фланець 4×16', 'plastic-washer-head', 'd4-16'],
    ['тестова планка 3,5', 'pilot-test-strip', 'd3p5']
  ]
  for (const [q, id, size] of cases) {
    const hit = search(index, { q })[0]
    assert.equal(hit?.item.id, id, q)
    assert.equal(hit.variant.id, size, q)
  }
  const hits = search(index, { q: 'саморіз 2,5х8' })
  assert.deepEqual(hits.map(h => h.item.id).sort(), ['plastic-pan-head', 'plastic-washer-head'])
  for (const hit of hits) assert.equal(hit.variant.id, 'd2p5-8')
  assert.deepEqual(search(index, { q: 'саморіз 3×99' }), [])
})

test('ISO nuts and pocket tools open with matching nominal sizes and clearances', async () => {
  for (const [standard, id, sizes] of [
    ['ISO 4033', 'high-hex-nut', [5, 6, 8, 10, 12]],
    ['ISO 4036', 'unchamfered-hex-nut', [3, 4, 5, 6, 8, 10]],
    ['ISO 7040', 'nylon-lock-nut', [3, 4, 5, 6, 8, 10, 12]],
    ['ISO 10511', 'thin-nylon-lock-nut', [3, 4, 5, 6, 8, 10, 12]]
  ]) {
    const item = items.get(id)
    assert.equal(item.standard, standard)
    for (const d of sizes) {
      const v = matchingVariant(item, { Thread: 'M' + d })
      assert.equal(v.options.Thread, 'M' + d, standard)
      const nut = await parameters(item, v.model)
      const tool = await parameters(item, v.seatModel)
      assert.equal(nut.Nominal, d + ' mm')
      assert.equal(nut.Width, v.specs['Across flats'])
      assert.equal(nut.Height, v.specs.Height)
      assert.equal(tool.Width, nut.Width)
      assert.equal(tool.Height, nut.Height)
      assert.equal(tool.Bore, v.seat['Clearance hole'])
      checkSize(parseFloat(tool.Width) + parseFloat(tool.Play), v.seat['Pocket across flats'], v.seatModel)
      checkSize(parseFloat(tool.Height) + parseFloat(tool.Recess), v.seat['Pocket depth'], v.seatModel)
      if (id.includes('nylon')) assert.equal(v.specs.Insert, 'Nylon')
    }
  }
})

test('self-tapping screws, pilot tools and kits match the same printable trial sizes', async () => {
  for (const id of ['plastic-pan-head', 'plastic-washer-head']) {
    const item = items.get(id)
    assert.equal(item.family, 'plastic-screw')
    for (const v of item.variants) {
      const screw = await parameters(item, v.model)
      const kit = await parameters(item, v.kitModel)
      const pilot = await parameters(item, v.seatModel)
      for (const part of [screw, kit, pilot]) {
        assert.equal(part.Nominal, v.options.Diameter, v.model)
        assert.equal(part.Length, v.options.Length, v.model)
        assert.equal(part.Pitch, v.specs.Pitch, v.model)
      }
      assert.equal(screw.CoreDiameter, v.specs['Core diameter'])
      assert.equal(screw.HeadHeight, v.specs['Head height'])
      assert.equal(kit.PilotDiameter, pilot.PilotDiameter)
      assert.equal(kit.PilotDepth, pilot.PilotDepth)
      const grip = parseFloat(v.seat['Clamped thickness'])
      checkSize(parseFloat(screw.Length) - grip + parseFloat(screw.Pitch), v.seat['Pilot depth'], v.seatModel)
      const trial = matchingVariant(strip, v.options)
      assert.equal(trial.options.Diameter, v.options.Diameter)
      assert.equal(trial.specs['Clipped end (80%)'], v.seat['Trial pilot'])
      assert.equal(trial.specs['Far end (85%)'], v.seat['Larger trial'])
      assert.equal(trial.specs['Boss diameter'], v.seat['Boss diameter (example)'])
    }
  }
})

test('binary STL trial holes match the native strip, smallest at the clipped corner', async () => {
  for (const d of [2, 2.5, 3, 3.5, 4]) {
    const v = matchingVariant(strip, { Diameter: d + ' mm' })
    const part = await parameters(strip, v.model)
    assert.equal(part.Nominal, d + ' mm')
    assert.equal(part.Depth, v.specs['Hole depth'])
    assert.equal(part.Floor, v.specs.Floor)
    assert.equal(v.printModel, 'data/pilot-test-strip/print/' + v.id + '.stl')
    const stl = await source(strip, v.printModel)
    assert.equal(stl.length, 84 + stl.readUInt32LE(80) * 50)
    const bores = [Infinity, Infinity, Infinity]
    let corner = Infinity, bottom = Infinity, top = -Infinity
    for (let i = 84; i < stl.length; i += 50) {
      for (let j = i + 12; j < i + 48; j += 12) {
        const x = stl.readFloatLE(j), y = stl.readFloatLE(j + 4), z = stl.readFloatLE(j + 8)
        corner = Math.min(corner, x + y)
        bottom = Math.min(bottom, z)
        top = Math.max(top, z)
        // Above the floor, the nearest vertices to each axis lie on the pilot wall.
        if (z <= parseFloat(part.Floor) + 1e-5) continue
        for (const k of [0, 1, 2]) {
          bores[k] = Math.min(bores[k], 2 * Math.hypot(x - (k - 1) * 3 * d, y))
        }
      }
    }
    assert.equal(corner, -5 * d)
    assert.equal(bottom, 0)
    checkSize(top, v.specs.Height, v.printModel)
    const labels = ['Clipped end (80%)', 'Middle (82.5%)', 'Far end (85%)']
    labels.forEach((label, i) => {
      checkSize([0.8, 0.825, 0.85][i] * d, v.specs[label], v.model)
      checkSize(bores[i], v.specs[label], v.printModel)
    })
  }
})
