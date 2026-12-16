import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { test } from 'node:test'
import { gzipSync } from 'node:zlib'
import { encodePreview } from '../src/mesh-reuse.mjs'
import { createPreviewLoader } from '../src/preview-loader.mjs'

const bytes = text => new TextEncoder().encode(text)
const hash = data => createHash('sha256').update(data).digest('hex').slice(0, 20)
const packURL = id => 'data/_geometry/' + id + '.bin'
const preview = 'data/washer/preview.bin'

function server(t) {
  const files = new Map(), requests = []
  t.mock.method(globalThis, 'fetch', async (url, { signal }) => {
    requests.push(url)
    const data = files.get(url)
    if (typeof data === 'function') return data(signal)
    return data ? new Response(gzipSync(data)) : new Response(null, { status: 404 })
  })
  function add(...parts) {
    const packs = parts.map(bytes)
    const raw = bytes('{}\n' + parts.join('') + '\n')
    let offset = 3
    const main = encodePreview(raw, packs.map((pack, i) => {
      const span = [offset, i, 0, pack.length]
      offset += pack.length
      return span
    }))
    const geometry = [hash(main), ...packs.map(hash)]
    const url = preview + '?g=' + geometry[0]
    const urls = geometry.slice(1).map(packURL)
    files.set(url, main)
    urls.forEach((url, i) => files.set(url, packs[i]))
    return { variant: { preview, geometry }, raw, main, url, urls }
  }
  return { files, requests, add }
}

test('standalone previews work with and without a newer catalog entry', async t => {
  const { files, requests, add } = server(t)
  const load = createPreviewLoader()
  const { variant, raw, url, urls } = add('legacy geometry')
  files.set(preview, raw)
  assert.deepEqual(await load({ preview }), raw)
  assert.deepEqual(requests, [preview])
  files.set(url, raw)
  files.delete(urls[0])
  assert.deepEqual(await load(variant), raw)
})

test('main and packs start together and restore in table order, including local repeats', async t => {
  const { files, requests, add } = server(t)
  const load = createPreviewLoader()
  const { variant, raw, main, url, urls } = add('first', 'second')
  const delayed = Promise.withResolvers()
  files.set(url, () => delayed.promise)
  const result = load(variant)
  assert.deepEqual(requests, [url, ...urls])
  delayed.resolve(new Response(gzipSync(main)))
  assert.deepEqual(await result, raw)
  const repeated = bytes('{}\nfirstfirst\n')
  const local = encodePreview(repeated, [[8, -1, 3, 5]])
  const id = hash(local)
  files.set(preview + '?g=' + id, local)
  assert.deepEqual(await load({ preview, geometry: [id] }), repeated)
})

test('invalid identifiers never reach fetch, and a shared response requires a revision', async t => {
  const { files, requests, add } = server(t)
  const load = createPreviewLoader()
  const { main } = add('one')
  for (const geometry of [[], null, 'bad', ['0'.repeat(20), '../outside'], ['A'.repeat(20)], [12]]) {
    await assert.rejects(load({ preview, geometry }), /Invalid geometry identifiers/)
  }
  assert.deepEqual(requests, [])
  files.set(preview, main)
  await assert.rejects(load({ preview }), /Missing geometry revision/)
})

test('a missing, damaged or mismatched pack cannot leave a partial model or poison a retry', async t => {
  const { files, add } = server(t)
  const load = createPreviewLoader()
  const { variant, raw, url, main, urls } = add('base', 'moving')
  files.delete(urls[1])
  await assert.rejects(load(variant), /unavailable/)
  files.set(urls[1], () => new Response('corrupt gzip'))
  await assert.rejects(load(variant), /gzip/i)
  files.set(urls[1], bytes('broken'))
  await assert.rejects(load(variant), /hash mismatch/)
  files.set(urls[1], bytes('moving'))
  const altered = main.slice()
  altered[altered.length - 1] ^= 1
  files.set(url, altered)
  await assert.rejects(load(variant), /hash mismatch/)
  files.set(url, main)
  assert.deepEqual(await load(variant), raw)
})

test('pack cache evicts the least recently used bytes and skips oversized entries', async t => {
  const { requests, add } = server(t)
  const load = createPreviewLoader(5)
  const a = add('aa'), b = add('bbb'), c = add('cc'), large = add('dddddd')
  for (const item of [a, b, a, c, large, large, a, b]) {
    assert.deepEqual(await load(item.variant), item.raw)
  }
  assert.deepEqual(requests.filter(url => url.includes('_geometry/')),
    [a, b, c, large, large, b].map(item => item.urls[0]))
})

test('aborted loads leave no cached packs and a new selection can load normally', async t => {
  const { files, requests, add } = server(t)
  const load = createPreviewLoader()
  const { variant, raw, main, url, urls } = add('same')
  const controller = new AbortController()
  files.set(url, signal => {
    assert.equal(signal, controller.signal)
    return new Promise((_, reject) => signal.addEventListener('abort', () => reject(signal.reason)))
  })
  const pending = load(variant, controller.signal)
  controller.abort()
  await assert.rejects(pending, { name: 'AbortError' })
  await assert.rejects(load(variant, controller.signal), { name: 'AbortError' })
  files.set(url, main)
  assert.deepEqual(await load(variant), raw)
  assert.deepEqual(requests, [url, ...urls, url, ...urls])
})
