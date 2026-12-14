import { test } from 'node:test'
import assert from 'node:assert/strict'
import { catalogOrigin } from '../tools/site.mjs'
import { fields, encodeRecipe, decodeRecipe, screwStandardName, screwStandards } from '../src/recipes.ts'
import { isDrive, solidcraft } from '../src/model.ts'
import { collect } from '../tools/catalog.mjs'

test('each custom configurator round-trips stable input dimensions', async () => {
  const {catalog:{items}} = await collect()
  for (const item of items.filter(p=>isDrive(p) || p.family==='screw' || p.group==='motion/gears')) {
    const inputs = fields(item.id)
    assert(inputs.length, item.id)
    const values = inputs.map(f=>f.initial)
    const id = encodeRecipe(values)
    assert.deepEqual(decodeRecipe(item.id,id),values)
    assert.equal(decodeRecipe(item.id,id+'_0'),undefined)
    assert.equal(decodeRecipe(item.id,id.replace('_','_0')),undefined)
    assert.equal(decodeRecipe(item.id,encodeRecipe(values.map(()=>1e7))),undefined)
  }
  assert.equal(new Set(screwStandards.map(s=>s.name)).size,17)
  assert.equal(encodeRecipe([6,37.25,17.75,0]),'v1_4mo_sqq_dp2_0')
  assert.deepEqual(decodeRecipe('planetary-gear-set','v1_127_30c_76w_7ps_5eg_0'),[1.375,3.9,9.32,10,7,0])
  for (const id of ['v1_0','v1_4mo_sqq_dp2_x','v1_4mo_sqq_dp2_0/..','v1_'+'z'.repeat(90)]) {
    assert.equal(decodeRecipe('socket-head-cap',id),undefined)
  }
})

test('new ISO screw recipes preserve the length, optional thread and supported diameters', () => {
  for (const [slug, standard] of [
    ['cross-pan-head','ISO 7045'], ['cross-countersunk','ISO 7046-1'], ['cross-raised-countersunk','ISO 7047'],
    ['slotted-cheese-head','ISO 1207'], ['slotted-pan-head','ISO 1580'],
    ['slotted-countersunk','ISO 2009'], ['flanged-button-head','ISO 7380-2'],
  ]) {
    assert.deepEqual(screwStandards.find(s=>s.item===slug), {item:slug,name:standard,code:0})
    for (const diameter of [3,4,5,6]) {
      const values = [diameter,18.25,9.75,0]
      assert.deepEqual(decodeRecipe(slug,encodeRecipe(values)),values)
    }
    for (const invalid of [[8,20,0,0],[6,20,0,1],[3,10,1.555,0]]) {
      assert.equal(decodeRecipe(slug,encodeRecipe(invalid)),undefined)
    }
  }
  assert.equal(screwStandardName('hex-head',1),'ISO 4014')
  assert.equal(screwStandardName('hex-bolt',0),'ISO 4014')
  assert.deepEqual(decodeRecipe('hex-bolt',encodeRecipe([20,95,46,0])),[20,95,46,0])
  const old = [10,45,20,3]
  assert.deepEqual(decodeRecipe('hex-head',encodeRecipe(old)),old)
})

test('SolidCraft receives a complete HTTPS file URL or a same-origin local path', () => {
  const path = '/api/designs/socket-head-cap/v1_4mo_sqq_dp2_0/model.sc'
  const origin = catalogOrigin
  assert.equal(origin,'https://solidparts.io')
  const loopback = 'http://127.0.0.1:4173'
  assert.equal(solidcraft(path,false,origin+'/'),'https://app.solidcraft.io/?open='+encodeURIComponent(origin+path))
  assert.equal(solidcraft(path,true,loopback+'/'),loopback+'/solidcraft/?open='+encodeURIComponent(path))
  assert.equal(solidcraft(path,false,loopback+'/'),undefined)
})
