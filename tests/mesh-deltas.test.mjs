import {test} from 'node:test'
import assert from 'node:assert/strict'
import {decodeDeltas, encodeDeltas, packMesh, predictNormals, splitDeltas, unpackMesh} from '../src/mesh-deltas.mjs'

test('preview transport preserves OBJ coordinates, hard normals, face order and multiple material groups', () => {
  const obj = [
    '# SolidCraft OBJ export (mm)', 'mtllib model.mtl', 'o Spring', 'usemtl Steel', '',
    'v -10.123 1 0', 'v 0 1.001 0.125', 'v 0 -2 0', 'vn 0.00001 -1 0',
    'vn 0 0 1', 'f 2//1 1//1 3//2', 'o Slider', 'usemtl Acetal',
    'v 6.999 -0.001 0', 'vn 0 0 -1', 'f 1//3 4//1 3//2', 'f 3 2 1', '', '',
  ].join('\n')
  const packed = packMesh(obj)
  assert.notEqual(packed,obj)
  assert.equal(unpackMesh(packed),obj)
  const bytes = encodeDeltas(packed)
  assert.equal(bytes[0],0)
  assert.equal(unpackMesh(decodeDeltas(predictNormals(splitDeltas(bytes)))),obj)
  assert.equal(unpackMesh(decodeDeltas(splitDeltas(bytes))),obj)
  assert.equal(unpackMesh(decodeDeltas(bytes)),obj)
  assert.equal(unpackMesh(decodeDeltas(new TextEncoder().encode(packed))),obj)
  assert.equal(decodeDeltas(encodeDeltas(obj)),obj)
  assert.equal(unpackMesh(obj),obj)
})

test('normal predictions preserve sharp edges, shared vertices and large index jumps', () => {
  const obj = 'v 0 0 0\nv 1 0 0\nv 0 1 0\n' +
    'f 1//1 2//2 3//3\nf 3//3 2//2048 1//1\nf 1//2 3//3 2//2048\n'
  const columns = splitDeltas(encodeDeltas(packMesh(obj)))
  const encoded = predictNormals(columns)
  assert.equal(encoded[0],2)
  assert.deepEqual(predictNormals(encoded,true),columns)
  assert.equal(unpackMesh(decodeDeltas(encoded)),obj)
  assert.throws(() => decodeDeltas(encoded.slice(0,-1)),/delta/)
  assert.throws(() => decodeDeltas(encoded.slice(0,30)),/offsets/)
})

test('binary deltas handle signed boundaries, UTF-8 labels and truncated data', () => {
  const mesh = packMesh('o Пружина\nv 0.064 -0.064 0\nv 8.256 -32.768 1024\nf 7//1 2//20 9//5\n')
  const bytes = encodeDeltas(mesh)
  assert.equal(decodeDeltas(bytes),mesh)
  assert.equal(decodeDeltas(splitDeltas(bytes)),mesh)
  assert.throws(() => decodeDeltas(splitDeltas(bytes).slice(0,-1)),/delta/)
  assert.throws(() => decodeDeltas(splitDeltas(bytes).slice(0,30)),/offsets/)
  assert.throws(() => decodeDeltas(bytes.slice(0,-1)),/delta/)
})
