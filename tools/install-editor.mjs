// Optional local test dependency. No web-editor binaries go into dist/.
import { createHash } from 'node:crypto'
import { execFile } from 'node:child_process'
import { createReadStream } from 'node:fs'
import { mkdir, readFile, rename } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { promisify } from 'node:util'
const run = promisify(execFile)
const root = '.cache/solidcraft-web'
async function fetchFile(file) {
  if (!/^[a-zA-Z0-9_.\/-]+$/.test(file) || file.includes('..') || file.startsWith('/')) throw Error('Bad editor asset')
  const out = join(root,file)
  await mkdir(dirname(out),{recursive:true})
  await run('curl',['--fail','--silent','--show-error','--compressed','--retry','2','--max-time','2400',
    '--output',out+'.part','https://app.solidcraft.io/'+file])
  return out
}
async function digest(path) {
  const hash = createHash('sha256')
  try {
    for await (const data of createReadStream(path)) hash.update(data)
    return hash.digest('hex')
  } catch (error) {
    if (error.code !== 'ENOENT') throw error
  }
}
const manifest = await fetchFile('build.json')
const {files,version} = JSON.parse(await readFile(manifest+'.part','utf8'))
console.log('Preparing SolidCraft',version)
const queue = files.values()
await Promise.all(Array.from({length:4},async () => {
  for (const {file,sha256} of queue) {
    if (!/^[a-zA-Z0-9_./-]+$/.test(file) || file.includes('..') || file.startsWith('/')) throw Error('Bad editor asset')
    if (await digest(join(root,file)) === sha256) continue
    const out = await fetchFile(file)
    if (await digest(out+'.part') !== sha256) throw Error('Checksum mismatch for '+file)
    await rename(out+'.part',out)
    console.log('Verified',file)
  }
}))
const sw = await fetchFile('sw.js')
if (!(await readFile(sw+'.part','utf8')).includes(JSON.stringify(version))) throw Error('Editor build changed. Retry installation.')
await rename(sw+'.part',sw)
await rename(manifest+'.part',manifest)
