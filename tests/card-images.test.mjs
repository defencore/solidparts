import assert from 'node:assert/strict'
import { mkdir, mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { cardImage } from '../src/cardImage.ts'
import { addCardImages } from '../tools/card-images.mjs'

test('older catalogs and parts without thumbnails keep their original render', () => {
  const part = {id:'washer', image:'data/washer/render.png'}
  assert.equal(cardImage(part),part.image)
  assert.equal(cardImage({...part,cardWidth:720}),'data/washer/card.webp')
})

test('responsive cards preserve source images and omit missing or unhelpful conversions', async t => {
  const root = await mkdtemp(join(tmpdir(),'solidparts-cards-'))
  t.after(() => rm(root,{recursive:true,force:true}))
  const original = await readFile('catalog/fastening/screws/socket-head-cap/render.webp')
  const items = []
  for (const [id,bytes] of [['screw',original],['small',Buffer.alloc(100)],['broken',Buffer.alloc(20000)]]) {
    await mkdir(join(root,id))
    await writeFile(join(root,id,'render.webp'),bytes)
    items.push({id,image:'data/'+id+'/render.webp'})
  }
  const warnings = []
  t.mock.method(console,'warn',(...args) => warnings.push(args.join(' ')))
  const result = await addCardImages(root,items)
  assert.deepEqual(await readFile(join(root,'screw/render.webp')),original)
  assert.equal(cardImage(items[1]),items[1].image)
  assert.equal(cardImage(items[2]),items[2].image)
  if (!result) {
    assert.equal(cardImage(items[0]),items[0].image)
    return
  }
  assert.equal(result.count,1,warnings.join('\n'))
  assert.equal(result.failed,1)
  assert.deepEqual(await readdir(join(root,'broken')),['render.webp'])
  assert.deepEqual((await readdir(join(root,'screw'))).sort(),['card.webp','render.webp'])
  assert.equal(items[0].cardWidth,720)
  const card = await readFile(join(root,'screw/card.webp'))
  assert.ok(card.length < original.length*.75)
  assert.equal(card.toString('ascii',8,12),'WEBP')
  assert.equal(card.toString('ascii',12,16),'VP8X')
  assert.equal(card.readUIntLE(24,3)+1,320)
})
