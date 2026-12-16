// Optional read-only snapshot for local previews. Never uploads a design.
import { execFile } from 'node:child_process'
import { mkdir, readFile, rename, rm } from 'node:fs/promises'
import { promisify } from 'node:util'
import { catalogOrigin } from './site.mjs'

const file = '.cache/published-catalog.json'
await mkdir('.cache',{recursive:true})
const temp = file + '.' + process.pid + '.tmp'
const download = name => promisify(execFile)('curl', ['--fail','--silent','--show-error','--max-time','60',
  '--write-out','%{http_code}','-o',temp,catalogOrigin+'/data/'+name])
try {
  try {
    await download('library.json')
  } catch (error) {
    // Deployments before the separate plugin index only have catalog.json.
    if (error.stdout !== '404') throw error
    await download('catalog.json')
  }
  const catalog = JSON.parse(await readFile(temp,'utf8'))
  if (!Array.isArray(catalog.items) || !catalog.items.length || !catalog.items.every(i => Array.isArray(i.variants))) {
    throw new Error('Invalid published catalog')
  }
  await rename(temp,file)
  console.log('Checked',catalog.items.length,'public families at',catalogOrigin)
} finally {
  await rm(temp,{force:true})
}
