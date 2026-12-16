import assert from 'node:assert/strict'
import { mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { gzipSync } from 'node:zlib'
import { encodeDeltas, packMesh, predictNormals, splitDeltas } from '../src/mesh-deltas.mjs'
import { readGeometry } from '../src/mesh-geometry.mjs'
import { createPreviewLoader } from '../src/preview-loader.mjs'
import { shareGeometry } from '../tools/shared-geometry.mjs'

// A curved panel with a normal at each grid point. Translations change the
// first coordinate deltas, and OBJ indices continue across body boundaries.
function preview(bodies, side = 56) {
  const lines = ['# SolidCraft OBJ export (mm)', 'mtllib model.mtl']
  const colors = {}
  for (const [i, [name, material, shift]] of bodies.entries()) {
    lines.push('o ' + name, 'usemtl ' + material)
    colors[material] = [0.2, 0.4 + i * 0.2, 0.7]
    const normals = []
    for (let y = 0; y < side; y++) for (let x = 0; x < side; x++) {
      const a = x * 0.31, b = y * 0.27
      const z = Math.sin(a) * Math.cos(b)
      const nx = -0.31 * Math.cos(a) * Math.cos(b), ny = 0.27 * Math.sin(a) * Math.sin(b)
      const length = Math.hypot(nx, ny, 1)
      lines.push('v ' + [x + shift, y, +z.toFixed(3)].join(' '))
      normals.push('vn ' + [nx, ny, 1].map(n => +(n / length).toFixed(5)).join(' '))
    }
    lines.push(...normals)
    const corner = n => n + '//' + n
    for (let y = 0; y < side - 1; y++) for (let x = 0; x < side - 1; x++) {
      const k = i * side * side + y * side + x + 1
      lines.push('f ' + [k, k + 1, k + side].map(corner).join(' '),
        'f ' + [k + 1, k + side + 1, k + side].map(corner).join(' '))
    }
  }
  const columns = predictNormals(splitDeltas(encodeDeltas(packMesh(lines.join('\n') + '\n'))))
  return Buffer.concat([Buffer.from(JSON.stringify(colors) + '\n'), columns])
}

test('translated parts share one pack and restore exact independent meshes in multiple views', async t => {
  const root = await mkdtemp(join(tmpdir(), 'solidparts-geometry-'))
  t.after(() => rm(root, {recursive:true, force:true}))
  const output = join(root, 'data')
  await mkdir(output)
  const variants = ['pair', 'spares', 'small'].map(name => ({preview:'data/' + name + '.bin'}))
  const raw = [
    preview([['Left plate', 'Steel', 0], ['Right plate', 'Bronze', 80]]),
    preview([['Replacement', 'Aluminum', -120], ['Spare', 'Iron', -200]]),
    preview([['Tab', 'Plastic', 5]], 2),
  ]
  const compressed = raw.map(bytes => gzipSync(bytes))
  for (const [i, variant] of variants.entries()) await writeFile(join(root, variant.preview), compressed[i])

  const report = await shareGeometry(output, variants)
  assert.equal(report.count, 2)
  assert.equal(report.packs, 1)
  const [pair, spares, small] = variants
  const pack = pair.geometry[1] + '.bin'
  assert.deepEqual(await readdir(join(output, '_geometry')), [pack])
  assert.deepEqual(pair.geometry.slice(1), spares.geometry.slice(1))
  assert.equal(small.geometry, undefined)
  assert.deepEqual(await readFile(join(root, small.preview)), compressed[2])

  const packURL = 'data/_geometry/' + pack
  const packSize = (await readFile(join(root, packURL))).length
  let saved = -packSize
  for (const [i, variant] of variants.entries()) {
    saved += compressed[i].length - (await readFile(join(root, variant.preview))).length
  }
  assert.ok(saved > 0)
  assert.equal(report.saved, saved)
  t.diagnostic('Saved ' + saved + ' bytes including the ' + packSize + '-byte shared pack')

  const requests = []
  t.mock.method(globalThis, 'fetch', async url => {
    requests.push(url)
    return new Response(await readFile(join(root, url.split('?')[0])))
  })
  const load = createPreviewLoader()
  const view = async i => {
    const bytes = await load(variants[i])
    assert.ok(raw[i].equals(bytes), 'Preview changed for ' + variants[i].preview)
    return readGeometry(bytes.subarray(bytes.indexOf(10) + 1)).children
  }
  const [left, right] = await view(0)
  assert.deepEqual([left.name, right.name], ['Left plate', 'Right plate'])
  assert.deepEqual([left.material.name, right.material.name], ['Steel', 'Bronze'])
  left.geometry.getAttribute('position').setX(0, 999)
  assert.equal(right.geometry.getAttribute('position').getX(0), 80)
  const [replacement, spare] = await view(1)
  assert.equal(replacement.geometry.getAttribute('position').getX(0), -120)
  assert.equal(spare.geometry.getAttribute('position').getX(0), -200)
  assert.equal(replacement.material.name, 'Aluminum')
  assert.equal((await view(2))[0].name, 'Tab')
  assert.deepEqual(requests.filter(url => url.startsWith('data/_geometry/')), [packURL])
})

test('size options pointing to one preview do not count as two downloads', async t => {
  const root = await mkdtemp(join(tmpdir(), 'solidparts-sizes-'))
  t.after(() => rm(root, {recursive:true, force:true}))
  const raw = preview([['Single plate', 'Blue', 0]])
  const file = join(root, 'a.bin')
  const original = gzipSync(raw)
  await writeFile(file, original)
  const variants = [{preview:'data/a.bin'}, {preview:'data/a.bin'}]
  const alone = await shareGeometry(root, variants)
  assert.equal(alone.packs, 0)
  assert.deepEqual(await readdir(root), ['a.bin'])

  // A second physical preview can share sections of a single solid. Both
  // existing aliases must receive its geometry recipe, with no double counting.
  await writeFile(file, original)
  const second = preview([['Translated', 'Red', 300]])
  await writeFile(join(root, 'b.bin'), gzipSync(second))
  variants.push({preview:'data/b.bin'})
  const result = await shareGeometry(root, variants)
  assert.equal(result.count, 2)
  assert.equal(result.packs, 1)
  assert.deepEqual(variants[0].geometry, variants[1].geometry)
  assert.equal(variants[0].geometry[1], variants[2].geometry[1])
  t.mock.method(globalThis, 'fetch', async url =>
    new Response(await readFile(join(root, url.split('?')[0].slice(5)))))
  const load = createPreviewLoader()
  for (const variant of variants.slice(0,2)) assert.ok(raw.equals(await load(variant)))
  assert.ok(second.equals(await load(variants[2])))
})
