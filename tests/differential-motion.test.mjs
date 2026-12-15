import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {Euler, MathUtils, Vector3} from 'three'
import {driveMotion, setDriveRotation} from '../src/drive.ts'
import {collect} from '../tools/catalog.mjs'

const root = 'catalog/motion/differentials'
const {catalog} = await collect(root)
const x = new Vector3(1,0,0), z = new Vector3(0,0,1)
const close = (actual, expected) => assert.ok(actual.distanceTo(expected) < 1e-10,
  actual.toArray() + ' ≠ ' + expected.toArray())

test('differential motion follows the native pinion axes and holds the opposite side fixed', async () => {
  assert.equal(catalog.items.length, 2)
  for (const item of catalog.items) for (const variant of item.variants) {
    const data = await readFile(root + '/' + variant.model.slice('data/'.length))
    const doc = JSON.parse(strFromU8(unzipSync(data)['document.json']))
    const moves = doc.features.filter(f => f.type === 'move')
    const carrier = moves.find(f => f.angle === 'CarrierAngle')
    const motions = driveMotion(item.id, variant)
    assert.deepEqual(Object.keys(motions).sort(), carrier.bodies.toSorted())
    assert.ok(Object.values(motions).every(m => m.origin?.every(v => v === 0)))
    const phase = moves.find(f => f.name === 'Mesh phase')
    const [, side, pin] = phase.angle.match(/SplitAngle \* (\d+) \/ (\d+)/)
    const axes = {Pin: new Vector3(...phase.rotate_axis)}
    for (const copy of moves.filter(f => f.copy && f.bodies[0] === 'Pin')) {
      axes[copy.body_names[0]] = axes.Pin.clone().applyAxisAngle(
        new Vector3(...copy.rotate_axis), MathUtils.degToRad(parseFloat(copy.angle)))
    }
    assert.equal(Object.keys(axes).length, Number(variant.specs.Pinions))
    const rotations = Object.fromEntries(carrier.bodies.map(name => [name, new Euler()]))
    for (const angle of [0, Math.PI/6, Math.PI/2, 4.1, Math.PI*2, 0]) {
      for (const name of carrier.bodies) setDriveRotation(rotations[name], motions[name], angle)
      close(x.clone().applyEuler(rotations.Carrier), x.clone().applyAxisAngle(z,angle))
      close(x.clone().applyEuler(rotations.Side), x.clone().applyAxisAngle(z,2*angle))
      close(x.clone().applyEuler(rotations.Opposite), x)
      for (const [name, axis] of Object.entries(axes)) {
        // The shaft follows the flange. A tooth rolls on that shaft before orbiting.
        close(axis.clone().applyEuler(rotations[name]), axis.clone().applyAxisAngle(z,angle))
        close(z.clone().applyEuler(rotations[name]),
          z.clone().applyAxisAngle(axis,-angle*side/pin).applyAxisAngle(z,angle))
      }
    }
  }
})
