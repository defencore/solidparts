import { gunzipSync } from 'fflate'
import { isSharedPreview, restorePreview } from './mesh-reuse.mjs'

async function read(url, signal) {
  const response = await fetch(url, { signal })
  if (!response.ok) throw new Error('Mesh unavailable: ' + url)
  const bytes = await response.arrayBuffer()
  signal?.throwIfAborted()
  return gunzipSync(new Uint8Array(bytes))
}

async function verify(raw, id) {
  const subtle = globalThis.crypto?.subtle
  if (!subtle) return
  const digest = await subtle.digest('SHA-256', raw)
  const prefix = Array.from(new Uint8Array(digest, 0, 10), b => b.toString(16).padStart(2, '0')).join('')
  if (prefix !== id) throw new Error('Geometry hash mismatch: ' + id)
}

export function createPreviewLoader(limit = 16 * 1024 * 1024) {
  const cache = new Map()
  let used = 0

  async function pack(id, signal) {
    if (cache.has(id)) return cache.get(id)
    const raw = await read('data/_geometry/' + id + '.bin', signal)
    await verify(raw, id)
    return raw
  }

  function remember(id, bytes) {
    if (bytes.byteLength > limit) return
    if (cache.has(id)) {
      used -= cache.get(id).byteLength
      cache.delete(id)
    }
    cache.set(id, bytes)
    used += bytes.byteLength
    while (used > limit) {
      const oldest = cache.keys().next().value
      used -= cache.get(oldest).byteLength
      cache.delete(oldest)
    }
  }

  /**
   * @param {{preview: string, geometry?: string[]}} variant
   * @param {AbortSignal} [signal]
   */
  async function loadPreview({ preview, geometry }, signal) {
    signal?.throwIfAborted()
    if (geometry !== undefined && (!Array.isArray(geometry) || !geometry.length ||
        geometry.some(id => typeof id !== 'string' || !/^[a-f0-9]{20}$/.test(id)))) {
      throw new Error('Invalid geometry identifiers')
    }
    const [revision, ...ids] = geometry ?? []
    const main = read(revision ? preview + '?g=' + revision : preview, signal)
    // A cache may still return the full standalone model. Its speculative
    // pack requests must not cause an unhandled rejection or delay display.
    const pending = Promise.allSettled(ids.map(id => pack(id, signal)))
    const raw = await main
    signal?.throwIfAborted()
    if (!isSharedPreview(raw)) {
      // A complete legacy preview starts with the JSON material map.
      if (revision && raw[0] !== 123) throw new Error('Invalid preview header')
      return raw
    }
    if (!revision) throw new Error('Missing geometry revision')
    await verify(raw, revision)
    const results = await pending
    signal?.throwIfAborted()
    const packs = results.map(result => {
      if (result.status === 'rejected') throw result.reason
      return result.value
    })
    const restored = restorePreview(raw, packs)
    // Only retain packs used by a complete, successfully restored preview.
    ids.forEach((id, index) => remember(id, packs[index]))
    return restored
  }
  return loadPreview
}
