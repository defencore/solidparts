// Serve the optional SolidCraft web build beside the models on loopback only.
// Only manifest entries are exposed, never the rest of the project cache.
import { createReadStream, existsSync, readFileSync } from 'node:fs'
import { extname, join } from 'node:path'

const root = '.cache/solidcraft-web'
const types = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.wasm':'application/wasm',
  '.webmanifest':'application/manifest+json','.json':'application/json','.svg':'image/svg+xml',
  '.png':'image/png','.txt':'text/plain'}

export function editor(req,res,next) {
  const [path] = (req.url || '').split('?')
  if (!path.startsWith('/solidcraft/')) return next()
  const manifest = join(root,'build.json')
  const local = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(req.headers.host || '')
  if (!local) return res.writeHead(404).end()
  if (!existsSync(manifest)) {
    if (path === '/solidcraft/build.json') return res.writeHead(200,{'Content-Type':'application/json'}).end('{}')
    return res.writeHead(404).end()
  }
  const name = path.slice('/solidcraft/'.length) || 'index.html'
  if (!['build.json','sw.js'].includes(name) &&
    !JSON.parse(readFileSync(manifest,'utf8')).files.some(f => f.file === name)) return res.writeHead(404).end()
  res.setHeader('Content-Type',types[extname(name)] || 'application/octet-stream')
  const stream = createReadStream(join(root,name))
  stream.on('error',()=>res.writeHead(404).end())
  stream.pipe(res)
}
