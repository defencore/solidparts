// SPG1 stores the literal bytes of a preview and a sorted table of ranges
// copied from shared geometry. Offsets refer to the original, uncompressed
// preview, including its material header. All integers are little endian.
const header = 12, stride = 16
const magic = [83, 80, 71, 49] // SPG1
export const maxPreviewSize = 64 * 1024 * 1024
export const isSharedPreview = bytes => magic.every((byte, i) => bytes[i] === byte)

export function encodePreview(raw, spans) {
  const start = header + stride * spans.length
  const result = new Uint8Array(start + raw.length - spans.reduce((n, span) => n + span[3], 0))
  const view = new DataView(result.buffer)
  result.set(magic)
  view.setUint32(4, raw.length, true)
  view.setUint32(8, spans.length, true)
  let read = 0, write = start
  for (const [i, span] of spans.entries()) {
    const [offset, source, from, length] = span
    if (!span.every(Number.isSafeInteger) || offset < read || length <= 0 ||
        offset + length > raw.length || from < 0 || source < -1)
      throw new Error('Invalid geometry span')
    for (let k = 0; k < 4; k++) view.setUint32(header + stride*i + k*4, span[k], true)
    result.set(raw.subarray(read, offset), write)
    write += offset - read
    read = offset + length
  }
  result.set(raw.subarray(read), write)
  return result
}

// Reassemble the integer delta columns before handling any OBJ indices or
// allocating Three.js buffers. A moving body must never mutate another copy.
export function restorePreview(bytes, packs) {
  if (bytes.length < header || !isSharedPreview(bytes)) throw new Error('Invalid geometry header')
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.length)
  const size = view.getUint32(4, true), count = view.getUint32(8, true)
  let read = header + stride*count, write = 0
  if (!size || size > maxPreviewSize || !count || count > size || read > bytes.length)
    throw new Error('Invalid geometry table')
  const result = new Uint8Array(size)
  for (let i = 0; i < count; i++) {
    const at = header + i*stride
    const offset = view.getUint32(at, true), source = view.getInt32(at+4, true)
    const start = view.getUint32(at+8, true), length = view.getUint32(at+12, true)
    const literal = offset - write
    // Source -1 is a repeated range earlier in this same preview.
    const block = source === -1 ? result : packs[source]
    if (!block || literal < 0 || read + literal > bytes.length || !length ||
        offset + length > size || start + length > (source === -1 ? offset : block.length))
      throw new Error('Invalid geometry reference')
    result.set(bytes.subarray(read, read + literal), write)
    result.set(block.subarray(start, start + length), offset)
    read += literal
    write = offset + length
  }
  if (bytes.length - read !== size - write) throw new Error('Unexpected geometry payload length')
  result.set(bytes.subarray(read), write)
  return result
}
