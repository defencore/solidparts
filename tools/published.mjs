// Optional read-only snapshot for local previews. Never uploads a design.
import { execFile } from 'node:child_process'
import { mkdir, readFile, rename } from 'node:fs/promises'
import { promisify } from 'node:util'

const file = '.cache/published-catalog.json'
await mkdir('.cache',{recursive:true})
await promisify(execFile)('curl',['--fail','--silent','--show-error','--max-time','60',
  '-o',file+'.tmp','https://solidparts.defencore.com/data/catalog.json'])
const catalog = JSON.parse(await readFile(file+'.tmp','utf8'))
if (!Array.isArray(catalog.items) || !catalog.items.every(i => Array.isArray(i.variants))) {
  throw new Error('Invalid published catalog')
}
await rename(file+'.tmp',file)
console.log('Checked',catalog.items.length,'public families. Run npm run build to refresh preview links.')
