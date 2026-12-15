import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {collect} from '../tools/catalog.mjs'
import {createIndex, matchingVariant, matingPart, search} from '../src/model.ts'

const {catalog} = await collect()
const {items} = catalog
const part = id => items.find(p => p.id === id)

test('matching component links preserve mating dimensions in both directions', () => {
  for (const [source, target, fields] of [
    ['grooved-pin','crescent-ring', {Diameter:'Shaft diameter'}],
    ['linear-shaft','linear-bearing-block', {Diameter:'Bore'}],
    ['flat-belt','flat-belt-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt thickness':'Belt thickness'}],
    ['round-belt','round-belt-pulley', {'Pitch diameter':'Pitch diameter','Cord diameter':'Cord diameter'}],
    ['v-belt','v-groove-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt height':'Belt height'}],
  ]) {
    for (const v of part(source).variants) {
      const match = matingPart(items,part(source),v)
      assert.equal(match?.item.id,target,source+'/'+v.id)
      const back = matingPart(items,match.item,match.variant)
      assert.equal(back?.item.id,source)
      for (const [x,y] of Object.entries(fields)) {
        assert.ok(v.options[x])
        assert.equal(match.variant.options[y],v.options[x])
        assert.equal(back.variant.options[x],v.options[x])
      }
      if (source === 'grooved-pin') for (const key of ['Groove diameter','Groove width']) {
        assert.ok(v.seat[key])
        assert.equal(match.variant.seat[key],v.seat[key])
      }
    }
  }
})

test('Acme and metric trapezoidal screws share their profile and travel with the selected nut', () => {
  for (const series of ['tr','acme']) {
    for (const v of part(series+'-lead-screw').variants) {
      const nut = matchingVariant(part(series+'-flange-nut'),v.options)
      assert.equal(nut.options.Thread,v.options.Thread)
      for (const key of ['Major diameter','Lead per turn','Included angle']) {
        assert.ok(v.specs[key])
        assert.equal(nut.specs[key],v.specs[key])
      }
    }
  }
})

test('component searches distinguish size, thread notation and Ukrainian terms', () => {
  const index = createIndex(catalog)
  const find = q => search(index,{q}).map(r => r.item.id)
  assert.equal(find('M3 x 5,7')[0],'heat-set-insert')
  assert.equal(find('Т-паз')[0],'t-slot-nut')
  assert.equal(find('карданний шарнір')[0],'universal-joint')
  assert.equal(find('Disc magnet 10x3')[0],'disc-magnet')
  assert.equal(find('Ring shim 8,1×0,2')[0],'ring-shim')
  assert.equal(find('Slotted shim 7x0.25')[0],'slotted-shim')
  assert.equal(find('Disc magnet 3x10').length,0)
  for (const id of ['s-hook','v-belt','acme-lead-screw','roller-chain-sprocket']) {
    assert.equal(find(part(id).name)[0],id)
  }
  assert.deepEqual(find('Tr 8x2').sort(),['tr-flange-nut','tr-lead-screw'])
})

test('native component files open at the chosen preset with their editable dimensions', async () => {
  for (const [id,control] of Object.entries({
    'heat-set-insert':'PilotDiameter','universal-joint':'JointAngle','linear-actuator':'Stroke',
    'butt-hinge':'PinDiameter','roller-chain-sprocket':'Teeth','tr-lead-screw':'Pitch',
    'mechanical-face-seal':'SeatLength','swivel-hoist-ring':'Swivel','cross-pin-pinion':'PinDiameter',
    'thumb-screw':'FullThread',
  })) {
    const item = part(id)
    const rows = new Set()
    for (const v of item.variants) {
      const path = 'catalog/'+item.group+'/'+v.model.slice(5)
      const doc = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      assert.ok(v.edit.names.includes(control),path)
      assert.equal(doc.configs.rows.length,item.variants.length,path)
      const row = doc.configs.rows.find(r => r.name === doc.configs.active)
      rows.add(row.name)
      const params = Object.fromEntries(doc.params.map(p => [p.name,p.expr]))
      for (const [i,c] of doc.configs.columns.entries()) {
        if (c.param) assert.equal(params[c.param],row.cells[i],path+' '+c.param)
      }
    }
    assert.equal(rows.size,item.variants.length,id)
  }
})
