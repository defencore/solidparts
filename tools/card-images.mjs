import { execFile } from 'node:child_process'
import { stat, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { inParallel } from './meshes.mjs'

const run = promisify(execFile)

// The render pipeline uses ImageMagick 7. Linux distributions may ship
// version 6 instead. A checkout with neither can serve the original images.
async function imageMagick() {
  for (const name of ['magick','convert']) {
    try {
      const {stdout} = await run(name,['-version'])
      if (stdout.includes('ImageMagick') && /\bwebp\b/i.test(stdout)) return name
    } catch { /* Optional image converter. */ }
  }
}

export async function addCardImages(output, items) {
  const converter = await imageMagick()
  if (!converter) {
    console.warn('ImageMagick with WebP support unavailable. Using full catalog renders.')
    return
  }
  let count = 0, size = 0, failed = 0
  await inParallel(items.map(item => async () => {
    const path = join(output, item.image.slice('data/'.length))
    const original = await stat(path)
    if (original.size < 12*1024) return
    // Read the original width and the encoded card in one process. Only
    // advertise a card after a successful conversion and a useful saving.
    try {
      const {stdout} = await run(converter, ['-limit','thread','1',path,'-print','%w\n',
        '-resize','320x>','-strip','-quality','86','webp:-'], {encoding:'buffer',timeout:15000})
      const split = stdout.indexOf(10)
      const width = Number(stdout.toString('ascii',0,split))
      const bytes = stdout.subarray(split+1)
      if (!Number.isInteger(width) || split <= 0 || bytes.toString('ascii',8,12) !== 'WEBP' ||
          bytes.readUInt32LE(4)+8 !== bytes.length) throw new Error('Invalid card image')
      if (width <= 320 || bytes.length > original.size*.75) return
      await writeFile(join(output,item.id,'card.webp'),bytes)
      item.cardWidth = width
      count++
      size += bytes.length
    } catch {
      failed++
    }
  }))
  if (failed) console.warn('Using original renders for',failed,'failed card conversions.')
  console.log('Built',count,'card images using',size,'bytes.')
  return {count,size,failed}
}
