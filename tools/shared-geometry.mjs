// Factor the final static previews only. The tessellation cache, dynamic
// generator and all standalone SolidCraft files remain independent.
import { hash } from 'node:crypto'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { gzipSync, gunzipSync } from 'node:zlib'
import { encodePreview, maxPreviewSize, restorePreview } from '../src/mesh-reuse.mjs'

const id = bytes => hash('sha256', bytes, 'hex').slice(0, 20)
const minPack = 8192, maxPacks = 3

// Split the eight coordinate, normal and index streams at content-defined
// boundaries. After a different placement or an edited feature the boundaries
// resynchronize, so unchanged regions still match at different byte offsets.
const gear = Uint32Array.from({length:256}, (_, i) =>
  Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(i*i + 1, 0x85ebca6b))

// SolidCraft writes one run of vertices, normals and faces per body. Leave
// the first delta of each stream (placement or global index) in the preview.
// The rest can be shared even if the bodies have different names or finishes.
function indexGeometry(raw, file, blocks) {
  const base = raw.indexOf(10) + 1
  if (!base || base+33 > raw.length || raw.length > maxPreviewSize || raw[base] !== 2) return
  const cursor = Array.from({length:8}, (_, i) => base + raw.readUInt32LE(base+1+i*4))
  const ends = [...cursor.slice(1), raw.length]
  if (cursor[0] < base+33 || cursor.some((pos, i) => pos > ends[i])) return
  const tags = raw.toString('latin1', base+33, cursor[0])
  const ranges = []
  const bodies = [...tags.matchAll(/(?:^|\n)(\$+)(%+)(!+)/g)]
  for (const [, vertices, normals, faces] of bodies) {
    for (let i = 0; i < 8; i++) {
      let count = i < 3 ? vertices.length : i < 6 ? normals.length : faces.length*3
      let pos = cursor[i]
      while (raw[pos++] & 128) {}
      const start = pos
      while (--count > 0) {
        if (pos >= ends[i]) return
        while (raw[pos++] & 128) {}
      }
      cursor[i] = pos
      if (pos-start >= 96) ranges.push([start, pos])
    }
  }
  // Nonstandard OBJ layouts stay as self-contained previews.
  if (cursor.some((pos, i) => pos !== ends[i])) return
  // Visit ranges in physical order so a local copy only points backwards.
  ranges.sort((a,b) => a[0] - b[0])
  for (const [from, end] of ranges) {
    // Prefer complete streams in assemblies. In a single solid, look for
    // common sections between different sizes instead.
    if (bodies.length > 1) add(from, end)
    else {
      let start = from
      while (start + 256 <= end) {
        let pos = start + 224, rolling = 0
        const limit = Math.min(end, start + 4096)
        while (pos < limit) {
          rolling = (rolling << 1) + gear[raw[pos++]]
          if (!(rolling & 1023)) break
        }
        if (end - pos < 128) pos = end
        add(start,pos)
        start = pos
      }
    }
  }
  function add(start, end) {
    const key = id(raw.subarray(start, end))
    const block = blocks.get(key)
    if (block) {
      block.copies ??= []
      block.copies.push({file, start})
    } else blocks.set(key, {file, start, length:end-start})
  }
}

// Bundle only ranges with exactly the same consumers. A small bearing should
// never have to fetch the entire machine it is installed in.
function groupBlocks(blocks) {
  const groups = new Map()
  for (const block of blocks.values()) {
    if (!block.copies) continue
    const first = new Map([[block.file, block.start]])
    for (const {file, start} of block.copies) {
      if (first.has(file)) file.copies.push([start, -1, first.get(file), block.length])
      else first.set(file, start)
    }
    if (first.size < 2) continue
    const users = [...first.keys()]
    const key = users.map(f => f.index).join(',')
    if (!groups.has(key)) groups.set(key, {users, blocks:[], length:0})
    const group = groups.get(key)
    group.blocks.push({first, length:block.length})
    group.length += block.length
  }
  blocks.clear()
  return [...groups.values()].filter(g => g.length >= minPack)
}

async function plan(files) {
  const blocks = new Map()
  for (const file of files) indexGeometry(gunzipSync(await readFile(file.path)), file, blocks)
  for (const group of groupBlocks(blocks)) {
    const [first] = group.users
    first.groups.push(group)
  }
  for (const file of files) {
    if (!file.groups.length) continue
    const source = gunzipSync(await readFile(file.path))
    for (const group of file.groups) {
      const raw = Buffer.alloc(group.length)
      let offset = 0
      for (const block of group.blocks) {
        const start = block.first.get(file)
        source.copy(raw, offset, start, start + block.length)
        offset += block.length
      }
      const compressed = gzipSync(raw, {level:9})
      if (compressed.length < minPack) continue
      const pack = {raw, compressed, key:id(raw), users:new Set()}
      for (const user of group.users) {
        let start = 0
        const spans = group.blocks.map(block => {
          const range = [block.first.get(user), start, block.length]
          start += block.length
          return range
        })
        user.packs.push({pack, spans})
      }
    }
    file.groups.length = 0
  }
}

function compact(file, original, candidates) {
  const raw = gunzipSync(original)
  const spans = file.copies.slice()
  const packs = candidates.map(({pack, spans:parts}, index) => {
    for (const [offset, start, length] of parts) spans.push([offset, index, start, length])
    return pack
  })
  spans.sort((a,b) => a[0] - b[0])
  const encoded = encodePreview(raw, spans)
  const bytes = gzipSync(encoded, {level:9})
  // Allow a small framing cost on first use, with every pack counted.
  const coldSize = packs.reduce((n, pack) => n + pack.compressed.length, bytes.length)
  if (bytes.length + 1024 >= original.length || coldSize > original.length * 1.01 + 512) return
  // Check geometry, labels and materials together, including local copies.
  if (!raw.equals(restorePreview(encoded, packs.map(pack => pack.raw))))
    throw new Error('Shared geometry does not reproduce ' + file.path)
  return {bytes, geometry:[id(encoded), ...packs.map(pack => pack.key)]}
}

export async function shareGeometry(output, variants) {
  // Multiple options can point at the same physical file.
  const unique = new Map()
  for (const variant of variants) {
    const url = variant.preview
    if (!unique.has(url)) unique.set(url, {
      index:unique.size, path:join(output, url.slice('data/'.length)),
      variants:[], groups:[], copies:[], packs:[]
    })
    unique.get(url).variants.push(variant)
  }
  const files = [...unique.values()]
  await plan(files)
  const pending = new Set()
  for (const file of files) {
    file.packs.sort((a,b) => b.pack.compressed.length - a.pack.compressed.length)
    file.packs = file.packs.slice(0, maxPacks)
    for (const {pack} of file.packs) pack.users.add(file)
    if (file.packs.length || file.copies.length) pending.add(file)
  }
  // If a cold load grows too much, keep its standalone file. Revisit any
  // remaining user of a pack that would no longer be shared.
  for (const file of pending) {
    pending.delete(file)
    const original = await readFile(file.path)
    file.size = original.length
    const active = file.packs.filter(({pack}) => pack.users.size > 1)
    file.result = active.length || file.copies.length ? compact(file, original, active) : undefined
    if (!file.result) {
      for (const {pack} of active) {
        pack.users.delete(file)
        if (pack.users.size === 1) for (const last of pack.users) pending.add(last)
      }
    }
  }
  const packs = new Map()
  let saved = 0, count = 0
  for (const file of files) {
    if (!file.result) continue
    for (const {pack} of file.packs) if (pack.users.size > 1) packs.set(pack.key, pack.compressed)
    saved += file.size - file.result.bytes.length
    count++
  }
  for (const bytes of packs.values()) saved -= bytes.length
  if (saved <= 0) return {count:0, packs:0, saved:0}
  if (packs.size) await mkdir(join(output, '_geometry'), {recursive:true})
  for (const [key, bytes] of packs) await writeFile(join(output, '_geometry', key+'.bin'), bytes)
  for (const file of files) {
    if (!file.result) continue
    await writeFile(file.path, file.result.bytes)
    for (const variant of file.variants) variant.geometry = file.result.geometry
  }
  return {count, packs:packs.size, saved}
}
