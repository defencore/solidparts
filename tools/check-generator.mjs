// Run against a local SolidParts server with a SolidCraft CLI installed.
import assert from 'node:assert/strict'
import { unzipSync, strFromU8 } from 'fflate'
import { gunzipSync } from 'node:zlib'
import { decodeRecipe, encodeRecipe, fields } from '../src/recipes.ts'
import { driveMotion } from '../src/drive.ts'
import { driveSpeed, isDrive } from '../src/model.ts'
import { readFileSync } from 'node:fs'

const {items} = JSON.parse(readFileSync('dist/data/library.json'))
const base = 'http://127.0.0.1:' + (process.env.PORT || '4173') + '/api/designs/'
const cases = {
  'spur-gear':[1.75,29,12.5,9.25],
  'cross-pin-pinion':[1.25,7.5,6,8.25,2],
  'gear-rack':[1.875,36,9,4],
  'bevel-gear':[2.1,23,7,10],
  'internal-gear':[1.35,52,9,3.5],
  'helical-gear':[1.75,25,14,10,18,1],
  'herringbone-gear':[1.75,25,18,10,22,0],
  'sector-gear':[2,56,8,8,180],
  'planetary-gear-set':[1.375,3.9,9.32,10,7,0],
  'socket-head-cap':[6,37.25,17.75,0],
  'hex-head':[8,55,0,1],
  'hex-bolt':[16,82.5,0,0],
  'cross-pan-head':[4,24.5,10.5,0],
  'cross-countersunk':[5,22.5,0,0],
  'cross-raised-countersunk':[3,12.5,8,0],
  'button-head':[5,24,13,0],
  countersunk:[6,27,12,1],
  'slotted-cheese-head':[3,14.25,8.5,0],
  'slotted-pan-head':[4,18,0,0],
  'slotted-countersunk':[5,23.75,0,0],
  'flanged-button-head':[6,31,19.5,0],
  'helical-gear-pair':[1.75,2.14,11,9,13,21,18],
  'spur-gear-pair':[1.75,2.25,11,9,13,20,0],
  'roller-chain-drive':[11.25,1.76,44,9.2,13.5],
  'duplex-chain-drive':[15.875,2.45,46,13,18],
  'timing-belt-drive':[7.25,1.68,17.8,70],
}
const only = process.argv.slice(2)
for (const item of items.filter(i => fields(i.id).length && (!only.length || only.includes(i.id)))) {
  const values = cases[item.id] || fields(item.id).map(f=>f.initial)
  const id = encodeRecipe(values)
  assert.deepEqual(decodeRecipe(item.id,id),values)
  const url = base+item.id+'/'+id+'/'
  const get = async (file) => {
    const result = await fetch(url+file,{headers:{Origin:'https://app.solidcraft.io'}})
    if (!result.ok) throw new Error(file+' '+result.status+' '+await result.text())
    assert.equal(result.headers.get('access-control-allow-origin'),'https://app.solidcraft.io')
    return new Uint8Array(await result.arrayBuffer())
  }
  const start = Date.now()
  try {
    const v = JSON.parse(strFromU8(await get('config.json')))
    for (const file of (item.family === 'screw' ? ['model.sc','kit.sc','seat.sc'] : ['model.sc'])) {
      const doc = JSON.parse(strFromU8(unzipSync(await get(file))['document.json']))
      assert(doc.features.length)
    }
    const mesh = gunzipSync(await get('preview.bin')).toString()
    assert(!/NaN|Infinity/.test(mesh) && /^f /m.test(mesh))
    if (isDrive(item)) {
      assert(driveSpeed(v,60)>0)
      const names = [...mesh.matchAll(/^o (.+)$/gm)].map(m=>m[1].split(' (')[0])
      for (const [body, motion] of Object.entries(driveMotion(item.id,v))) {
        assert(names.includes(body),body)
        assert([motion.spin,...(motion.origin||[])].every(Number.isFinite))
      }
    }
    console.log(item.id, id, Object.values(v.options).join(' × '), Date.now()-start+'ms')
  } catch (e) {
    console.error(item.id, id, e.message)
    process.exitCode = 1
  }
}
