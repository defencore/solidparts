import { DynamicDrawUsage, InstancedMesh, Mesh, type BufferGeometry, type Group } from 'three'
import type { Variant } from './model'

type Point = [number, number]
type LinkCopy = {source: string, name: string, turn: number, x: number, y: number, z: number}
const linkName = /^(Inner|Outer) link(?: \((?:Inner|Outer) link:(\d+)\))?$/

// The prototype's vertices are already in assembly coordinates. Share its
// buffers and material, assigning each copy its relative native transform.
export function restoreChainLinks(group: Group, copies: LinkCopy[]) {
  for (const {source, name, turn, x, y, z} of copies) {
    const template = group.getObjectByName(source)
    if (!(template instanceof Mesh)) throw new Error('Missing link component')
    const mesh = template.clone()
    mesh.name = name
    mesh.rotation.z = turn
    mesh.position.set(x,y,z)
    group.add(mesh)
  }
}

// Fit the camera and bind each link's motion before replacing the visible
// meshes. The original links still provide exact per-occurrence poses.
export function instanceChainLinks(group: Group) {
  const links = new Map<BufferGeometry, Mesh[]>()
  for (const mesh of group.children) {
    if (!(mesh instanceof Mesh) || !linkName.test(mesh.name)) continue
    if (!links.has(mesh.geometry)) links.set(mesh.geometry, [])
    links.get(mesh.geometry)!.push(mesh)
  }
  const batches: {batch: InstancedMesh, members: Mesh[]}[] = []
  for (const members of links.values()) {
    const first = members[0]
    if (members.length < 2 || members.some(m => !m.visible || m.children.length || m.material !== first.material)) continue
    const batch = new InstancedMesh(first.geometry, first.material, members.length)
    batch.name = first.name
    batch.instanceMatrix.setUsage(DynamicDrawUsage)
    group.remove(...members)
    group.add(batch)
    batches.push({batch, members})
  }
  if (!batches.length) return
  const update = () => {
    for (const {batch, members} of batches) {
      members.forEach((link, i) => {
        link.updateMatrix()
        batch.setMatrixAt(i, link.matrix)
      })
      batch.instanceMatrix.needsUpdate = true
      batch.computeBoundingSphere()
    }
  }
  update()
  return update
}

// A pitch counts one roller-to-roller chord on each wheel and one link
// length along either run. The contact indices match the saved assembly.
function rollerPath({options, specs}: Variant) {
  const pitch = parseFloat(options.Pitch)
  const count = Number(options.Links)
  const small = Number(specs['Input teeth'])
  const large = Number(specs['Output teeth'])
  const a = Number(specs['Input wrap links'])
  const b = Number(specs['Output wrap links'])
  const run = (count - a - b) / 2
  const alpha = Math.PI * (1 - a / small)
  const beta = Math.PI * b / large
  const r1 = pitch / (2 * Math.sin(Math.PI / small))
  const r2 = pitch / (2 * Math.sin(Math.PI / large))
  const x = r1 * Math.cos(alpha)
  const y = r1 * Math.sin(alpha)
  const dy = r2 * Math.sin(beta) - y
  const dx = Math.sqrt((run * pitch) ** 2 - dy ** 2)
  const distance = x + dx - r2 * Math.cos(beta)
  const pin = (index: number): Point => {
    const s = ((index % count) + count) % count
    if (s <= a) {
      const angle = alpha + 2 * Math.PI * s / small
      return [r1 * Math.cos(angle), r1 * Math.sin(angle)]
    }
    if (s < a + run) {
      const t = (s - a) / run
      return [x + t * dx, -y - t * dy]
    }
    if (s <= a + run + b) {
      const angle = -beta + 2 * Math.PI * (s - a - run) / large
      return [distance + r2 * Math.cos(angle), r2 * Math.sin(angle)]
    }
    const t = (count - s) / run
    return [x + t * dx, y + t * dy]
  }
  return {pin, small}
}

// Each inner/outer mesh is one rigid link in assembly coordinates.
// Rotate it around the first pin and carry it along the closed chain path.
export function chainMotion(mesh: Mesh, variant: Variant) {
  const name = linkName.exec(mesh.name)
  if (!name) return
  const {pin, small} = rollerPath(variant)
  const index = 2 * (Number(name[2] || 1) - 1) + Number(name[1] === 'Outer')
  const [x0, y0] = pin(index)
  const [x1, y1] = pin(index + 1)
  const rest = Math.atan2(y1-y0, x1-x0)
  const {x:tx, y:ty, z} = mesh.position
  const base = mesh.rotation.z
  return (radians: number) => {
    const s = index + radians * small / (2 * Math.PI)
    const [x, y] = pin(s)
    const [u, v] = pin(s + 1)
    const angle = Math.atan2(v-y, u-x) - rest
    const c = Math.cos(angle), t = Math.sin(angle)
    mesh.rotation.z = base + angle
    mesh.position.set(x + c*(tx-x0) - t*(ty-y0), y + t*(tx-x0) + c*(ty-y0), z)
  }
}
