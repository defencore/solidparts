import {test} from 'node:test'
import assert from 'node:assert/strict'
import {packMesh, unpackMesh} from '../src/mesh-deltas.mjs'

test('preview transport preserves OBJ coordinates, hard normals, face order and multiple material groups', () => {
  const obj = [
    '# SolidCraft OBJ export (mm)', 'mtllib model.mtl', 'o Spring', 'usemtl Steel',
    'v -10.123 1 0', 'v 0 1.001 0.125', 'v 0 -2 0', 'vn 0.00001 -1 0',
    'vn 0 0 1', 'f 2//1 1//1 3//2', 'o Slider', 'usemtl Acetal',
    'v 6.999 -0.001 0', 'vn 0 0 -1', 'f 1//3 4//1 3//2', 'f 3 2 1', '',
  ].join('\n')
  const packed = packMesh(obj)
  assert.notEqual(packed,obj)
  assert.equal(unpackMesh(packed),obj)
  assert.equal(unpackMesh(obj),obj)
})
