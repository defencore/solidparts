import assert from 'node:assert/strict'
import { test } from 'node:test'
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js'
import { encodeDeltas, packMesh, predictNormals, splitDeltas } from '../src/mesh-deltas.mjs'
import { readGeometry } from '../src/mesh-geometry.mjs'

const model = [
  '# SolidCraft OBJ export (mm)', 'mtllib parts.mtl', 'o Main frame', 'usemtl Steel',
  'v -10.123 0 1', 'v 2.5 -3.125 0', 'v 1 3 0', 'vn 0 0 1', 'vn 0.00001 -1 0',
  'f 1//1 2//1 3//1', 'g Привід 2', 'usemtl Ball_2', 'v 123.001 20 1',
  'vn 0.5 0.86603 0', 'f 3//2 2//2 4//3', 'f 1//3 4//1 3//2', '',
].join('\n')

test('direct geometry matches OBJLoader across bodies, shared vertices and sharp edges', () => {
  const reference = new OBJLoader().parse(model)
  const packed = encodeDeltas(packMesh(model))
  const columns = splitDeltas(packed)
  for (const data of [packed, columns, predictNormals(columns)]) {
    const group = readGeometry(data)
    assert.ok(group?.isGroup)
    assert.deepEqual(group.materialLibraries, reference.materialLibraries)
    assert.equal(group.children.length, reference.children.length)
    for (const [index, mesh] of group.children.entries()) {
      const expected = reference.children[index]
      assert.ok(mesh.isMesh)
      assert.equal(mesh.name, expected.name)
      assert.equal(mesh.material.name, expected.material.name)
      assert.ok(mesh.geometry.index.array instanceof Uint16Array)
      const expanded = mesh.geometry.toNonIndexed()
      for (const key of ['position','normal']) {
        const attr = expanded.getAttribute(key)
        assert.equal(attr.itemSize, 3)
        assert.deepEqual(attr.array, expected.geometry.getAttribute(key).array)
      }
    }
  }
})

test('reuse is local to one body and preserves both sides of a hard edge', () => {
  const obj = [
    'o A', 'v 0 0 0', 'v 1 0 0', 'v 0 1 0', 'v 0 0 1', 'vn 0 0 1', 'vn 0 1 0',
    'f 1//1 2//1 3//1', 'f 1//2 4//2 2//2', 'f 1//2 4//2 2//2',
    'o B', 'f 1//1 2//1 3//1', '',
  ].join('\n')
  const [a,b] = readGeometry(predictNormals(splitDeltas(encodeDeltas(packMesh(obj))))).children
  assert.deepEqual([...a.geometry.index.array], [0,1,2,3,4,5,3,4,5])
  assert.deepEqual([...a.geometry.attributes.normal.array], [0,0,1,0,0,1,0,0,1,0,1,0,0,1,0,0,1,0])
  assert.deepEqual([...b.geometry.index.array], [0,1,2])
  a.geometry.attributes.position.setX(0,42)
  assert.equal(b.geometry.attributes.position.getX(0),0)
})

test('index width depends on unique pairs and reserves the WebGL restart index', () => {
  for (const count of [65535,65538]) {
    const faces = []
    for (let i = 1; i <= count; i += 3) faces.push(`f ${i}//1 ${i+1}//1 ${i+2}//1`)
    const obj = 'o Large\n' + 'v 1 2 3\n'.repeat(count) + 'vn 0 0 1\n' + faces.join('\n') + '\nf 1//1 2//1 3//1\n'
    const {geometry} = readGeometry(predictNormals(splitDeltas(encodeDeltas(packMesh(obj))))).children[0]
    assert.equal(geometry.index.array.constructor, count === 65535 ? Uint16Array : Uint32Array)
    assert.equal(geometry.index.array[count-1],count-1)
    assert.equal(geometry.attributes.position.count,count)
    assert.deepEqual([...geometry.index.array.slice(-3)], [0,1,2])
  }
})

test('plain OBJ, unsupported records and malformed data fall back without partial geometry', () => {
  const binary = obj => encodeDeltas(packMesh(obj))
  const valid = binary(model)
  for (const data of [
    new TextEncoder().encode(model), new TextEncoder().encode(packMesh(model)),
    binary(model + 'f 1 2 3\n'), binary(model + 'vt 0.1 0.3\n'),
    binary(model + 'usemtl Copper\nf 1//1 2//1 3//1\n'),
    binary(model + 'f 5//1 2//1 3//1\n'), binary(model + 'f 1//0 2//1 3//1\n'),
    valid.subarray(0,-1), splitDeltas(valid).subarray(0,20),
    predictNormals(splitDeltas(valid)).subarray(0,-1),
  ]) assert.equal(readGeometry(data), undefined)
})
