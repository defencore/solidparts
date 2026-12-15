// Reversible text filter for the OBJ subset produced by SolidCraft. Differences
// between nearby coordinates and triangle indices compress better than absolute
// values. Keep body names, materials and unrecognised records verbatim.
const header = '# solidparts-delta-1\n'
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
