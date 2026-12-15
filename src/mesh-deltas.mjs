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

export function decodeDeltas(bytes) {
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
