import { BufferAttribute, BufferGeometry, Group, Mesh, MeshPhongMaterial } from 'three'
import { decodeMesh } from './mesh-buffers.mjs'

export function buildGeometry({libraries, meshes}) {
  const group = new Group()
  group.materialLibraries = libraries
  for (const {name, material, position, normal, index} of meshes) {
    const geometry = new BufferGeometry()
    geometry.setAttribute('position', new BufferAttribute(position,3))
    geometry.setAttribute('normal', new BufferAttribute(normal,3))
    geometry.setIndex(new BufferAttribute(index,1))
    const mesh = new Mesh(geometry,new MeshPhongMaterial())
    mesh.name = name
    mesh.material.name = material
    group.add(mesh)
  }
  return group
}

export function readGeometry(columns) {
  const data = decodeMesh(columns)
  if (data) return buildGeometry(data)
}
