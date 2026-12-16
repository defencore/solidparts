import { strFromU8 } from 'fflate'
import { createPreviewLoader } from './preview-loader.mjs'

// Keep CPU data only. Rendering, animation and disposal own separate arrays
// on every visit, including the first one. No Three objects live in this cache.
export function createDecodedPreviewLoader(limit = 24 * 1024 * 1024) {
  const load = createPreviewLoader()
  const cache = new Map()
  let used = 0

  function remove(key) {
    used -= cache.get(key).size
    cache.delete(key)
  }

  return async function loadDecoded(variant, decoder, signal) {
    signal.throwIfAborted()
    // Generated designs can change at the same URL. Only cache static
    // content-addressed previews, including their transport revision.
    const key = /^data\/[^/]+\/[a-f0-9]{20}\.bin$/.test(variant.preview)
      ? JSON.stringify({preview:variant.preview,geometry:variant.geometry}) : undefined
    const hit = cache.get(key)
    if (hit) {
      cache.delete(key)
      cache.set(key,hit)
      return structuredClone(hit.value)
    }

    const data = await load(variant,signal)
    const split = data.indexOf(10)
    const colors = JSON.parse(strFromU8(data.subarray(0,split)))
    const mesh = data.subarray(split+1)
    const buffers = await decoder.decode(mesh,signal)
    signal.throwIfAborted()
    if (!buffers) return {colors,mesh}
    const value = {colors,buffers}
    if (key && typeof structuredClone === 'function') {
      const size = buffers.meshes.reduce((bytes,{position,normal,index}) =>
        bytes + position.byteLength + normal.byteLength + index.byteLength,split)
      if (size <= limit) {
        if (cache.has(key)) remove(key)
        while (used + size > limit || cache.size >= 16) remove(cache.keys().next().value)
        cache.set(key,{size,value:structuredClone(value)})
        used += size
      }
    }
    return value
  }
}
