import assert from 'node:assert/strict'
import { test } from 'node:test'
import { collect } from '../tools/catalog.mjs'
import { driveMotion } from '../src/drive.ts'
import { createIndex, driveSpeed, search } from '../src/model.ts'

const {catalog} = await collect()
const index = createIndex(catalog)
const drives = catalog.items.filter(i => i.group === 'motion/gear-drives')
const near = (a, b) => assert.ok(Math.abs(a-b) < 1e-6, a + ' ≠ ' + b)

test('gear search accepts Ukrainian names, decimal commas, module and tooth count', () => {
  for (const [q, id, size] of [
    ['прямозуба шестерня m1.5 z24', 'spur-gear', 'm1p5-z24-d10-w10'],
    ['косозуба шестерня м2 z28', 'helical-gear', 'm2-z28-right'],
    ['зубчаста рейка М1,5 Z40', 'gear-rack', 'm1p5-z40'],
    ['рейкова передача м2 z24', 'rack-and-pinion', 'm2-z24'],
    ['планетарна передача 3,5:1', 'planetary-gear-set', 'm1-s24-p18-r60']
  ]) {
    const hit = search(index, {q})[0]
    assert.equal(hit?.item.id, id, q)
    assert.equal(hit.variant.id, size, q)
  }
  assert.deepEqual(search(index,{q:'шестерня z2'}), [])
  const hits = search(index,{group:'motion/gear-drives',module:'2 mm',ratio:'2:1'})
  assert.deepEqual(hits.map(hit => hit.item.id).sort(), ['internal-gear-pair','spur-gear-pair'])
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
  assert.equal(drives.length, 6)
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
      } else if (id === 'miter-gear-pair') {
        near(-motion.Driven.spin * rpm, output)
        assert.equal(motion.Driven.axis, 'x')
      } else {
        near(motion['Output wheel'].spin * rpm, id === 'spur-gear-pair' ? -output : output)
      }
    }
  }
})
