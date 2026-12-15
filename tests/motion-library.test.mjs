import assert from 'node:assert/strict'
import { test } from 'node:test'
import { collect } from '../tools/catalog.mjs'
import { createIndex, describe, mountedVariant, search, typeChoices } from '../src/model.ts'

const {catalog} = await collect()
const index = createIndex(catalog)
const part = id => catalog.items.find(p => p.id === id)
const members = group => catalog.items.filter(p => p.group === 'motion/' + group)

test('shaft hardware, differentials and linear guides can be found by name and compared by thumbnail', () => {
  for (const [group,count,words] of [
    ['differentials',2,['differentials','диференціали','диференціалів']],
    ['couplings',4,['couplings','муфти','муфт']],
    ['adapters',3,['adapters','адаптери','перехідники','переідників']],
    ['linear-guides',4,['linear guides','напрямні','направляючих']],
  ]) {
    const parts = members(group)
    assert.ok(parts.length >= count)
    for (const p of parts) {
      assert.deepEqual(typeChoices(catalog.items,p),parts)
      assert.ok(p.image.startsWith('data/' + p.id + '/'))
    }
    for (const q of words) {
      const found = search(index,{q}).map(hit => hit.item)
      assert.ok(parts.every(p => found.includes(p)),q)
    }
  }
  assert.equal(search(index,{q:'MGN12H 300'})[0].variant.id,'mgn12h-300')
})

test('native presets expose the dimensions needed for adjustment and motion', () => {
  for (const [group,params] of [
    ['differentials',['Module','FaceWidth','SideBore','PinBore','CarrierAngle','SplitAngle']],
    ['linear-guides',['Length','Position']],
    ['adapters',['Bore','Outside','Length']],
    ['couplings',['Length','Outside']],
  ]) {
    for (const p of members(group)) for (const v of p.variants) {
      const names = v.edit.names
      for (const key of params) assert.ok(names.includes(key),p.id + '/' + key)
      if (group === 'linear-guides') assert.ok(parseFloat(v.specs.Travel) > 0)
      if (group === 'couplings' && p.id !== 'rigid-coupling')
        assert.ok(names.includes('InputBore') && names.includes('OutputBore'))
      if (p.id !== 'rigid-coupling') assert.equal(v.edit.rows,p.variants.length)
    }
  }
})

test('only the selected seat changes and an unavailable key cannot be requested through the URL', () => {
  const hub = part('flange-hub-adapter').variants.find(v => v.id === 'd5')
  assert.deepEqual(hub.shafts[0].profiles,['round','d','hex'])
  for (const profile of ['keyed','external']) assert.equal(mountedVariant(hub,'hub-'+profile+'-5'),hub)
  const hex = mountedVariant(hub,'hub-hex-4')
  assert.equal(hex.specs['Hub diameter'],hub.specs['Hub diameter'])
  assert.equal(describe(hex),'Hub · Hex-hole 4 mm across flats')
  const coupling = mountedVariant(part('oldham-coupling').variants[0],'output-external-8')
  assert.equal(coupling.specs['Output bore'],'8 mm')
  assert.equal(coupling.options['Input bore'],'8 mm')
  assert.equal(describe(coupling),'8 mm · Output · External key hole Ø8 mm')
  const spur = mountedVariant(part('spur-gear').variants[0],'hub-hex-8')
  assert.equal(spur.specs.Bore, '8 mm across flats')
  assert.equal(spur.seat['Keyseat width'],undefined)
})
