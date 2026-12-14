import assert from 'node:assert/strict'
import { test } from 'node:test'
import { collect } from '../tools/catalog.mjs'
import { driveMotion } from '../src/drive.ts'
import { createIndex, driveSpeed, lineSpeed, search, matchingVariant, driveChoices, driveSizes, isDrive } from '../src/model.ts'
import { beltPath, timingMotion } from '../src/beltPath.ts'
import { chainMotion } from '../src/chain.ts'
import { Mesh } from 'three'

const {catalog} = await collect()
const index = createIndex(catalog)
const drives = catalog.items.filter(isDrive)
const near = (a, b) => assert.ok(Math.abs(a-b) < 1e-6, a + ' ≠ ' + b)

test('gear search accepts Ukrainian names, decimal commas, module and tooth count', () => {
  for (const [q, id, size] of [
    ['прямозуба шестерня m1.5 z24', 'spur-gear', 'm1p5-z24-d10-w10'],
    ['косозуба шестерня м2 z28', 'helical-gear', 'm2-z28-right'],
    ['зубчаста рейка М1,5 Z40', 'gear-rack', 'm1p5-z40'],
    ['рейкова передача м2 z24', 'rack-and-pinion', 'm2-z24'],
    ['планетарна передача 3,5:1', 'planetary-gear-set', 'm1-s24-p18-r60'],
    ['черв’ячна передача м2 20:1', 'worm-gear-drive', 'm2-z20-s1-d10'],
    ['double helical (herringbore)', 'herringbone-gear-pair', 'm2-z20-z30-w16'],
    ['V-belt drive', 'v-belt-drive', 'd50-r1p5-w10-c125'],
    ['зубчастий пас p5 1,5:1', 'timing-belt-drive', 'p5-r1p5-w12']
  ]) {
    const hit = search(index, {q})[0]
    assert.equal(hit?.item.id, id, q)
    assert.equal(hit.variant.id, size, q)
  }
  assert.deepEqual(search(index,{q:'шестерня z2'}), [])
  const chains = search(index,{q:'ланцюгова передача 12,7 2:1',pitch:'12.7 mm'})
  assert.equal(chains.length, 2)
  for (const {variant} of chains) {
    assert.equal(variant.options.Pitch, '12.7 mm')
    assert.equal(variant.options.Ratio, '2:1')
  }
  assert.deepEqual(search(index,{q:'ланцюгова передача 12,7 2:1',pitch:'9.525 mm'}), [])
  const hits = search(index,{group:'motion/gear-drives',module:'2 mm',ratio:'2:1'})
  for (const id of ['internal-gear-pair','spur-gear-pair','bevel-gear-pair']) {
    assert.ok(hits.some(hit => hit.item.id === id), id)
  }
  for (const {variant} of hits) {
    assert.equal(variant.options.Module, '2 mm')
    assert.equal(variant.options.Ratio || variant.specs.Ratio, '2:1')
  }
})

test('belt and chain speeds use metres per second and the correct input travel', () => {
  const first = id => drives.find(d => d.id === id).variants[0]
  near(lineSpeed(first('timing-belt-drive'),60), .08)
  near(lineSpeed(first('roller-chain-drive'),60), .1524)
  near(lineSpeed(first('flat-belt-drive'),60), Math.PI*.05)
  near(lineSpeed(first('v-belt-drive'),120), Math.PI*.1)
  assert.equal(lineSpeed(first('timing-belt-drive'),-1),null)
  assert.equal(lineSpeed(first('spur-gear-pair'),60),null)
})

test('spur gear configurations cover every dimension combination and keep old links', () => {
  const spur = catalog.items.find(i => i.id === 'spur-gear')
  assert.equal(spur.variants.length, 32)
  for (const {options, specs, seat, id} of spur.variants) {
    const m = parseFloat(options.Module), z = Number(options.Teeth)
    near(parseFloat(specs['Pitch diameter']), m * z)
    near(parseFloat(specs['Tip diameter']), m * (z+2))
    near(parseFloat(specs['Overall height']), parseFloat(options['Face width']) + 4)
    assert.equal(seat['Shaft diameter'], options.Bore)
    if (m === 2 && options.Bore === '10 mm' && options['Face width'] === '10 mm') {
      assert.equal(id, 'z' + z)
    }
  }
})

test('all drive previews and speed calculations agree with the selected gearing', () => {
  for (const id of ['spur-gear-pair','compound-gear-train','rack-and-pinion','internal-gear-pair',
    'planetary-gear-set','miter-gear-pair','helical-gear-pair','herringbone-gear-pair',
    'bevel-gear-pair','spiral-bevel-gear-pair','hypoid-gear-pair','worm-gear-drive',
    'flat-belt-drive','v-belt-drive','timing-belt-drive','roller-chain-drive','duplex-chain-drive']) {
    assert.ok(drives.some(d => d.id === id), id)
  }
  for (const {id, variants} of drives) {
    for (const v of variants) {
      const motion = driveMotion(id, v)
      const {specs, options} = v
      const m = parseFloat(options.Module)
      const rpm = 120
      assert.ok(Object.keys(motion).length >= 2, id)
      assert.equal(driveSpeed(v,-1), null)
      assert.equal(driveSpeed(v,0), 0)
      if (id === 'rack-and-pinion') {
        near(motion.Rack.slide, m * Number(options['Pinion teeth']) / 2)
        near(driveSpeed(v,rpm), 4 * Math.PI * motion.Rack.slide)
        assert.ok(Math.abs(2 * Math.PI * motion.Rack.slide - parseFloat(specs['Travel per turn'])) < .001)
        continue
      }
      const output = driveSpeed(v,rpm)
      if (id === 'planetary-gear-set') {
        const planet = motion['Planet gear']
        const planets = Number(specs['Planet teeth'])
        const ring = Number(specs['Ring teeth'])
        assert.equal(ring, Number(options['Sun teeth']) + 2 * planets)
        near(planet.orbit * rpm, output)
        near(planet.spin * planets, planet.orbit * (planets - ring))
      } else if (id === 'internal-gear-pair') {
        near(motion.Ring.spin * rpm, output)
        near(parseFloat(specs['Center distance']), m * (Number(options['Ring teeth']) - Number(specs['Pinion teeth']))/2)
      } else if (id === 'worm-gear-drive') {
        near(-motion.Wheel.spin * rpm, output)
        assert.equal(motion.Worm.axis, 'x')
        near(-motion.Worm.origin[1], parseFloat(specs['Center distance']))
      } else if (id.endsWith('-chain-drive')) {
        near(motion['Output sprocket'].spin * rpm, output)
      } else if (id.endsWith('-belt-drive')) {
        near(motion.Driven.spin * rpm, output)
        const r = parseFloat(options['Input diameter'] || specs['Input diameter'])/2
        const R = parseFloat(specs['Output diameter'])/2
        const c = parseFloat(options['Center distance'] || specs['Center distance'])
        assert.ok(Math.abs(beltPath(r,R,c).length - parseFloat(specs['Belt pitch length'])) < .005)
      } else if (motion.Driven) {
        near(-motion.Driven.spin * rpm, output)
        assert.equal(motion.Driven.axis, 'x')
      } else {
        near(motion['Output wheel'].spin * rpm, id === 'compound-gear-train' ? output : -output)
      }
    }
  }
})

test('changing any drive parameter selects a complete matching native assembly', () => {
  for (const part of drives) {
    for (const v of part.variants) {
      const settings = driveChoices(part, v)
      assert.equal(matchingVariant(part, settings).id, v.id)
      for (const {spin, origin} of Object.values(driveMotion(part.id, v))) {
        assert.ok([spin,...(origin || [])].every(Number.isFinite), v.model)
      }
      for (const key of Object.keys(settings)) {
        const choices = driveSizes(part, v, key)
        assert.ok(choices.includes(settings[key]))
        for (const next of choices) {
          const result = matchingVariant(part, {...settings, [key]: next}, key)
          assert.equal(driveChoices(part, result)[key], next, part.id + ' ' + key)
          if (key !== 'Module') assert.equal(result.options.Module, settings.Module)
          if (key !== 'Pitch') assert.equal(result.options.Pitch, settings.Pitch)
        }
      }
    }
  }
})

test('timing teeth follow the pitch line and return after a complete circuit', () => {
  for (const v of drives.find(p => p.id === 'timing-belt-drive').variants) {
    const {specs,options} = v
    const pitch = parseFloat(options.Pitch)
    const r = pitch * Number(specs['Input teeth']) / (2*Math.PI)
    const R = pitch * Number(specs['Output teeth']) / (2*Math.PI)
    const path = beltPath(r,R,parseFloat(specs['Center distance']))
    const count = Number(specs['Belt teeth'])
    assert.ok(Math.abs(path.length - pitch*count) < .001)
    for(let t=1;t<=count;t++) {
      const pose = timingMotion(v, t)
      const end = pose(path.length/r)
      near(end.x,0)
      near(end.y,0)
      near(Math.cos(end.a),1)
      const from = path.point((t-1)*pitch), to = path.point(t*pitch)
      const {x,y,a} = pose(pitch/r)
      near(from.x*Math.cos(a)-from.y*Math.sin(a)+x,to.x)
      near(from.y*Math.cos(a)+from.x*Math.sin(a)+y,to.y)
    }
  }
})

test('roller links return to the original pose after one full chain circuit', () => {
  const mesh = new Mesh()
  for (const part of drives.filter(p => p.group === 'motion/chain-drives')) {
    for (const v of part.variants) {
      const count = Number(v.options.Links)
      const pitch = parseFloat(v.options.Pitch)
      near(pitch * count,parseFloat(v.specs['Chain length']))
      for (const name of ['Inner link','Outer link']) {
        for (let i=1;i<=count/2;i++) {
          mesh.name = i === 1 ? name : name + ' (' + name + ':' + i + ')'
          const move = chainMotion(mesh, v)
          assert.ok(move,mesh.name)
          move(2*Math.PI*count/Number(v.specs['Input teeth']))
          near(mesh.position.length(),0)
          near(Math.cos(mesh.rotation.z),1)
        }
      }
    }
  }
})
