import {test} from 'node:test'
import assert from 'node:assert/strict'
import {decodeDeltas, encodeDeltas, packMesh, predictNormals, splitDeltas, unpackMesh} from '../src/mesh-deltas.mjs'
import {encodePreview, isSharedPreview, maxPreviewSize, restorePreview} from '../src/mesh-reuse.mjs'

const utf8 = text => new TextEncoder().encode(text)

test('shared packs and local copies restore the exact material header and packed OBJ columns', () => {
  const obj = [
    'o Пластина', 'usemtl Steel', 'v 0 0 0', 'v 3.125 0 0', 'v 0 2 0',
    'vn 0 0 1', 'f 1//1 2//1 3//1', 'o Cap', 'usemtl Bronze',
    'v 0 0 5', 'v 3.125 0 5', 'v 0 2 5', 'vn 0 0 -1', 'f 4//2 6//2 5//2', '',
  ].join('\n')
  const header = utf8('{"Steel":[0.7,0.7,0.7],"Bronze":[0.8,0.5,0.2]}\n')
  const deltas = encodeDeltas(packMesh(obj))
  const columns = predictNormals(splitDeltas(deltas))
  const raw = Uint8Array.from([...header, ...columns])
  for (const legacy of [utf8(obj), deltas, columns, raw]) assert.equal(isSharedPreview(legacy), false)

  // Both triangles have identical X deltas. The second copy reads a mix
  // of previously shared bytes and a literal immediately before the copy.
  const view = new DataView(columns.buffer, columns.byteOffset, columns.byteLength)
  const x = header.length + view.getUint32(1, true)
  const y = header.length + view.getUint32(5, true)
  const half = (y - x) / 2
  const packs = [raw.slice(y - 1, y + 3), raw.slice(x - 2, x + half - 1)]
  const packet = encodePreview(raw, [
    [x, 1, 2, half - 1], [x + half, -1, x, half], [y, 0, 1, 3],
  ])
  const bytes = Uint8Array.from([0, ...packet, 0]).subarray(1, packet.length + 1)
  assert.equal(isSharedPreview(bytes), true)
  const restored = restorePreview(bytes, packs)
  assert.deepEqual(restored, raw)
  assert.equal(unpackMesh(decodeDeltas(restored.subarray(header.length))), obj)
  restored[x] ^= 1
  assert.equal(restored[x + half], raw[x])
  assert.deepEqual(restorePreview(bytes, packs), raw)
})

test('local copies can reuse an earlier copy without any external pack', () => {
  const raw = utf8('abcabcabc')
  const bytes = encodePreview(raw, [[3, -1, 0, 3], [6, -1, 3, 3]])
  assert.deepEqual(restorePreview(bytes, []), raw)
})

const sample = utf8('abcdeabh')
const block = [utf8('cd')]
const packet = encodePreview(sample, [[2, 0, 0, 2], [5, -1, 0, 2]])

// SPG1 header words are magic, output size and range count. Each range has
// four words for destination, source, source offset and length.
function changeWord(index, value) {
  const copy = packet.slice()
  new DataView(copy.buffer).setUint32(index * 4, value, true)
  return copy
}

test('decoder rejects malformed, overlapping and forward references', () => {
  assert.deepEqual(restorePreview(packet, block), sample)
  assert.throws(() => restorePreview(packet, []), /reference/)
  for (const [word, value] of [
    [3, sample.length], [4, -2], [4, 1], [5, 1], [6, 0], [6, 0xffffffff],
    [7, 3], [9, 4], [9, 5], [9, 6],
  ]) {
    assert.throws(() => restorePreview(changeWord(word, value), block), /reference/)
  }
})

test('decoder rejects invalid magic, every truncation and extra literal bytes', () => {
  const wrong = changeWord(0, 0)
  assert.equal(isSharedPreview(wrong), false)
  assert.throws(() => restorePreview(wrong, block), /header/)
  for (let i = 0; i < packet.length; i++) {
    assert.throws(() => restorePreview(packet.subarray(0, i), block), /geometry/)
  }
  assert.throws(() => restorePreview(Uint8Array.from([...packet, 0]), block), /payload length/)
})

test('decoder bounds range counts and rejects output above 64 MiB before allocation', () => {
  assert.equal(maxPreviewSize, 64 * 1024 * 1024)
  for (const size of [0, maxPreviewSize + 1, 0xffffffff]) {
    assert.throws(() => restorePreview(changeWord(1, size), block), /geometry table/)
  }
  for (const count of [0, 3, sample.length + 1, 0xffffffff]) {
    assert.throws(() => restorePreview(changeWord(2, count), block), /geometry table/)
  }
})

test('encoder rejects out-of-order, invalid and nonintegral spans', () => {
  for (const span of [[1, 0, 0, 2], [7, 0, 0, 2], [5, -2, 0, 1], [5, 0, -1, 1],
    [5, 0, 0, 0], [5, 0, 0, 1.5]]) {
    assert.throws(() => encodePreview(sample, [[2, 0, 0, 2], span]), /geometry span/)
  }
})
