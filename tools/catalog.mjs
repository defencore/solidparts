import assert from 'node:assert/strict'
import { constants } from 'node:fs'
import { copyFile, mkdir, readFile, realpath, readdir, writeFile, rm } from 'node:fs/promises'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { parse } from 'yaml'
import { unzipSync } from 'fflate'
import { hash, inParallel, mesh, pruneGeometry, thumbnail } from './meshes.mjs'
import { addMountJobs } from './shaft-mounts.mjs'

const id = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
// Production writes directly into the site instead of staging a second copy for Vite.
const output = resolve(process.argv.includes('--dist') ? 'dist/data' : 'public/data')
const ensure = (condition, file, message) => assert(condition, file + ': ' + message)

async function inside(dir, child) {
  ensure(typeof child === 'string' && child, dir, 'Expected a relative path')
  const path = await realpath(resolve(dir, child))
  ensure(path.startsWith(dir + '/'), child, 'Path must stay within its directory')
  return path
}

function record(values, file) {
  ensure(values && typeof values === 'object' && !Array.isArray(values), file, 'Expected a mapping')
  return Object.fromEntries(Object.entries(values).map(([key, value]) => {
    ensure(key.trim() && ['number','string'].includes(typeof value) && String(value).trim(), file, 'Invalid value for ' + key)
    return [key, String(value)]
  }))
}

// Describe the controls in the actual download, including files with an optional
// seat cutter. Skip internal dimensions and calculated outputs.
export function editing(doc) {
  const params = doc.params.filter(p => !p.model)
  const favorites = new Set(doc.favorites || [])
  const inputs = new Set(doc.configs?.columns.map(c => c.param))
  const names = params.filter(p => (!favorites.size || favorites.has(p.name)) &&
    (/^-?[\d.]+\s*(mm|deg|°)?$/.test(p.expr) || inputs.has(p.name) || ['FaceWidth','PedalAngle'].includes(p.name)))
    .map(p => p.name)
  const rows = doc.configs?.rows || []
  const index = doc.configs?.columns.findIndex(c => c.param === 'Ratio') ?? -1
  const ratios = index < 0 ? [] : [...new Set(rows.map(row => Number(row.cells[index])).filter(x => x > 0))].sort((a,b) => a-b)
  const mode = params.find(p => p.name === 'FullThread')
  const thread = mode && {full: mode.expr === '1', length: params.find(p => p.name === 'ThreadLength').expr}
  const first = params.find(p => names.includes(p.name) && /^-?[\d.]+\s*(mm|deg|°)?$/.test(p.expr))
  const example = !thread && first && first.name + ' = ' + first.expr
  return {names, rows:rows.length, ...(example && {example}), ...(thread && {thread}), ...(ratios.length > 1 && names.includes('Ratio') && {ratios})}
}

export function validateBom(items) {
  const byId = new Map(items.map(item => [item.id, item]))
  const complete = new Set()
  function walk(item, parents = []) {
    if (complete.has(item.id)) return
    ensure(!parents.includes(item.id), item.id, 'Cyclic bill of materials')
    const seen = new Set()
    for (const row of item.bom || []) {
      ensure(byId.has(row.item), item.id, 'Unknown component ' + row.item)
      ensure(Number.isInteger(row.quantity) && row.quantity > 0, item.id, 'Invalid component quantity')
      ensure(/^[A-Z][A-Z0-9]*\.\d{2}\.\d{2}\.\d{3}$/.test(row.code) && !seen.has(row.code), item.id, 'Invalid or repeated designation ' + row.code)
      seen.add(row.code)
      walk(byId.get(row.item), parents.concat(item.id))
    }
    complete.add(item.id)
  }
  items.forEach(item => walk(item))
}

export async function collect(root = 'catalog') {
  const items = [], groups = [], jobs = []
  const visited = new Set()
  async function read(path) {
    ensure(!visited.has(path), path, 'Already listed')
    visited.add(path)
    const data = parse(await readFile(path, 'utf8'), { maxAliasCount: 10 })
    for (const key of ['name', 'description']) {
      ensure(typeof data?.[key] === 'string' && data[key].trim(), path, 'Missing ' + key)
    }
    return data
  }
  async function addItem(file, group) {
    const dir = dirname(file)
    const key = basename(dir)
    ensure(id.test(key) && !items.some(item => item.id === key), file, 'Item folder must be a unique lowercase slug')
    const data = await read(file)
    const names = await readdir(dir)
    ensure((await readFile(await inside(dir, 'README.md'), 'utf8')).trim(), file, 'Empty README.md')
    const base = 'data/' + key + '/'
    const out = join(output, key)
    const saved = new Map()
    async function save(model) {
      const path = await inside(dir, model)
      if (saved.has(path)) return saved.get(path)
      ensure(path.endsWith('.sc'), path, 'Expected a .sc file')
      const bytes = await readFile(path)
      const files = unzipSync(bytes, { filter: f => f.name === 'document.json' || f.name === 'container.json' })
      const doc = JSON.parse(new TextDecoder().decode(files['document.json']))
      ensure(files['container.json'] && doc.format?.startsWith('solidcraft/') && doc.features?.length, path, 'Invalid SolidCraft model')
      const local = relative(dir, path)
      ensure(/^[\w./ -]+$/.test(local), file, 'Use URL-safe model paths')
      jobs.push(async () => {
        await mkdir(dirname(join(out, local)), { recursive: true })
        await copyFile(path, join(out, local))
      })
      const asset = { path, url: base + local, hash: hash(bytes), edit: editing(doc) }
      saved.set(path, asset)
      return asset
    }
    async function printable(model) {
      const path = await inside(dir, model)
      const local = relative(dir, path)
      ensure(/^[\w/-]+\.stl$/.test(local), path, 'Expected a local binary STL')
      const bytes = await readFile(path)
      ensure(bytes.length > 84 && bytes.length === 84 + bytes.readUInt32LE(80)*50, path, 'Invalid STL triangle count')
      jobs.push(async () => {
        await mkdir(dirname(join(out, local)), {recursive:true})
        await copyFile(path, join(out, local))
      })
      return base + local
    }
    const model = data.model || (names.includes('model.sc') ? 'model.sc' : names.find(n => n.endsWith('.sc')))
    const defaultFile = await save(model)
    const render = names.find(n => /^render\.(webp|png|jpg)$/.test(n))
    const image = render || 'render.png'
    jobs.push(async () => {
      const source = render ? await inside(dir, render) : await thumbnail(defaultFile.path, defaultFile.hash)
      await mkdir(out, { recursive: true })
      await copyFile(source, join(out, image))
    })
    const variants = []
    const choices = new Set()
    for (const config of data.variants || [{ id: 'default' }]) {
      ensure(id.test(config.id) && !variants.some(v => v.id === config.id), file, 'Invalid or duplicate variant ' + config.id)
      const options = record(config.options || {}, file)
      const signature = JSON.stringify(Object.entries(options).sort())
      ensure(!choices.has(signature), file, 'Duplicate set of options for ' + config.id)
      choices.add(signature)
      if (variants.length) ensure(Object.keys(options).sort().join() === Object.keys(variants[0].options).sort().join(), file, 'Inconsistent option names')
      const asset = await save(config.model || (variants.length ? 'variants/' + config.id + '.sc' : model))
      const preview = asset.hash + '.bin'
      jobs.push(async () => {
        const source = await mesh(asset.path, asset.hash)
        await mkdir(out, { recursive: true })
        await copyFile(source, join(out, preview), constants.COPYFILE_FICLONE)
      })
      const kit = config.kitModel && await save(config.kitModel)
      variants.push({ id: config.id, options, specs: record(config.specs || {}, file), seat: record(config.seat || {}, file),
        printModel: config.printModel ? await printable(config.printModel) : undefined,
        seatModel: config.seatModel ? (await save(config.seatModel)).url : undefined,
        kitModel: kit?.url, kitEdit: kit?.edit, edit: asset.edit,
        model: asset.url, preview: base + preview })
    }
    ensure(variants.length, file, 'No variants')
    ensure(['Custom', 'Purchased', 'Assembly'].includes(data.source || 'Custom'), file, 'Invalid source')
    items.push({ source: 'Custom', standard: '', keywords: [], ...data, id: key, group, image: base + image, variants })
  }

  async function visit(file, parent) {
    const data = await read(file)
    const dir = dirname(file)
    const key = parent === null ? '' : [parent, basename(dir)].filter(Boolean).join('/')
    if (key) {
      ensure(id.test(basename(dir)) && !groups.some(g => g.id === key), file, 'Invalid group folder')
      groups.push({id: key, parent, name: data.name, description: data.description})
    }
    const start = items.length
    for (const sub of data.groups || []) await visit(await inside(dir, sub), key)
    for (const item of data.items || []) await addItem(await inside(dir, item), key)
    ensure(items.length > start, file, 'Empty category')
    return data
  }
  const index = await visit(await realpath(join(root, 'index.yml')), null)
  validateBom(items)
  const rank = new Map((index.order || []).map((key, i) => [key, i]))
  const featured = index.featured || []
  for (const key of [...rank.keys(), ...featured]) ensure(items.some(item => item.id === key), key, 'Missing curated item')
  items.sort((a, b) => (rank.get(a.id) ?? Infinity) - (rank.get(b.id) ?? Infinity))
  addMountJobs(items, output, jobs, root)
  return { catalog: { groups, items, featured }, jobs }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const { catalog, jobs } = await collect()
  // A local preview may include designs that have never been published.
  // Reuse the public HTTPS link only for a matching path and native-file hash.
  try {
    const published = JSON.parse(await readFile('.cache/published-catalog.json','utf8'))
    const byPath = new Map(published.items.flatMap(i=>i.variants.map(v=>[v.model,v])))
    for (const item of catalog.items) for (const v of item.variants) {
      const live = byPath.get(v.model)
      v.published = live?.preview === v.preview && live?.kitModel === v.kitModel
      if (v.shafts) v.mountsPublished = v.published && JSON.stringify(v.shafts) === JSON.stringify(live.shafts)
    }
  } catch (error) { if (error.code !== 'ENOENT') throw error }
  await rm(output, { recursive: true, force: true })
  await inParallel(jobs)
  await writeFile(join(output, 'catalog.json'), JSON.stringify(catalog))
  await pruneGeometry(catalog.items.flatMap(i => i.variants.map(v => v.preview)))
  console.log('Built ' + catalog.items.length + ' parts, ' + catalog.items.reduce((sum, i) => sum + i.variants.length, 0) + ' configurations.')
}
