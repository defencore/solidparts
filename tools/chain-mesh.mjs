// Keep one tessellation per native link component. The saved occurrence
// transforms place the other links, including the second row of a duplex chain.
import { strFromU8, unzipSync } from 'fflate'

function pose(occurrence) {
  const matrix = occurrence.transform
  if (!Array.isArray(matrix) || matrix.length !== 4 ||
      !matrix.every(row => row.length === 4 && row.every(Number.isFinite))) return
  const [[c,s], [u,v], [i,j,k], [x,y,z]] = matrix
  if (Math.max(Math.abs(1-c*c-s*s), Math.abs(c-v), Math.abs(s+u),
    Math.abs(i), Math.abs(j), Math.abs(k-1)) > 1e-8) return
  return {turn: Math.atan2(s,c), x,y,z}
}

export function compactChain(obj, bytes, colors) {
  const {occurrences} = JSON.parse(strFromU8(unzipSync(bytes, {
    filter: file => file.name === 'document.json'
  })['document.json']))
  if (!Array.isArray(occurrences) || /^(?:vt|g) /m.test(obj)) return obj
  // Only handle the exporter layout with two sprockets followed by independently
  // indexed blocks of inner and outer links. Otherwise preserve the full OBJ.
  const [header, ...blocks] = obj.split(/^o /m)
  if (blocks.length !== occurrences.length ||
      !blocks[0]?.startsWith('Input sprocket\n') || !blocks[1]?.startsWith('Output sprocket\n')) return obj
  const compact = [header, 'o ' + blocks[0], 'o ' + blocks[1]]
  const templates = new Map()
  const copies = []
  let vertices = 0, normals = 0
  for (const block of blocks.slice(2)) {
    const name = block.slice(0,block.indexOf('\n'))
    const match = /^(Inner link|Outer link)(?: \((.+)\))?$/.exec(name)
    if (!match) return obj
    const [,source,instance] = match
    const occurrence = occurrences.find(o => o.name === (instance || source + ':1'))
    if (!occurrence) return obj
    const target = pose(occurrence)
    if (!target) return obj
    if (!instance) {
      // Skipped blocks still count toward the exporter's global OBJ indices.
      if (templates.has(source) || /^f (?!\d+\/\/\d+ \d+\/\/\d+ \d+\/\/\d+$)/m.test(block)) return obj
      compact.push('o ' + block.replace(/(\d+)\/\/(\d+)/g, (_,v,n) =>
        (Number(v)-vertices) + '//' + (Number(n)-normals)))
      templates.set(source, {...target, component:occurrence.component})
    } else {
      const base = templates.get(source)
      if (!base || base.component !== occurrence.component) return obj
      const turn = target.turn - base.turn
      const c = Math.cos(turn), s = Math.sin(turn)
      copies.push({source, name, turn, x:target.x-c*base.x+s*base.y,
        y:target.y-s*base.x-c*base.y, z:target.z-base.z})
      vertices += block.match(/^v /gm)?.length || 0
      normals += block.match(/^vn /gm)?.length || 0
    }
  }
  if (templates.size !== 2 || !copies.length) return obj
  colors.chainLinks = copies
  return compact.join('')
}
