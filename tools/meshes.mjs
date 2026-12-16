// Tessellate the exact native downloads. The site never reconstructs parts from labels.
import { execFile } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync } from 'node:fs'
import { mkdir, mkdtemp, readFile, readdir, rename, rm, writeFile } from 'node:fs/promises'
import { availableParallelism } from 'node:os'
import { basename, join, resolve } from 'node:path'
import { promisify } from 'node:util'
import { pathToFileURL } from 'node:url'
import { gzip, gunzipSync } from 'node:zlib'
import { unzipSync, strFromU8 } from 'fflate'
import { decodeDeltas, encodeDeltas, joinDeltas, splitDeltas, predictNormals, packMesh, unpackMesh } from '../src/mesh-deltas.mjs'
import { compactChain } from './chain-mesh.mjs'

const run = promisify(execFile)
const compress = promisify(gzip)
const mac = '/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli'
const cli = process.env.SOLIDCRAFT_CLI || (existsSync(mac) ? mac : 'solidcraft-cli')
const cache = resolve('.cache/geometry')
// The plugin validates the public filename against the original .sc bytes.
// Keep transport revisions private to the geometry cache.
export const hash = (bytes, revision = 'obj-v5') => createHash('sha256').update(revision).update(bytes).digest('hex').slice(0, 20)
export const meshKeys = bytes => ({hash:hash(bytes), cacheHash:hash(bytes,'obj-v6')})

// Limit tessellation on long cylindrical surfaces and repeated rolling elements.
// The source archive still defines the public URL. Include the display recipe
// in the local cache key so restored geometry follows the current tolerance.
function previewRecipe(file) {
  // Preserve the small entry tapers and radial lock details in isolated views.
  if (/\/edm-(guide|guide-sleeve|die-retainer|guide-trim)\//.test(file)) return .003
  if (file.includes('/cnc/machines/openprinters/')) return .09
  if (file.includes('/machines/edm/wire-edm/')) return .18
  if (file.includes('/machines/edm/edm-wire-feed/')) return .06
  if (file.includes('/edm-tool-diamond/')) return .002
  if (file.includes('/cnc/machines/')) return .35
  if (file.includes('/cnc/machine-parts/')) return .12
  if (file.includes('/robotics/')) {
    // A full-size positioner, mobile platform or arm can span several metres.
    if (/\/(mobile|rotary|robots|axis)(-stock)?\//.test(file)) return .24
    return file.includes('/joint-motors') ? .045 : .09
  }
  if (file.includes('/motion/bearings/')) return 'bearing-0.0018'
  if (/\/(?:shaft-hardware\/(?:round-shaft|d-shaft|keyed-shaft|stepped-shaft)|linear-guides|linear-motion|belt-drives|lead-screws)\//.test(file)) return .055
  if (/\/(?:fluid|wiring|electronics|joining-plates|frame-brackets|ventilation|end-caps|tooling|workholding|locating|drill-jigs|controls|handwheels|fan-mounts|sensors)\//.test(file)) return .035
}

async function solidcraft(args) {
  try {
    // The Python launcher also reads SOLIDCRAFT_CLI. Do not point it back at itself.
    const env = { ...process.env, SOLIDCRAFT_GPU: 'cpu' }
    delete env.SOLIDCRAFT_CLI
    return await run(cli, args, { timeout: 180000, maxBuffer: 10_000_000, env })
  } catch (error) {
    if (error.code === 'ENOENT') throw new Error('Install the SolidCraft CLI or set SOLIDCRAFT_CLI to its executable. See README.md.')
    throw error
  }
}

export async function thumbnail(file, key) {
  const out = join(cache, key + '.png')
  if (!existsSync(out)) {
    await mkdir(cache, { recursive: true })
    await solidcraft(['snapshot', file, '--out', out, '--no-grid', '--no-axes', '--transparent', '--width', '800', '--height', '700'])
  }
  return out
}

export async function exportMesh(file, key, folder = cache, chain = file.includes('/chain-drives/'), prior) {
  const out = join(folder, key + '.bin')
  if (existsSync(out)) return out
  await mkdir(folder, { recursive: true })
  // Independent CLI runs may request the same uncached part concurrently.
  // Keep intermediates private and expose only a complete preview by atomic rename.
  const work = await mkdtemp(join(folder, '.export-'))
  try {
    const result = join(work, key + '.bin')
    // Repack v5 exports only for the same source and display tolerance.
    if (prior && existsSync(prior)) {
      const raw = gunzipSync(await readFile(prior))
      const split = raw.indexOf(10) + 1
      await savePreview(result, raw.subarray(0,split), joinDeltas(raw.subarray(split)))
    } else {
      await writeMesh(file, join(work, key + '.obj'), join(work, key + '.mtl'), result, chain, folder === cache)
    }
    await rename(result, out)
  } finally {
    await rm(work, {recursive:true, force:true})
  }
  return out
}

async function savePreview(out, metadata, bytes) {
  const columns = predictNormals(splitDeltas(bytes))
  if (Buffer.compare(joinDeltas(columns),bytes)) throw new Error('Preview columns mismatch')
  await writeFile(out, await compress(Buffer.concat([Buffer.from(metadata), columns])))
}

async function saveMesh(out, metadata, obj, compact) {
  const packed = compact ? packMesh(obj) : obj
  // Fall back to plain OBJ if an export ever exceeds our decimal precision.
  const text = compact && unpackMesh(packed) !== obj ? obj : packed
  const bytes = encodeDeltas(text)
  if (decodeDeltas(bytes) !== text) throw new Error('Preview encoding mismatch')
  await savePreview(out, metadata, bytes)
}

async function writeMesh(file, obj, mtl, out, chain, compact) {
  let chord = .018
  const recipe = previewRecipe(file)
  if (typeof recipe === 'number') {
    chord = recipe
  } else if (file.includes('/sections/round-tube/')) {
    chord = .065
  } else if (file.includes('/cnc/steppers/') || file.includes('/motion/shaft-supports/')) {
    chord = .04
  } else if (file.includes('/enclosures/feet/') || file.includes('/cable-routing/panel-grommet/')) {
    chord = .03
  } else if (file.includes('/cnc/rails/profile-') || file.includes('/cnc/pneumatics/')) {
    // Long journals otherwise accumulate hundreds of redundant axial rings.
    // Cap the display chord in mm. This does not change the native profile.
    if (file.includes('/rails/profile-')) chord = .09
    else if (file.includes('-air-cylinder/')) chord = .07
    else if (file.includes('/pneumatic-tube/')) chord = .04
  } else if (file.includes('/twisted-cord/')) {
    // Keep the transverse section round even on a long three-strand helix.
    const archive = unzipSync(await readFile(file), {filter: entry => entry.name === 'document.json'})
    const doc = JSON.parse(strFromU8(archive['document.json']))
    chord = parseFloat(doc.params.find(p => p.name === 'Diameter').expr) * .0045
  } else if (file.includes('/retaining-rings/') || file.includes('/springs/')) {
    const archive = unzipSync(await readFile(file), {filter: entry => entry.name === 'document.json'})
    const doc = JSON.parse(strFromU8(archive['document.json']))
    const sizes = ['ShaftDiameter','BoreDiameter','Outside','OuterDiameter','MeanDiameter','LargeDiameter']
    const diameter = parseFloat(doc.params.find(p => sizes.includes(p.name))?.expr)
    // A coil fills several screen widths along its helix. Keep the display
    // tolerance proportional to coil size without changing the native wire.
    const coil = file.includes('/springs/') && doc.params.some(p => p.name === 'WireDiameter')
    if (diameter > 0) chord = coil ? diameter * .0025 : Math.min(.065, Math.max(.003, diameter * .001))
  } else if (file.includes('/bearings/')) {
    // The same screen space may represent a 3 mm miniature or a 360 mm outer ring.
    // Scale display tessellation with the envelope. The native solid is unchanged.
    const archive = unzipSync(await readFile(file), {filter: entry => entry.name === 'document.json'})
    const doc = JSON.parse(strFromU8(archive['document.json']))
    const diameter = parseFloat(doc.params.find(p => p.name === 'OuterDiameter')?.expr)
    if (diameter > 0) chord = Math.min(.3, Math.max(.006, diameter * .0018))
  }
  const result = await solidcraft(['run', file, '--chord', String(chord), '--out', obj])
  const report = JSON.parse(result.stdout)
  if (!report.bodies.length || report.bodies.some(b => !b.closed || !(b.volume_mm3 > 0))) {
    throw new Error('Expected closed solid bodies in ' + file)
  }
  const colors = {}
  if (existsSync(mtl)) {
    for (const match of (await readFile(mtl, 'utf8')).matchAll(/^newmtl (.+)\nKd (.+)$/gm)) {
      colors[match[1]] = match[2].split(' ').map(Number)
    }
  }
  // Keep CAD vertex normals at hard edges and analytic curves. Compact the text
  // to 1 µm positions and 5-decimal normals before transport compression.
  let source = await readFile(obj, 'utf8')
  if (chain) source = compactChain(source, await readFile(file), colors)
  const text = source.replace(/^(v|vn) (.+)$/gm, (_, type, values) =>
    type + ' ' + values.split(' ').map(x => +Number(x).toFixed(type === 'v' ? 3 : 5)).join(' '))
  await saveMesh(out, JSON.stringify(colors) + '\n', text, compact)
}

// Only content-addressed preview files in our build cache are disposable.
// Call after a complete catalog export so a failed build retains usable previews.
export async function pruneGeometry(previews) {
  if (!existsSync(cache)) return
  const live = new Set(previews.map(path => basename(path, '.bin')))
  const cached = new Set()
  for (const key of live) cached.add(pending.has(key) ? basename(await pending.get(key),'.bin') : key)
  for (const name of await readdir(cache)) {
    const match = /^([a-f0-9]{20})\.(bin|png)$/.exec(name)
    if (match && !(match[2] === 'bin' ? cached : live).has(match[1])) await rm(join(cache, name), {force:true})
  }
}

function cacheKey(file, key) {
  const recipe = previewRecipe(file)
  return recipe ? hash(key, String(recipe)) : key
}

const pending = new Map()
export function mesh(file, {hash:key,cacheHash}) {
  if (!pending.has(key)) {
    const prior = join(cache, cacheKey(file,key) + '.bin')
    pending.set(key, exportMesh(file,cacheKey(file,cacheHash),cache,file.includes('/chain-drives/'),prior))
  }
  return pending.get(key)
}

export async function inParallel(tasks) {
  const limit = Number(process.env.MESH_WORKERS) || 4
  const workers = Math.min(Math.max(1, Math.floor(limit)), availableParallelism(), tasks.length)
  const queue = tasks.values()
  await Promise.all(Array.from({length: workers}, async () => {
    for (const task of queue) await task()
  }))
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const paths = (await readdir('catalog', { recursive: true })).filter(p =>
    basename(p) === 'model.sc' || /\/variants\/[^/]+\.sc$/.test(p))
  await inParallel(paths.map(path => async () => {
    const file = join('catalog', path)
    await mesh(file, meshKeys(await readFile(file)))
  }))
  console.log('Prepared ' + paths.length + ' model previews.')
}
