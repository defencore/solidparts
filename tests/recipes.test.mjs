import { test } from 'node:test'
import assert from 'node:assert/strict'
import { fields, encodeRecipe, decodeRecipe, screwStandards } from '../src/recipes.ts'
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
  assert.equal(new Set(screwStandards.map(s=>s.name)).size,10)
  assert.equal(encodeRecipe([6,37.25,17.75,0]),'v1_4mo_sqq_dp2_0')
  assert.deepEqual(decodeRecipe('planetary-gear-set','v1_127_30c_76w_7ps_5eg_0'),[1.375,3.9,9.32,10,7,0])
  for (const id of ['v1_0','v1_4mo_sqq_dp2_x','v1_4mo_sqq_dp2_0/..','v1_'+'z'.repeat(90)]) {
    assert.equal(decodeRecipe('socket-head-cap',id),undefined)
  }
})

test('SolidCraft receives a complete HTTPS file URL or a same-origin local path', () => {
  const path = '/api/designs/socket-head-cap/v1_4mo_sqq_dp2_0/model.sc'
  const origin = 'https://solidparts.defencore.com'
  const loopback = 'http://127.0.0.1:4173'
  assert.equal(solidcraft(path,false,origin+'/'),'https://app.solidcraft.io/?open='+encodeURIComponent(origin+path))
  assert.equal(solidcraft(path,true,loopback+'/'),loopback+'/solidcraft/?open='+encodeURIComponent(path))
  assert.equal(solidcraft(path,false,loopback+'/'),undefined)
})
