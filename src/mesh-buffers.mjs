import { splitDeltas } from './mesh-deltas.mjs'

const vertex = 36, normalTag = 37, face = 33 // $, %, ! in the packed OBJ stream
const header = 33 // version and eight little-endian column offsets

// Only the record tags and OBJ labels are needed to size the buffers.
function layout(tags) {
  const decoder = new TextDecoder()
  const bodies = [], libraries = []
  let body, vertices = 0, normals = 0, faces = 0
  for (let pos = 0; pos < tags.length;) {
    const tag = tags[pos++]
    if (tag === vertex || tag === normalTag || tag === face) {
      if (!body) return
      if (tag === vertex) vertices++
      else if (tag === normalTag) normals++
      else { body.faces++; faces++ }
      body.end = pos
      continue
    }
    const end = tags.indexOf(10,pos-1)
    if (end < 0) return
    const line = decoder.decode(tags.subarray(pos-1,end)).trim()
    pos = end + 1
    if (!line || line.startsWith('#')) continue
    if (line.startsWith('mtllib ')) libraries.push(line.slice(7).trim())
    else if (line.startsWith('o ') || line.startsWith('g ')) {
      body = {name:line.slice(2).trim(), material:body?.material || '', start:pos, end:pos, faces:0}
      bodies.push(body)
    } else if (line.startsWith('usemtl ') && body && !body.faces) {
      body.material = line.slice(7).trim()
    } else return // Let OBJLoader handle UVs, plain faces and multi-material meshes.
  }
  if (vertices && normals && faces) return {vertices,normals,faces,bodies,libraries}
}

// Read the packed columns directly. Global OBJ indices and the v2 normal
// predictor continue across bodies, while each body's GPU buffers are private.
function decode(bytes) {
  if ((bytes[0] !== 1 && bytes[0] !== 2) || bytes.length < header) return
  const view = new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
  const cursor = Array.from({length:8}, (_, i) => view.getUint32(1+i*4,true))
  const end = [...cursor.slice(1),bytes.length]
  if (cursor[0] < header || cursor.some((start,i) => start > end[i])) return
  const tags = bytes.subarray(header,cursor[0])
  const info = layout(tags)
  if (!info) return
  // Each value needs at least one byte. Reject truncated inputs before allocating.
  if (cursor.some((start,i) => end[i]-start < (i<3 ? info.vertices : i<6 ? info.normals : 3*info.faces))) return

  function delta(column) {
    let value = 0, shift = 0, digit
    do {
      if (cursor[column] >= end[column] || shift > 28) throw new RangeError('Invalid mesh delta')
      digit = bytes[cursor[column]++]
      value |= (digit & 127) << shift
      shift += 7
    } while (digit & 128)
    return (value >>> 1) ^ -(value & 1)
  }

  const vertices = new Float32Array(info.vertices*3), normals = new Float32Array(info.normals*3)
  const previous = bytes[0] === 2 ? new Uint32Array(info.vertices+1) : null
  const first = new Uint32Array(info.vertices+1)
  const meshes = []
  let v = 0, n = 0, vi = 0, ni = 0, highest = 0
  let x = 0, y = 0, z = 0, nx = 0, ny = 0, nz = 0
  for (const body of info.bodies) {
    const corners = body.faces*3
    const indices = corners <= 65535 ? new Uint16Array(corners) : new Uint32Array(corners)
    const points = new Uint32Array(corners), directions = new Uint32Array(corners)
    const seams = new Map()
    let offset = 0, count = 0
    for (let pos = body.start; pos < body.end;) {
      const tag = tags[pos++]
      if (tag === vertex) {
        vertices[v++] = (x += delta(0)) / 1000
        vertices[v++] = (y += delta(1)) / 1000
        vertices[v++] = (z += delta(2)) / 1000
      } else if (tag === normalTag) {
        normals[n++] = (nx += delta(3)) / 100000
        normals[n++] = (ny += delta(4)) / 100000
        normals[n++] = (nz += delta(5)) / 100000
      } else if (tag === face) {
        for (let corner = 0; corner < 3; corner++) {
          vi += delta(6)
          if (vi < 1 || vi*3 > v) return
          ni = (previous ? previous[vi] || highest+1 : ni) + delta(7)
          if (ni < 1 || ni*3 > n) return
          if (previous) {
            previous[vi] = ni
            highest = Math.max(highest,ni)
          }
          // Smooth surfaces reuse one normal per point. Only hard edges
          // need an extra lookup keyed by both the point and its normal.
          let index = first[vi] - 1
          if (index < 0) {
            index = count
            first[vi] = index+1
          } else if (directions[index] !== ni) {
            const key = (vi-1)*info.normals + ni
            index = seams.get(key) ?? count
            if (index === count) seams.set(key,index)
          }
          if (index === count) {
            points[count] = vi
            directions[count++] = ni
          }
          indices[offset++] = index
        }
      } else pos = tags.indexOf(10,pos-1) + 1
    }
    if (!corners) continue
    const position = new Float32Array(count*3), normal = new Float32Array(count*3)
    for (let i = 0; i < count; i++) {
      first[points[i]] = 0
      for (let axis = 0; axis < 3; axis++) {
        position[3*i+axis] = vertices[(points[i]-1)*3+axis]
        normal[3*i+axis] = normals[(directions[i]-1)*3+axis]
      }
    }
    // WebGL reserves 0xffff for primitive restart. Choose the width by
    // unique vertices even when the triangle stream itself is much longer.
    const index = count <= 65535 && indices instanceof Uint32Array ? new Uint16Array(indices) : indices
    meshes.push({name:body.name,material:body.material,position,normal,index})
  }
  if (cursor.every((pos,i) => pos === end[i])) return {libraries:info.libraries, meshes}
}

export function decodeMesh(bytes) {
  if (bytes[0] === 0) {
    try { bytes = splitDeltas(bytes) } catch { return undefined }
  }
  try { return decode(bytes) } catch (error) {
    if (error instanceof RangeError) return undefined
    throw error
  }
}
