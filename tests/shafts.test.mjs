import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { strFromU8, unzipSync } from 'fflate'
import { collect } from '../tools/catalog.mjs'
import { mountChoices, mountDocument } from '../tools/shaft-mounts.mjs'
import { mountedVariant, ref, resolve, route, typeChoices } from '../src/model.ts'

const {catalog:{items}} = await collect()
const shafts = items.filter(i => i.family === 'shaft')
const mechanisms = items.filter(i => i.variants[0].shafts)
const archive = async (part,v) => strFromU8(unzipSync(await readFile('catalog/' + part.group + '/' + v.model.slice(5)))['document.json'])

test('shaft stock has distinct profiles and editable diameter and length, including old links', async () => {
  assert.equal(shafts.length,4)
  assert.equal(resolve(items,'keyed-shaft/d10-300').variant.options.Length,'300 mm')
  for (const part of shafts) {
    assert.deepEqual(typeChoices(items,part),shafts)
    for (const v of part.variants) {
      const doc = JSON.parse(await archive(part,v))
      const values = Object.fromEntries(doc.params.map(p => [p.name,p.expr]))
      assert.equal(parseFloat(values.Diameter),parseFloat(v.options.Diameter))
      assert.equal(parseFloat(values.Length),parseFloat(v.options.Length))
      if (part.id === 'd-shaft') assert.equal(values.FlatDepth, v.specs['Flat depth'])
      if (part.id === 'keyed-shaft') assert.equal(values.KeyWidth, v.specs['Keyway width'])
    }
  }
})

test('shaft choices resolve to a matching stock shaft and a unique, shareable mechanism file', () => {
  assert.ok(mechanisms.length >= 28)
  const outputs = new Set()
  for (const part of mechanisms) for (const v of part.variants) {
    assert.ok(v.shafts.length)
    assert.equal(mountedVariant(v,'../../invalid'),v)
    for (const {seat,profile,diameter,name} of mountChoices(v)) {
      const selected = mountedVariant(v,name)
      assert.equal(selected.seat[seat.field],diameter + (profile === 'hex' ? ' mm across flats' : ' mm'))
      const stock = profile === 'external' ? 'keyed' : profile
      assert.ok(shafts.find(p=>p.id===stock+'-shaft').variants.some(s=>s.options.Diameter===diameter+' mm'))
      assert.equal(selected.model,'data/'+part.id+'/mounts/'+v.id+'/'+name+'.sc')
      assert.ok(!outputs.has(selected.model))
      outputs.add(selected.model)
      assert.equal(route(part,selected).mount,name)
      assert.equal(resolve(items,ref(part,selected)).variant.model,selected.model)
    }
  }
  assert.ok(outputs.size >= 5000)
})

test('mounted native files keep the chosen port, matching table row and actual cut features', async () => {
  for (const part of mechanisms) {
    const v = part.variants[0]
    const source = await archive(part,v)
    for (const seat of v.shafts) for (const profile of seat.profiles) {
      const diameter = seat.diameters.at(-1)
      const key = shafts.find(p => p.id === 'keyed-shaft').variants.find(s=>s.options.Diameter === diameter+' mm')
      const doc = mountDocument(source,part.id,seat,profile,diameter,key?.specs)
      const values = Object.fromEntries(doc.params.map(p => [p.name,p.expr]))
      assert.equal(values[seat.bore],diameter+' mm')
      if (doc.configs) {
        const {columns,rows,active} = doc.configs
        const index = columns.findIndex(c=>c.param === seat.bore)
        if (index >= 0) assert.equal(rows.find(r=>r.name===active).cells[index],values[seat.bore])
      }
      const names = doc.features.filter(f=>!f.suppressed).map(f=>f.name)
      assert.equal(names.includes('Cut D bore'),profile === 'd',part.id)
      assert.equal(names.includes('Parallel keyseat'),profile === 'keyed',part.id)
      assert.equal(names.includes('Hex bore'),profile === 'hex',part.id)
      assert.equal(names.includes('Cut bore with integral key'),profile === 'external',part.id)
      if (profile === 'hex') {
        const hex = doc.features.find(f => f.name === 'Hex shaft section')
        assert.equal(hex.sketch.curves.length,6)
        assert.ok(hex.sketch.points[1].exprs.x.includes(seat.bore))
      }
      if (profile === 'keyed' || profile === 'external') {
        assert.equal(values.ShaftKeyWidth,key.specs['Keyway width'])
        const groove = parseFloat(key.specs['Keyway depth'])
        const depth = parseFloat(values.ShaftKeyDepth)
        assert.equal(Number((profile === 'keyed' ? depth+groove-parseFloat(values.ShaftKeyWidth) : groove-depth).toFixed(3)),.2)
      }
      if (profile === 'd') assert.ok(values.ShaftFlatDepth.includes(seat.bore))
    }
  }
})
