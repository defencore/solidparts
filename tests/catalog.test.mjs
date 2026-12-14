import assert from 'node:assert/strict'
import { copyFile, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { strFromU8, unzipSync } from 'fflate'
import { collect, validateBom } from '../tools/catalog.mjs'
import { hash } from '../tools/meshes.mjs'

const row = (item, code = 'DEMO.01.00.001') => ({ item, code, quantity: 1 })

test('a shared component can occur in multiple branches, but not in a cycle', () => {
  const items = [
    { id: 'root', bom: [row('left'), row('right', 'DEMO.01.00.002')] },
    { id: 'left', bom: [row('pin')] },
    { id: 'right', bom: [row('pin')] },
    { id: 'pin' }
  ]
  validateBom(items)
  items[3].bom = [row('root')]
  assert.throws(() => validateBom(items), /Cyclic bill of materials/)
})

test('invalid components, quantities and designations fail validation', () => {
  const check = bom => validateBom([{ id: 'assembly', bom }, { id: 'pin' }])
  assert.throws(() => check([row('missing')]), /Unknown component missing/)
  for (const quantity of [0, -1, 1.5, '1']) {
    assert.throws(() => check([{ ...row('pin'), quantity }]), /Invalid component quantity/)
  }
  assert.throws(() => check([row('pin', 'invalid')]), /Invalid or repeated designation/)
  assert.throws(() => check([row('pin'), row('pin')]), /Invalid or repeated designation/)
})

test('collect rejects ambiguous options and models outside the part folder', async t => {
  const root = await mkdtemp(join(tmpdir(), 'solidparts-'))
  t.after(() => rm(root, { recursive: true, force: true }))
  const dir = join(root, 'washer')
  await mkdir(dir)
  await writeFile(join(root, 'index.yml'), 'name: Parts\ndescription: Test\nitems: [washer/item.yml]\n')
  await writeFile(join(dir, 'README.md'), 'Washer')
  await copyFile('catalog/fastening/washers/flat-washer/model.sc', join(dir, 'model.sc'))
  const check = async options => {
    await writeFile(join(dir, 'item.yml'), JSON.stringify({ name: 'Washer', description: 'Test', ...options }))
    return collect(root)
  }
  const first = { id: 'a', options: { Size: 6, Finish: 'Steel' } }
  await assert.rejects(check({ variants: [first, { id: 'b', options: { Finish: 'Steel', Size: '6' } }] }),
    /Duplicate set of options/)
  await assert.rejects(check({ variants: [first, { id: 'b', options: { Size: 8 } }] }),
    /Inconsistent option names/)
  await copyFile(join(dir, 'model.sc'), join(root, 'other.sc'))
  await assert.rejects(check({ model: '../other.sc' }), /Path must stay within its directory/)
})

function parameters(bytes) {
  const files = unzipSync(bytes, { filter: file => file.name === 'document.json' })
  const doc = JSON.parse(strFromU8(files['document.json']))
  return {
    values: Object.fromEntries(doc.params.map(p => [p.name, p.expr])),
    hidden: doc.visibility?.hidden_bodies,
    thread: doc.features.find(f => f.type === 'thread' || f.type === 'coil'),
    favorites: doc.favorites,
    configs: doc.configs
  }
}

// Only read the source catalog. The queued rendering jobs require the SolidCraft CLI.
const { catalog } = await collect()

test('pivot assemblies link to matching component designations and sizes', () => {
  const items = new Map(catalog.items.map(item => [item.id, item]))
  function checkChildren(item, dimensions) {
    for (const { item: id, code } of item.bom || []) {
      const child = items.get(id)
      assert.equal(child.standard, code, id)
      const match = child.variants.find(v =>
        Object.entries(v.options).every(([key, value]) => dimensions[key] === value))
      assert.ok(match, 'No matching ' + id + ' for ' + JSON.stringify(dimensions))
      checkChildren(child, { ...dimensions, ...match.options, ...match.specs })
    }
  }
  const lever = items.get('pivot-lever')
  assert.ok(lever.bom?.length)
  for (const v of lever.variants) checkChildren(lever, { ...v.options, ...v.specs })
})

test('previews reference the exact downloads and screw kits match the selected size', async () => {
  assert.ok(catalog.items.some(item => item.family === 'screw'))
  for (const item of catalog.items) {
    const base = 'data/' + item.id + '/'
    const read = url => {
      assert.ok(url?.startsWith(base), 'Invalid model URL for ' + item.id + ': ' + url)
      return readFile(join('catalog', item.group, item.id, url.slice(base.length)))
    }
    for (const variant of item.variants) {
      const model = await read(variant.model)
      assert.equal(variant.preview, base + hash(model) + '.bin', variant.model)
      if (item.family !== 'screw' && item.family !== 'plastic-screw') continue
      const kit = parameters(await read(variant.kitModel))
      const seat = parameters(await read(variant.seatModel))
      const plastic = item.family === 'plastic-screw'
      for (const {values,thread,configs,favorites} of [parameters(model), kit]) {
        assert.deepEqual(favorites.slice(0,3), ['Length','FullThread','ThreadLength'])
        assert.match(values.ThreadExtent, /if\(FullThread, .*ThreadLength/)
        if (plastic) assert.match(thread.turns, /ThreadExtent - 0.64 \* Pitch/)
        else assert.equal(thread.length, 'ThreadExtent')
        const rule = configs.rules.find(r => r.effect.parameter === 'FullThread')
        assert.equal(rule.enforce_on_edit, true)
        assert.deepEqual(rule.effect.expressions,['0','1'])
        const mode = configs.columns.findIndex(c => c.param === 'FullThread')
        const extent = configs.columns.findIndex(c => c.param === 'ThreadLength')
        for (const row of configs.rows) {
          assert.match(row.cells[mode], /^[01]$/)
          assert.match(row.cells[extent], /^\d+(\.\d+)? mm$/)
          assert.ok(parseFloat(row.cells[extent]) > 0)
        }
        if (item.id === 'socket-head-cap' && variant.id === 'm6-30') {
          assert.equal(values.FullThread, '0')
          assert.equal(values.ThreadLength, '24 mm')
        }
        assert.deepEqual(variant.edit.thread, {full:values.FullThread === '1',length:values.ThreadLength})
        assert.deepEqual(variant.kitEdit.thread, variant.edit.thread)
        assert.ok(configs.rows.length >= item.variants.length)
        const current = configs.rows.find(row => row.name === configs.active)
        assert.deepEqual(current.cells, configs.columns.map(column => values[column.param]), variant.model)
        assert.deepEqual(variant.edit.names.slice(0,3), ['Length','FullThread','ThreadLength'])
        assert.deepEqual(variant.kitEdit.names.slice(0,3), variant.edit.names.slice(0,3))
        assert.equal(values.Nominal, plastic ? variant.options.Diameter : variant.options.Thread.slice(1) + ' mm', variant.model)
        assert.equal(values.Length, variant.options.Length, variant.model)
        assert.equal(values.HeadHeight, variant.specs['Head height'], variant.model)
      }
      if (plastic) {
        assert.ok(kit.hidden?.includes('CUT TOOL - Pilot hole'), variant.kitModel)
        continue
      }
      assert.deepEqual(variant.kitEdit, variant.edit)
      for (const { values } of [seat, kit]) {
        assert.equal(values.Clearance, variant.seat['Clearance hole'], variant.seatModel)
        assert.equal(values.BoreDiameter, variant.seat['Counterbore diameter'], variant.seatModel)
        assert.equal(values.BoreDepth, variant.seat['Counterbore depth'], variant.seatModel)
        assert.equal(values.SinkDiameter, variant.seat['Countersink diameter'], variant.seatModel)
      }
      assert.ok(kit.hidden?.includes('CUT TOOL - Mounting seat'), variant.kitModel)
    }
  }
})

test('search resolves the requested configuration and excludes impossible lengths', async () => {
  const {createIndex, search} = await import('../src/model.ts')
  const index = createIndex(catalog)
  const cases = [
    ['ISO 4762 M8×30', 'socket-head-cap', 'm8-30'],
    ['DIN 912 M3x10', 'socket-head-cap', 'm3-10'],
    ['608', 'ball-bearing', '608'],
    ['8 × 22 × 7 mm', 'ball-bearing', '608'],
    ['gear Z24', 'spur-gear', 'z24'],
    ['PIVOT.01.00.011', 'pivot-arm', '60mm']
  ]
  for (const [q, part, variant] of cases) {
    const hit = search(index, {q})[0]
    assert.equal(hit?.item.id, part, q)
    assert.equal(hit.variant.id, variant, q)
  }
  assert.deepEqual(search(index, {q:'ISO 4762 M3x50'}), [])
})

test('every part is discoverable under its subgroup and parent category', async () => {
  const {createIndex, search} = await import('../src/model.ts')
  const index = createIndex(catalog)
  const groups = new Map(catalog.groups.map(group => [group.id, group]))
  const found = new Map(catalog.groups.map(({id}) =>
    [id, new Set(search(index, {group:id}).map(hit => hit.item.id))]))
  for (const item of catalog.items) {
    const group = groups.get(item.group)
    assert.ok(group?.parent, item.id + ' needs a subgroup')
    assert.ok(found.get(group.id).has(item.id), item.id)
    assert.ok(found.get(group.parent).has(item.id), item.id)
  }
  for (const {id, parent} of catalog.groups) {
    const ids = found.get(id)
    assert.ok(ids.size, id)
    if (parent) continue
    const children = catalog.groups.filter(g => g.parent === id)
    const combined = children.flatMap(g => [...found.get(g.id)])
    assert.equal(combined.length, ids.size, id)
    assert.deepEqual(new Set(combined), ids, id)
  }
})

test('the published catalog contains only local assets and no external references', () => {
  assert.doesNotMatch(JSON.stringify(catalog), /https?:\/\//i)
  for (const item of catalog.items) {
    assert.ok(item.image.startsWith('data/' + item.id + '/'))
    for (const variant of item.variants) {
      for (const url of [variant.model, variant.preview, variant.seatModel, variant.kitModel].filter(Boolean)) {
        assert.ok(url.startsWith('data/' + item.id + '/'), url)
      }
    }
  }
})

test('catalog dimensions and native presets come from the selected SolidCraft document', () => {
  for (const {id,group,variants} of catalog.items) {
    for (const {model, edit} of variants) {
      assert.ok(edit.names.length, model)
      if (group.endsWith('-drives')) assert.ok(edit.rows >= 2, model)
      if (id === 'planetary-gear-set') {
        assert.deepEqual(edit.ratios, [3,3.2,3.5,4], model)
        for (const key of ['Ratio','Module','FaceWidth','SunBore','PlanetBore']) {
          assert.ok(edit.names.includes(key), model + ' ' + key)
        }
      }
      if (id === 'spur-gear-pair') assert.deepEqual(edit.ratios, [1.5,2,2.5], model)
      if (id.endsWith('-chain-drive')) assert.deepEqual(edit.ratios, [1.5,2], model)
      if (id === 'timing-belt-drive') assert.equal(edit.ratios.length, 17, model)
    }
  }
})
