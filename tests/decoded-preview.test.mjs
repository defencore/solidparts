import assert from 'node:assert/strict'
import {test} from 'node:test'
import {gzipSync} from 'node:zlib'
import {createDecodedPreviewLoader} from '../src/decoded-preview.mjs'
import {packMesh,encodeDeltas,splitDeltas,predictNormals} from '../src/mesh-deltas.mjs'
import {decodeMesh} from '../src/mesh-buffers.mjs'

const id = n => n.toString(16).padStart(20,'0')
const part = n => ({preview:'data/item/'+id(n)+'.bin'})
const obj = 'o Plate\nv 0 0 0\nv 1 0 0\nv 0 1 0\nvn 0 0 1\nf 1//1 2//1 3//1\n'
const mesh = predictNormals(splitDeltas(encodeDeltas(packMesh(obj))))
const raw = Buffer.concat([Buffer.from('{}\n'),mesh])
const cost = 2 + 6*3*4 + 3*2

function harness(t,limit) {
  const requests = [], calls = []
  t.mock.method(globalThis,'fetch',async url => {
    requests.push(url)
    return new Response(gzipSync(raw))
  })
  const load = createDecodedPreviewLoader(limit)
  const decoder = {decode(bytes) { calls.push(bytes); return decodeMesh(bytes) }}
  return {requests,calls,load:(v,signal = new AbortController().signal) => load(v,decoder,signal)}
}

test('reopening a model skips fetch and decoding without retaining animation edits',async t => {
  const {requests,calls,load} = harness(t)
  const first = await load(part(1))
  for (const view of [first, await load(part(1))]) {
    view.buffers.meshes[0].position[0] = 3
    view.buffers.meshes[0].normal[0] = -1
    view.buffers.meshes[0].index[0] = 2
    view.colors.Steel = [0,0,0]
  }
  const again = await load(part(1))
  assert.deepEqual(again,{colors:{},buffers:decodeMesh(mesh)})
  assert.equal(requests.length,1)
  assert.equal(calls.length,1)
  await assert.rejects(load(part(1),AbortSignal.abort()),{name:'AbortError'})
  await load({...part(1),geometry:[id(2)]})
  await load({...part(1),geometry:[id(3)]})
  assert.equal(requests.length,3)
})

test('LRU enforces both byte and entry bounds and bypasses mutable URLs',async t => {
  const {requests,load} = harness(t,2*cost)
  for (const n of [1,2,1,3,1,2]) await load(part(n))
  assert.deepEqual(requests,[1,2,3,2].map(n=>part(n).preview))
  for (let i=0;i<2;i++) await load({preview:'/api/designs/custom/preview.bin'})
  assert.equal(requests.length,6)
  const small = harness(t,cost-1)
  await small.load(part(1))
  await small.load(part(1))
  assert.equal(small.requests.length,2)
  const many = harness(t)
  for (let n=0;n<17;n++) await many.load(part(n))
  await many.load(part(0))
  assert.equal(many.requests.length,18)
})

test('cancelled decodes, failed requests and OBJ fallbacks never populate the cache',async t => {
  const {requests} = harness(t)
  const load = createDecodedPreviewLoader()
  const controller = new AbortController()
  await assert.rejects(load(part(1),{decode() {controller.abort(); return decodeMesh(mesh)}},controller.signal),{name:'AbortError'})
  const {signal} = new AbortController()
  await assert.rejects(load(part(1),{decode() {throw new Error('failed')}},signal),/failed/)
  for (let i=0;i<2;i++) assert.deepEqual((await load(part(1),{decode:()=>undefined},signal)).mesh,mesh)
  assert.equal(requests.length,4)
})
