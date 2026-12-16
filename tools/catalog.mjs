import assert from 'node:assert/strict'
import { constants } from 'node:fs'
import { copyFile, mkdir, readFile, realpath, readdir, writeFile, rm } from 'node:fs/promises'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { parse } from 'yaml'
import { strToU8, unzipSync, zipSync } from 'fflate'
import { meshKeys, inParallel, mesh, pruneGeometry, thumbnail } from './meshes.mjs'
import { shareGeometry } from './shared-geometry.mjs'
import { addCardImages } from './card-images.mjs'
import { cardCatalog } from './cards.mjs'
import { addMountJobs } from './shaft-mounts.mjs'
import { inspectionViews } from './machine-views.mjs'

const id = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
// The dev server and production preview share one generated catalog.
const output = resolve('dist/data')
const ensure = (condition, file, message) => assert(condition, file + ': ' + message)

// A second static entry point for ?open=. Only visibility differs. Keep the
// bodies, drives and original study intact so users can show the covers again.
export function driveView(bytes, covers) {
  const files = unzipSync(bytes)
  const doc = JSON.parse(new TextDecoder().decode(files['document.json']))
  const names = new Set(doc.features.flatMap(feature => feature.body_names || []))
  for (const name of covers) ensure(names.has(name),doc.name,'Missing cover '+name)
  doc.visibility ??= {}
  doc.visibility.hidden_bodies = [...new Set([...(doc.visibility.hidden_bodies || []),...covers])]
  // Preserve signed zero in the exported motion tracks and joint frames.
  files['document.json'] = strToU8(JSON.stringify(doc,(_,v)=>Object.is(v,-0) ? JSON.rawJSON('-0') : v))
  return zipSync(files,{mtime:new Date(1980,0,1),level:9})
}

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
  const params = (doc.params || []).filter(p => !p.model)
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
      if (item.operation || item.group?.startsWith('robotics/') || row.variant != null) {
        const stock = byId.get(row.item)
        const fabrication = stock.source === 'Custom' && stock.family === 'robot-stock'
        const motor = stock.source === 'Assembly' && stock.family === 'stepper'
        const module = item.family === 'machine' && ['Custom','Assembly'].includes(stock.source)
        ensure((stock.source === 'Purchased' || fabrication || motor || module) && stock.variants.some(v => v.id === row.variant),
          item.id, 'Missing component or size ' + row.item + ' / ' + row.variant)
      }
      ensure(Number.isInteger(row.quantity) && row.quantity > 0, item.id, 'Invalid component quantity')
      ensure(/^[A-Z][A-Z0-9]*\.\d{2}\.\d{2}\.\d{3}$/.test(row.code) && !seen.has(row.code), item.id, 'Invalid or repeated designation ' + row.code)
      seen.add(row.code)
      walk(byId.get(row.item), parents.concat(item.id))
    }
    complete.add(item.id)
  }
  items.forEach(item => walk(item))
}

// SolidParts 1.0.5 reads data/catalog.json. Sync can add at most 256 families,
// and the expanded menu exceeds SolidCraft's plugin manifest limit. Keep the
// installed library intact and let the website use the full index.
export function pluginCatalog({ groups, items, featured }) {
  // Version 1.0.5 imports only standalone designs, including every kit and seat.
  const supported = items.filter(item => !item.linkedDesign && !item.hasEmbeddedResources &&
    !/^(robotics|cnc\/(machines|machine-parts))(\/|$)/.test(item.group))
  validateBom(supported)
  const ids = new Set(supported.map(item => item.id))
  const used = new Set(supported.map(item => item.group))
  // collect() visits parents before children. Retain every occupied ancestor.
  for (const group of groups.toReversed()) if (used.has(group.id)) used.add(group.parent)
  return {
    groups: groups.filter(group => used.has(group.id)),
    items: supported,
    featured: featured.filter(id => ids.has(id))
  }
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
    if (names.includes('linked.sc') || names.includes('module.links')) {
      ensure(names.includes('model.sc'), file, 'Run npm run models to assemble the download')
    }
    ensure((await readFile(await inside(dir, 'README.md'), 'utf8')).trim(), file, 'Empty README.md')
    const base = 'data/' + key + '/'
    const out = join(output, key)
    const saved = new Map()
    let hasEmbeddedResources = false
    async function save(model) {
      const path = await inside(dir, model)
      if (saved.has(path)) return saved.get(path)
      ensure(path.endsWith('.sc'), path, 'Expected a .sc file')
      const bytes = await readFile(path)
      const files = unzipSync(bytes, { filter({ name }) {
        if (name === 'document.json' || name === 'container.json') return true
        hasEmbeddedResources = true
        return false
      } })
      const doc = JSON.parse(new TextDecoder().decode(files['document.json']))
      ensure(!doc.linked_bodies_left_out, path, 'The download must include all linked bodies')
      if (data.machine) data.machine.views = inspectionViews(key,group,doc)
      ensure(files['container.json'] && doc.format?.startsWith('solidcraft/') && doc.features?.length, path, 'Invalid SolidCraft model')
      const local = relative(dir, path)
      ensure(/^[\w./ -]+$/.test(local), file, 'Use URL-safe model paths')
      jobs.push(async () => {
        await mkdir(dirname(join(out, local)), { recursive: true })
        await copyFile(path, join(out, local))
      })
      const asset = { path, url: base + local, ...meshKeys(bytes), edit: editing(doc) }
      if (data.operation?.covers?.length) {
        asset.insideModel = base + 'inside.sc'
        jobs.push(async () => {
          await mkdir(out, {recursive:true})
          await writeFile(join(out,'inside.sc'),driveView(await readFile(path),data.operation.covers))
        })
      }
      saved.set(path, asset)
      return asset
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
      for (const field of Object.keys(config)) {
        if (field.endsWith('Model')) ensure(['kitModel', 'seatModel'].includes(field), file, 'Unsupported model field ' + field)
      }
      const options = record(config.options || {}, file)
      const signature = JSON.stringify(Object.entries(options).sort())
      ensure(!choices.has(signature), file, 'Duplicate set of options for ' + config.id)
      choices.add(signature)
      if (variants.length) ensure(Object.keys(options).sort().join() === Object.keys(variants[0].options).sort().join(), file, 'Inconsistent option names')
      const asset = await save(config.model || (variants.length ? 'variants/' + config.id + '.sc' : model))
      const preview = asset.hash + '.bin'
      jobs.push(async () => {
        const source = await mesh(asset.path, asset)
        await mkdir(out, { recursive: true })
        await copyFile(source, join(out, preview), constants.COPYFILE_FICLONE)
      })
      const kit = config.kitModel && await save(config.kitModel)
      variants.push({ id: config.id, options, specs: record(config.specs || {}, file), seat: record(config.seat || {}, file),
        seatModel: config.seatModel ? (await save(config.seatModel)).url : undefined,
        kitModel: kit?.url, kitEdit: kit?.edit, edit: asset.edit,
        model: asset.url, insideModel: asset.insideModel, preview: base + preview })
    }
    ensure(variants.length, file, 'No variants')
    ensure(['Custom', 'Purchased', 'Assembly'].includes(data.source || 'Custom'), file, 'Invalid source')
    items.push({ source: 'Custom', standard: '', keywords: [], ...data, id: key, group, image: base + image,
      ...(names.includes('linked.sc') && { linkedDesign: true }),
      ...(hasEmbeddedResources && { hasEmbeddedResources }), variants })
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
  // The plugin uses the preview name to check the native archive. Only the
  // website needs the extra geometry references used by the 3D viewer.
  const plugin = JSON.stringify(pluginCatalog(catalog))
  await rm(output, { recursive: true, force: true })
  await inParallel(jobs)
  const variants = catalog.items.flatMap(item => item.variants)
  const [reuse] = await Promise.all([shareGeometry(output, variants), addCardImages(output,catalog.items)])
  console.log(`Reused geometry in ${reuse.count} previews with ${reuse.packs} shared files, saving ${reuse.saved} bytes.`)
  await writeFile(join(output, 'cards.json'), JSON.stringify(cardCatalog(catalog)))
  await writeFile(join(output, 'library.json'), JSON.stringify(catalog))
  await writeFile(join(output, 'catalog.json'), plugin)
  await pruneGeometry(variants.map(v => v.preview))
  console.log('Built ' + catalog.items.length + ' parts, ' + catalog.items.reduce((sum, i) => sum + i.variants.length, 0) + ' configurations.')
}
