// The recipe in the URL is the source of truth. The in-memory cache only
// avoids rerunning the CAD kernel when a preview is followed by a download.
import { execFile } from 'node:child_process'
import { mkdtemp, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { promisify } from 'node:util'
import { decodeRecipe } from '../src/recipes.ts'
import { exportMesh } from './meshes.mjs'
import { editing } from './catalog.mjs'
import { catalogOrigin } from './site.mjs'
import { strFromU8, unzipSync } from 'fflate'

const run = promisify(execFile)
const worker = resolve('tools/cad/custom.py')
const recent = new Map()
const pending = new Map()
const origins = ['https://app.solidcraft.io',catalogOrigin]
const route = /^\/api\/designs\/([a-z0-9-]{1,40})\/(v1_[a-z0-9_]{1,61})\/(config\.json|preview\.bin|model\.sc|kit\.sc|seat\.sc)$/
const error = message => Buffer.from(JSON.stringify({error:message}))

async function build(item, values) {
  const dir = await mkdtemp(join(tmpdir(),'solidparts-design-'))
  try {
    const model = join(dir, 'model.sc')
    const {stdout} = await run('python3', [worker,item,JSON.stringify(values),model],
      {timeout:180000, env:{...process.env, SOLIDCRAFT_GPU:'cpu'}})
    const info = JSON.parse(stdout)
    if (info.error) return {error:String(info.error)}
    const mesh = await exportMesh(model, 'preview', dir, item.endsWith('-chain-drive'))
    const files = new Map([['model.sc',await readFile(model)], ['preview.bin',await readFile(mesh)]])
    for (const name of ['kit.sc','seat.sc']) {
      try { files.set(name,await readFile(join(dir,name))) }
      catch (e) { if (e.code !== 'ENOENT') throw e }
    }
    const controls = name => editing(JSON.parse(strFromU8(
      unzipSync(files.get(name), {filter:f => f.name === 'document.json'})['document.json'])))
    info.edit = controls('model.sc')
    if (files.has('kit.sc')) info.kitEdit = controls('kit.sc')
    files.set('config.json',Buffer.from(JSON.stringify({...info, kit:files.has('kit.sc'), seatTool:files.has('seat.sc')})))
    return {files}
  } finally {
    await rm(dir,{recursive:true,force:true})
  }
}

export async function designs(req,res,next) {
  const url = (req.url || '').split('?')[0]
  if (!url.startsWith('/api/designs/')) return next()
  const origin = req.headers.origin
  const send = (status,bytes,type='application/json') => {
    res.writeHead(status, {'Content-Type':type, 'Content-Length':bytes.length,
      'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff'})
    res.end(req.method === 'HEAD' ? undefined : bytes)
  }
  if (origin && origins.includes(origin)) res.setHeader('Access-Control-Allow-Origin',origin)
  else if (origin && origin !== 'http://' + req.headers.host && origin !== 'https://' + req.headers.host)
    return send(403,error('Origin not allowed.'))
  res.setHeader('Vary','Origin')
  if (req.method !== 'GET' && req.method !== 'HEAD') return send(405,error('Use GET or HEAD.'))
  const match = route.exec(url)
  if (!match) return send(404,error('Unknown design.'))
  const [,item,id,name] = match
  const values = decodeRecipe(item,id)
  if (!values) return send(400,error('Invalid dimensions or configuration link.'))
  const key = item+'/'+id
  try {
    if (!recent.has(key) && !pending.has(key)) {
      if (pending.size >= 2) return send(503,error('Two models are being built. Please try again in a moment.'))
      const task = build(item,values).then(result => {
        if (result.files) {
          if (recent.size >= 16) recent.delete(recent.keys().next().value)
          recent.set(key,result)
        }
        return result
      }).finally(() => pending.delete(key))
      pending.set(key,task)
    }
    const result = recent.get(key) || await pending.get(key)
    if (result.error) return send(422,error(result.error))
    const bytes = result.files.get(name)
    if (!bytes) return send(404,error('This model has no seat tool.'))
    if (name.endsWith('.sc')) res.setHeader('Content-Disposition','attachment; filename="'+item+'-'+id+'-'+name+'"')
    return send(200,bytes,name === 'config.json' ? 'application/json' : 'application/octet-stream')
  } catch (e) {
    console.warn('SolidParts generator:',item,id,String(e.stderr || e.message).slice(-800))
    return send(500,error('SolidCraft could not build this model. Check the dimensions and try again.'))
  }
}
