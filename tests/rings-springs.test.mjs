import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8,unzipSync} from 'fflate'
import {collect} from '../tools/catalog.mjs'
import {createIndex,matchingVariant,search,typeChoices} from '../src/model.ts'

const {catalog} = await collect()
const index = createIndex(catalog)
const families = name => catalog.items.filter(p => p.family === name)
const lookup = q => search(index,{q}).map(({item,variant}) => item.id + '/' + variant.id)

test('retaining rings match standards, E sizes, Ukrainian queries and groove filters', () => {
  const rings = families('retaining-ring')
  assert.equal(rings.length,6)
  for (const query of ['Е-типу','стопорні кільця Е-типу','E-clip','E-rings']) {
    assert.deepEqual(lookup(query).sort(),['e-clip/e8','jis-e-clip/e8'],query)
  }
  assert.equal(lookup('DIN 471 20')[0],'external-circlip/d20')
  assert.equal(lookup('DIN 472 20')[0],'internal-circlip/d20')
  assert.equal(lookup('DIN 7993 A 20')[0],'shaft-wire-ring/d20')
  assert.equal(lookup('DIN7993B 20')[0],'bore-wire-ring/d20')
  assert.equal(lookup('JIS B 2804 E8')[0],'jis-e-clip/e8')
  assert.equal(lookup('DIN 6799 E8')[0],'e-clip/e8')
  const seat = standard => search(index,{standard,groove:standard === 'JIS B 2804'?'8.1 mm':'8 mm'})[0].variant
  assert.equal(seat('JIS B 2804').seat['Groove width'],'0.9 mm')
  assert.equal(seat('DIN 6799').seat['Groove width'],'1.05 mm')
  for (const item of rings) for (const {options,specs,seat,edit} of item.variants) {
    assert.ok(parseFloat(specs.Thickness) > 0)
    assert.ok(parseFloat(seat['Groove width']) >= parseFloat(specs.Thickness),item.id)
    const groove = parseFloat(seat['Groove diameter'])
    if (options['Shaft diameter']) assert.ok(groove < parseFloat(options['Shaft diameter']))
    if (options['Bore diameter']) assert.ok(groove > parseFloat(options['Bore diameter']))
    if (item.id.endsWith('wire-ring')) assert.ok(edit.names.includes('Installed'))
    if (item.id.endsWith('e-clip')) assert.ok(edit.names.includes('RingSize') && seat['Shaft range'])
  }
})

test('all spring and ring choices have matching native presets and named controls', async () => {
  const springs = families('spring')
  assert.equal(springs.length,13)
  for (const item of [...springs,...families('retaining-ring')]) {
    assert.deepEqual(typeChoices(catalog.items,item),families(item.family))
    for (const v of item.variants) {
      const path = 'catalog/' + item.group + '/' + v.model.slice(5)
      const doc = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      const params = Object.fromEntries(doc.params.map(p => [p.name,p.expr]))
      assert.ok(v.edit.names.length >= 4,item.id)
      assert.equal(v.edit.rows,item.variants.length,item.id)
      const row = doc.configs.rows.find(r => r.name === doc.configs.active)
      for (const [i,c] of doc.configs.columns.entries()) {
        if (c.param) assert.equal(parseFloat(params[c.param]),parseFloat(row.cells[i]),path+' '+c.param)
      }
      for (const [key,value] of Object.entries(v.options)) {
        const chosen = matchingVariant(item,{...item.variants[0].options,[key]:value},key)
        assert.equal(chosen.options[key],value)
      }
      if (params.WireDiameter && item.family === 'spring') {
        assert.equal(v.options['Wire diameter'],params.WireDiameter)
        assert.equal(Number(v.options.Turns),Number(params.Turns))
      }
    }
  }
})

test('spring types are searchable by operation and standard', () => {
  for (const [query,part] of [
    ['пружина стиску','compression-spring'], ['пружина розтягу','extension-spring'],
    ['пружина кручення','torsion-spring'], ['спіральна пружина','spiral-spring'],
    ['листова пружина','leaf-spring'], ['DIN 2093 B','disc-spring'], ['DIN 137 A','curved-spring-washer'],
    ['conical compression','conical-spring'], ['double torsion spring','double-torsion-spring'],
    ['пружина з вушками','hooked-double-torsion-spring'], ['hooked spiral','hooked-spiral-spring'],
    ['bent leg torsion','bent-leg-torsion-spring'], ['hook end torsion','hook-end-torsion-spring']
  ]) assert.ok(lookup(query).some(hit => hit.startsWith(part+'/')),query)
})
