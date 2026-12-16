import { decodeMesh } from './mesh-buffers.mjs'

self.onmessage = ({data: {id, bytes}}) => {
  const result = decodeMesh(bytes)
  const buffers = result?.meshes.flatMap(({position,normal,index}) =>
    [position.buffer, normal.buffer, index.buffer])
  self.postMessage({id, result}, buffers ?? [])
}
