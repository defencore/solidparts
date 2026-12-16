import assert from 'node:assert/strict'
import {test} from 'node:test'
import {encodeDeltas, packMesh, predictNormals, splitDeltas} from '../src/mesh-deltas.mjs'
import {createMeshDecoder} from '../src/meshDecoder.ts'

const triangle = 'o Plate\nv 0 0 0\nv 1 0 0\nv 0 1 0\nvn 0 0 1\nf 1//1 2//1 3//1\n'
const columns = obj => predictNormals(splitDeltas(encodeDeltas(packMesh(obj))))
const large = columns('#' + ' '.repeat(2*1024*1024) + '\n' + triangle)

function harness(t) {
  const previous = Object.getOwnPropertyDescriptor(globalThis,'Worker')
  const workers = []
  globalThis.Worker = class {
    constructor() { workers.push(this) }
    jobs = []
    postMessage({id}) { this.jobs.push(id) }
    terminate() { this.stopped = true }
    reply(id,result) { this.onmessage({data:{id,result}}) }
  }
  const decoder = createMeshDecoder()
  t.after(() => {
    decoder.dispose()
    if (previous) Object.defineProperty(globalThis,'Worker',previous)
    else delete globalThis.Worker
  })
  return {decoder,workers}
}

test('cancelled jobs cannot replace a newer model and the idle worker is released', async t => {
  const {decoder,workers} = harness(t)
  const first = new AbortController(), second = new AbortController()
  const old = decoder.decode(large,first.signal)
  const current = decoder.decode(large,second.signal)
  const [worker] = workers
  first.abort()
  await assert.rejects(old,{name:'AbortError'})
  assert.equal(workers.length,1)
  assert.ok(!worker.stopped)
  worker.reply(worker.jobs[0],'stale')
  worker.reply(worker.jobs[1],'current')
  assert.equal(await current,'current')
  const another = decoder.decode(large,second.signal)
  second.abort()
  await assert.rejects(another,{name:'AbortError'})
  assert.ok(worker.stopped)
})

test('small jobs skip the worker and worker errors retry the original bytes inline', async t => {
  const {decoder,workers} = harness(t)
  const {signal} = new AbortController()
  const expected = await decoder.decode(columns(triangle),signal)
  assert.equal(expected.meshes[0].name,'Plate')
  assert.equal(workers.length,0)
  const pending = decoder.decode(large,signal)
  workers[0].onerror({preventDefault(){}})
  assert.deepEqual(await pending,expected)
  assert.ok(workers[0].stopped)
  assert.deepEqual(await decoder.decode(large,signal),expected)
  assert.equal(workers.length,1)
})
