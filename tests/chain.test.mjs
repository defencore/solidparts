import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { unzipSync, strFromU8 } from 'fflate'
import { Group, InstancedMesh, Matrix4, Mesh, Vector3 } from 'three'
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js'
import { parse } from 'yaml'
import { compactChain } from '../tools/chain-mesh.mjs'
import { chainMotion, instanceChainLinks, restoreChainLinks } from '../src/chain.ts'

// One triangle per occurrence exercises global vertex and normal indices
// without requiring a CAD export in the source-only test job.
function triangle({name}, i) {
  const label = name.endsWith(':1') ? name.slice(0,-2) : name.split(':')[0] + ' (' + name + ')'
  const face = [1,2,3].map(n => (3*i+n) + '//' + (i+1)).join(' ')
  return 'o ' + label + '\nv 0 0 0\nv 1 0 0\nv 0 1 0\nvn 0 0 1\nf ' + face + '\n'
}

function checkInstances(group, variant) {
  const sprockets = group.children.slice(0,2)
  const links = group.children.slice(2)
  const moves = links.map(link => chainMotion(link, variant))
  for (const link of links) link.geometry.setIndex([0,1,2])
  const update = instanceChainLinks(group)
  assert.equal(group.children.length, 4)
  assert.equal(group.children[0], sprockets[0])
  assert.equal(group.children[1], sprockets[1])
  assert.equal(group.children[2].count + group.children[3].count, links.length)
  const matrix = new Matrix4()
  for (const angle of [null, .37, -1.5, 2*Math.PI, 0]) {
    if (angle !== null) {
      for (const move of moves) move(angle)
      update()
    }
    for (const batch of group.children.slice(2)) {
      assert.ok(batch instanceof InstancedMesh)
      const members = links.filter(m => m.geometry === batch.geometry)
      assert.equal(batch.count, members.length)
      members.forEach((link,i) => {
        assert.equal(batch.material, link.material)
        batch.getMatrixAt(i,matrix)
        link.updateMatrix()
        assert.deepEqual(matrix.elements, link.matrix.elements.map(Math.fround))
        const sphere = link.geometry.boundingSphere.clone().applyMatrix4(matrix)
        assert.ok(batch.boundingSphere.containsPoint(sphere.center))
      })
    }
  }
}

test('independent, hidden or differently finished links retain their individual meshes', () => {
  const group = new Group()
  const link = new Mesh()
  link.name = 'Inner link'
  const copy = link.clone()
  copy.name = 'Inner link (Inner link:2)'
  group.add(link,copy)
  copy.visible = false
  assert.equal(instanceChainLinks(group), undefined)
  copy.visible = true
  copy.material = link.material.clone()
  assert.equal(instanceChainLinks(group), undefined)
  copy.material = link.material
  copy.geometry = link.geometry.clone()
  assert.equal(instanceChainLinks(group), undefined)
  assert.deepEqual(group.children,[link,copy])
})

test('chain mesh copies follow the native pin locations on both rows', async () => {
  for (const id of ['roller-chain-drive', 'duplex-chain-drive']) {
    const dir = 'catalog/motion/chain-drives/' + id
    const {variants} = parse(await readFile(dir + '/item.yml', 'utf8'))
    for (const [i, variant] of variants.entries()) {
      const file = dir + (i ? '/variants/' + variant.id + '.sc' : '/model.sc')
      const bytes = await readFile(file)
      const {occurrences} = JSON.parse(strFromU8(unzipSync(bytes)['document.json']))
      const obj = occurrences.map(triangle).join('')
      const metadata = {}
      assert.equal(compactChain(obj + 'o other\n', bytes, {}), obj + 'o other\n')
      const template = new OBJLoader().parse(compactChain(obj, bytes, metadata))
      assert.equal(template.children.length, 4)
      const outer = template.getObjectByName('Outer link')
      assert.deepEqual([...outer.geometry.attributes.position.array], [0,0,0,1,0,0,0,1,0])
      restoreChainLinks(template, metadata.chainLinks)
      assert.equal(template.children.length, occurrences.length)
      checkInstances(template.clone(), variant)
      const count = Number(variant.options.Links)
      const point = name => new Vector3(...occurrences.find(o => o.name === name).transform[3])
      for (const {name} of occurrences.slice(2)) {
        const [label, index] = name.split(':')
        const mesh = template.getObjectByName(index === '1' ? label : label + ' (' + name + ')')
        const move = chainMotion(mesh, variant)
        const pin = point(label + ':1')
        for (const step of [0,1,2]) {
          move(step * 4 * Math.PI / variant.specs['Input teeth'])
          const offset = Number(index) - 1
          const next = offset - offset % (count/2) + (offset + step) % (count/2) + 1
          const actual = pin.clone().applyQuaternion(mesh.quaternion).add(mesh.position)
          assert.ok(actual.distanceTo(point(label + ':' + next)) < .001, file + ' ' + name)
        }
      }
    }
  }
})
