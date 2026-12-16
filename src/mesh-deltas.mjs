// Reversible text filter for the OBJ subset produced by SolidCraft. Differences
// between nearby coordinates and triangle indices compress better than absolute
// values. Keep body names, materials and unrecognised records verbatim.
const header = '# solidparts-delta-1\n'

// Delta records contain signed integers. Use ZigZag encoding and unsigned LEB128
// so small changes need one byte. All other OBJ lines remain plain UTF-8.
export function encodeDeltas(text) {
  const bytes = new TextEncoder().encode(text)
  if (!text.startsWith(header)) return bytes
  // A leading zero distinguishes the binary stream from older text previews.
  const out = new Uint8Array(bytes.length + 1)
  let pos = 1
  for (let i = header.length; i < bytes.length;) {
    const code = bytes[i]
    if (code !== 33 && code !== 36 && code !== 37) {
      const end = bytes.indexOf(10,i)
      if (end < 0) return bytes
      out.set(bytes.subarray(i,end+1),pos)
      pos += end+1-i
      i = end+1
      continue
    }
    out[pos++] = code
    i++
    for (let n=code === 33 ? 6 : 3; n; n--) {
      const negative = bytes[i] === 45
      if (negative) i++
      let v = 0
      while (bytes[i] >= 48 && bytes[i] <= 57) v = v*10 + bytes[i++]-48
      if (bytes[i++] !== (n === 1 ? 10 : 32) || v > 0x3fffffff) return bytes
      v = 2*v - Number(negative)
      while (v > 127) {
        out[pos++] = 128 | (v & 127)
        v >>>= 7
      }
      out[pos++] = v
    }
  }
  return out.subarray(0,pos)
}

// Split records before gzip. Coordinate deltas have much more in common with
// other deltas on the same axis than with the digit that happens to follow.
// Stream 0 keeps OBJ text and tags. Streams 1–6 store x/y/z for vertices and
// normals, 7–8 the two interleaved index lists. Offsets are little endian.
const streamStart = 1 + 8 * 4
const streamFor = (tag, i) => tag === 33 ? 7 + i%2 : (tag === 36 ? 1 : 4) + i

export function splitDeltas(bytes) {
  if (bytes[0] !== 0) return bytes
  const stream = new Uint8Array(bytes.length)
  const offsets = new Uint32Array(9)
  for (let pos=1; pos<bytes.length;) {
    const tag = bytes[pos++]
    offsets[0]++
    if (tag !== 33 && tag !== 36 && tag !== 37) {
      const end = bytes.indexOf(10,pos-1)
      if (end < 0) throw new Error('Incomplete mesh record')
      offsets[0] += end+1-pos
      pos = end+1
      continue
    }
    for (let i=0; i<(tag === 33 ? 6 : 3); i++) {
      const column = streamFor(tag,i)
      do {
        if (pos >= bytes.length) throw new Error('Incomplete mesh delta')
        stream[pos] = column
        offsets[column]++
      } while (bytes[pos++] & 128)
    }
  }
  const result = new Uint8Array(bytes.length+streamStart-1)
  result[0] = 1
  const view = new DataView(result.buffer)
  let next = streamStart
  for (let i=0; i<9; i++) {
    const size = offsets[i]
    offsets[i] = next
    if (i) view.setUint32(1+4*(i-1),next,true)
    next += size
  }
  for (let i=1;i<bytes.length;i++) result[offsets[stream[i]]++] = bytes[i]
  return result
}

// Face columns contain matching vertex and normal indices. Most corners reuse
// the previous normal at that vertex. Predict the next unused normal for a
// new vertex, and store the exact difference, including at hard edges.
export function predictNormals(bytes, restore = false) {
  if (bytes[0] !== (restore ? 2 : 1)) return bytes
  if (bytes.length < streamStart) throw new Error('Missing mesh delta offsets')
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.length)
  const tagsEnd = view.getUint32(1,true)
  const vertices = view.getUint32(25,true), normals = view.getUint32(29,true)
  if (tagsEnd < streamStart || tagsEnd > vertices || vertices > normals || normals > bytes.length)
    throw new Error('Invalid mesh delta offsets')
  // Each vertex requires at least one record tag. Bound the table by the
  // input length even for corrupt indices. Only the final column changes.
  const previous = new Int32Array(tagsEnd - streamStart + 1)
  const out = new Uint8Array(normals + 5 * (normals - vertices))
  out.set(bytes.subarray(0,normals))
  out[0] = restore ? 1 : 2
  const faces = {pos:vertices, end:normals}, residuals = {pos:normals, end:bytes.length}
  let written = normals, vertex = 0, normal = 0, highest = 0
  function read(column) {
    let value = 0, shift = 0, digit
    do {
      if (column.pos >= column.end || shift > 28) throw new Error('Invalid face delta')
      digit = bytes[column.pos++]
      value |= (digit & 127) << shift
      shift += 7
    } while (digit & 128)
    return (value >>> 1) ^ -(value & 1)
  }
  while (faces.pos < faces.end) {
    vertex += read(faces)
    const delta = read(residuals)
    const prediction = previous[vertex] || highest + 1
    const index = (restore ? prediction : normal) + delta
    const difference = index - (restore ? normal : prediction)
    normal = previous[vertex] = index
    highest = Math.max(highest,index)
    let value = (difference << 1) ^ (difference >> 31)
    while (value > 127) {
      out[written++] = value | 128
      value >>>= 7
    }
    out[written++] = value
  }
  if (residuals.pos !== residuals.end) throw new Error('Unexpected normal delta data')
  return out.subarray(0,written)
}

export function joinDeltas(bytes) {
  if (bytes[0] === 2) bytes = predictNormals(bytes,true)
  if (bytes[0] !== 1) return bytes
  if (bytes.length < streamStart) throw new Error('Missing mesh delta offsets')
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.length)
  const pos = [streamStart]
  for (let i=0; i<8; i++) pos.push(view.getUint32(1+4*i,true))
  const end = [...pos.slice(1),bytes.length]
  if (end.some((limit,i) => limit < pos[i])) throw new Error('Invalid mesh delta offsets')
  const out = new Uint8Array(bytes.length-streamStart+1)
  let written = 1
  while (pos[0]<end[0]) {
    const tag = bytes[pos[0]]
    if (tag !== 33 && tag !== 36 && tag !== 37) {
      const nl = bytes.indexOf(10,pos[0])
      if (nl < 0 || nl>=end[0]) throw new Error('Incomplete mesh record')
      out.set(bytes.subarray(pos[0],nl+1),written)
      written += nl+1-pos[0]
      pos[0] = nl+1
      continue
    }
    pos[0]++
    out[written++] = tag
    for (let i=0; i<(tag===33 ? 6 : 3); i++) {
      const column = streamFor(tag,i)
      do {
        if (pos[column]>=end[column]) throw new Error('Incomplete mesh delta')
        out[written++] = bytes[pos[column]++]
      } while (out[written-1] & 128)
    }
  }
  if (written !== out.length) throw new Error('Unexpected mesh delta data')
  return out
}

export function decodeDeltas(bytes) {
  bytes = joinDeltas(bytes)
  const decoder = new TextDecoder()
  if (bytes[0] !== 0) return decoder.decode(bytes)
  const lines = [header]
  for (let pos=1; pos<bytes.length;) {
    const code = bytes[pos]
    if (code !== 33 && code !== 36 && code !== 37) {
      const end = bytes.indexOf(10,pos)
      if (end < 0) throw new Error('Incomplete mesh record')
      lines.push(decoder.decode(bytes.subarray(pos,end+1)))
      pos = end+1
      continue
    }
    pos++
    let line = String.fromCharCode(code)
    for (let n=code === 33 ? 6 : 3; n; n--) {
      let v=0, shift=0, digit
      do {
        if (pos >= bytes.length || shift>28) throw new Error('Invalid mesh delta')
        digit = bytes[pos++]
        v |= (digit & 127) << shift
        shift += 7
      } while (digit & 128)
      line += ((v >>> 1) ^ -(v & 1)) + (n === 1 ? '\n' : ' ')
    }
    lines.push(line)
  }
  return lines.join('')
}

const point = /^(v|vn) ([-.\d]+) ([-.\d]+) ([-.\d]+)$/gm
const triangle = /^f (\d+)\/\/(\d+) (\d+)\/\/(\d+) (\d+)\/\/(\d+)$/gm

export function packMesh(obj) {
  const vertex = [0,0,0], normal = [0,0,0]
  let vi = 0, ni = 0
  return header + obj.replace(point, (_,kind,x,y,z) => {
    const scale = kind === 'v' ? 1000 : 100000
    const prev = kind === 'v' ? vertex : normal
    const a = Math.round(x*scale), b = Math.round(y*scale), c = Math.round(z*scale)
    const line = (kind === 'v' ? '$' : '%') + (a-prev[0]) + ' ' + (b-prev[1]) + ' ' + (c-prev[2])
    prev[0] = a
    prev[1] = b
    prev[2] = c
    return line
  }).replace(triangle, (_,a,b,c,d,e,f) => {
    const line = '!' + (a-vi) + ' ' + (b-ni) + ' ' + (c-a) + ' ' + (d-b) + ' ' + (e-c) + ' ' + (f-d)
    vi = Number(e)
    ni = Number(f)
    return line
  })
}

export function unpackMesh(obj) {
  if (!obj.startsWith(header)) return obj
  const vertex = [0,0,0], normal = [0,0,0]
  let vi = 0, ni = 0
  return obj.slice(header.length)
    .replace(/^([$%])(-?\d+) (-?\d+) (-?\d+)$/gm, (_,kind,x,y,z) => {
      const scale = kind === '$' ? 1000 : 100000
      const prev = kind === '$' ? vertex : normal
      prev[0] += Number(x)
      prev[1] += Number(y)
      prev[2] += Number(z)
      return (kind === '$' ? 'v ' : 'vn ') + prev[0]/scale + ' ' + prev[1]/scale + ' ' + prev[2]/scale
    })
    .replace(/^!(-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)$/gm, (_,a,b,c,d,e,f) =>
      'f ' + (vi+=Number(a)) + '//' + (ni+=Number(b)) + ' ' + (vi+=Number(c)) + '//' + (ni+=Number(d)) +
      ' ' + (vi+=Number(e)) + '//' + (ni+=Number(f)))
}
