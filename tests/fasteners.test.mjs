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

async function parameters(item, url, minRows = item.variants.length) {
  const files = unzipSync(await source(item, url), { filter: f => f.name === 'document.json' })
  const { params, configs } = JSON.parse(strFromU8(files['document.json']))
  const values = Object.fromEntries(params.map(p => [p.name, p.expr]))
  const active = configs.rows.find(row => row.name === configs.active)
  assert.deepEqual(active?.cells, configs.columns.map(col => values[col.param]), url)
  assert.ok(configs.rows.length >= minRows, url)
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
    ['ISO 4034', 'grade-c-hex-nut', [5, 6, 8, 10, 12, 14, 16, 18, 20]],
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

const isoSeries = {
  'hex-bolt':'4014', 'shoulder-screw':'7379',
  'cross-pan-head':'7045', 'cross-countersunk':'7046-1', 'cross-raised-countersunk':'7047',
  'flat-point-set-screw':'4026', 'cone-point-set-screw':'4027', 'dog-point-set-screw':'4028', 'cup-point-set-screw':'4029',
  'chamfered-washer':'7090', 'grade-c-washer':'7091', 'small-washer':'7092', 'extra-large-washer':'7094',
  'hardened-dowel-pin':'8734', 'heavy-spring-pin':'8752', 'clevis-pin':'2341',
  'grade-c-hex-nut':'4034', 'large-grade-c-washer':'7093-2', 'headless-clevis-pin':'2340',
}

test('ISO standard and size select the exact file and editable configuration for every new preset', async () => {
  for (const [id,code] of Object.entries(isoSeries)) {
    const item = items.get(id)
    assert.equal(item.standard,'ISO '+code)
    assert.ok(item.variants.length > 1)
    for (const v of item.variants) {
      const q = 'ISO '+code+' '+Object.values(v.options).join(' × ')
      const hit = search(index,{q})[0]
      assert.equal(hit?.item.id,id,q)
      assert.equal(hit.variant.id,v.id,q)
      assert.equal(v.edit.rows,item.variants.length,q)
      assert.ok(v.edit.names.length >= 3,q)
      const p = await parameters(item,v.model)
      if (v.options.Thread) assert.equal(p.Nominal,v.options.Thread.slice(1)+' mm',q)
      if (v.options.Length) assert.equal(p.Length,v.options.Length,q)
      if (id === 'hex-bolt') {
        assert.equal(p.FullThread,'0')
        checkSize(parseFloat(p.Nominal)*2+6,p.ThreadLength,v.model)
        checkSize(parseFloat(p.Length)-parseFloat(p.ThreadLength),v.specs['Nominal grip'],v.model)
      }
      if (item.family === 'washer') {
        assert.equal(p.Outer,v.specs['Outside diameter'])
        assert.equal(p.Bore,v.specs.Bore)
        assert.equal(p.Height,v.specs.Thickness)
        assert.ok(parseFloat(p.Outer)>parseFloat(p.Bore))
      }
      if (item.family === 'set-screw') {
        assert.equal(p.FullThread,'1')
        assert.equal(p.PointDiameter,v.specs['Point diameter'])
        assert.deepEqual(v.edit.names.slice(0,3),['Length','FullThread','ThreadLength'])
        assert.equal(v.edit.names.includes('DogLength'),code==='4028')
        assert.ok(parseFloat(p.ThreadLength)>0 && parseFloat(p.ThreadLength)<parseFloat(p.Length))
      }
      if (item.family === 'shoulder-screw') {
        assert.equal(p.ShoulderLength,v.options['Shoulder length'])
        assert.equal(p.ShoulderDiameter,v.specs['Shoulder diameter'])
        assert.equal(p.ThreadLength,v.specs['Threaded end'])
        assert.ok(parseFloat(p.ShoulderDiameter)>parseFloat(p.Nominal))
        assert.equal(p.FullThread,undefined)
      }
      if (item.family === 'pin') {
        assert.equal(p.Diameter,v.options.Diameter)
        const tool = await parameters(item,v.seatModel,1)
        assert.equal(tool.Diameter,p.Diameter)
        if (id === 'clevis-pin') {
          assert.equal(p.HoleDiameter,v.seat['Split pin hole'])
          checkSize(parseFloat(p.Length)-parseFloat(p.EndDistance),v.seat['Hole center from head'],v.model)
        }
        if (id === 'headless-clevis-pin') {
          assert.equal(p.HoleDiameter,v.seat['Split pin hole'])
          assert.equal(p.EndDistance,v.seat['Hole center from end'])
          checkSize(parseFloat(p.Length)-2*parseFloat(p.EndDistance),v.seat['Hole center spacing'],v.model)
        }
      }
    }
  }
})

test('ISO filters and Ukrainian queries select matching fastener dimensions', () => {
  for (const [params, family, size] of [
    [{q:'болт ISO4014 М16х80'},'hex-bolt','m16-80'],
    [{q:'ISO 7047 PH3 М6×20'},'cross-raised-countersunk','m6-20'],
    [{q:'шайба ISO 7092 М12'},'small-washer','m12'],
    [{q:'шайба ISO 7093-2 М3,5'},'large-grade-c-washer','m3p5'],
    [{q:'гайка ISO4034 М18'},'grade-c-hex-nut','m18'],
    [{q:'палець без головки ISO 2340 Ø6 × 20 мм'},'headless-clevis-pin','d6-20'],
    [{q:'штифт ISO 8752 6×20'},'heavy-spring-pin','d6-20'],
    [{q:'установчий гвинт ISO 4028 М6х12'},'dog-point-set-screw','m6-12'],
    [{standard:'ISO 7379',diameter:'8 mm',length:'20 mm'},'shoulder-screw','m6-20'],
  ]) {
    const result = search(index,params)[0]
    assert.equal(result?.item.id,family,JSON.stringify(params))
    assert.equal(result.variant.id,size)
  }
  assert.deepEqual(search(index,{q:'ISO 4014 M6×12'}),[])
  assert.deepEqual(search(index,{q:'ISO 4028 M6×100'}),[])
})

test('explicit fastener dimensions exclude false matches from specifications or standard suffixes', () => {
  for (const q of ['ISO 7379 M6×8', 'ISO 2341 6x10', 'ISO 2341 Ø6 мм х 22 мм',
    'ISO 7046-1 М6х1', 'ISO 7093-2 M6×2', 'ISO 4034 M6x6']) {
    assert.deepEqual(search(index, {q}), [], q)
  }
  for (const q of ['ISO 7379 M6x20', 'ISO 7379 Ø8 × 20', 'ISO 7379 М6х20 мм']) {
    assert.equal(search(index, {q})[0]?.variant.id, 'm6-20', q)
  }
})

test('ISO 7093 subseries remain distinct from washer dimensions', () => {
  const ids = q => search(index, {q}).map(hit => hit.item.id).sort()
  assert.deepEqual(ids('ISO 7093'), ['large-grade-c-washer', 'large-washer'])
  assert.deepEqual(ids('ISO 7093-1'), ['large-washer'])
  assert.deepEqual(ids('ISO7093‑2 M8'), ['large-grade-c-washer'])
  assert.deepEqual(ids('ISO 7093-3'), [])
})
