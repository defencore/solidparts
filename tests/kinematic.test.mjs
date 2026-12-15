import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {strFromU8,unzipSync} from 'fflate'
import {BufferGeometry,Float32BufferAttribute,Group,Mesh,Vector3} from 'three'
import {kinematicMotion} from '../src/kinematic.ts'
import {collect} from '../tools/catalog.mjs'

const root = 'catalog/mechanisms/kinematic'
const {catalog} = await collect(root)
const rad = Math.PI/180
const close = (a,b) => assert.ok(Math.abs(a-b)<1e-5, a+' ≠ '+b)

// Read names and poses from the actual .sc files. The CI test runs before tessellation.
for (const item of catalog.items) test(item.id+' follows the native input through a cycle', async () => {
  for (const variant of item.variants) {
    const bytes = await readFile(root+'/'+variant.model.slice(5))
    const doc = JSON.parse(strFromU8(unzipSync(bytes)['document.json']))
    const value = name => parseFloat(doc.params.find(p=>p.name===name).expr)
    const start = value('DriveAngle')
    assert.ok(variant.edit.names.includes('DriveAngle'))
    const model = new Group()
    const body = name => model.getObjectByName(name)
    for (const name of doc.features.flatMap(f=>f.body_names || [])) {
      const geometry = new BufferGeometry()
      const points = []
      if (name === 'Return spring') {
        // Two ends of a diameter on the moving turn and the opposite fixed seat.
        const k = value('CamDiameter')/40
        const y = 24.55*k+value('Lift')/2*Math.sin(start*rad)
        points.push(5.05*k,y,6.08*k, 3.95*k,y,6.08*k, 5.05*k,55.45*k,6.08*k)
      }
      geometry.setAttribute('position',new Float32BufferAttribute(points,3))
      const mesh = new Mesh(geometry)
      mesh.name = name
      model.add(mesh)
    }
    assert.equal(model.children.length,doc.components.length)
    const move = kinematicMotion(model,{item,variant})
    const pose = angle => move((angle-start)*rad)
    const point = (name,x,y) => body(name).localToWorld(new Vector3(x,y,0))
    switch (item.id) {
      case 'geneva-drive': {
        const c = value('CenterDistance')
        pose(-45)
        const entry = body('Cross').rotation.z
        for (const angle of [45,90,180,315,405]) {
          pose(angle)
          close(body('Cross').rotation.z-entry,angle===405 ? -Math.PI : -Math.PI/2)
          close(point('Output shaft',c,0).distanceTo(new Vector3(c,0,0)),0)
        }
        break
      }
      case 'ratchet-drive': {
        pose(0)
        const wheel = body('Ratchet wheel').rotation.z
        const arm = body('Lever').rotation.z
        pose(120)
        close(body('Lever').rotation.z-arm,30*rad)
        const raised = body('Hold pawl').position.x
        pose(165)
        close(body('Hold pawl').position.x-raised,.09*value('WheelDiameter'))
        pose(330)
        close(body('Lever').rotation.z,arm)
        close(body('Ratchet wheel').rotation.z-wheel,30*rad)
        close(body('Drive pawl').position.length(),.09*value('WheelDiameter'))
        pose(360)
        close(body('Drive pawl').position.length(),0)
        break
      }
      case 'cam-follower': {
        const k = value('CamDiameter')/40
        const coil = body('Return spring')
        const vertex = i => coil.getVertexPosition(i,new Vector3())
        for (const angle of [90,180,270,360]) {
          pose(angle)
          close(vertex(0).y,24.55*k+value('Lift')/2*Math.sin(angle*rad))
          close(vertex(0).distanceTo(vertex(1)),1.1*k)
          close(vertex(2).y,55.45*k)
        }
        break
      }
      case 'slider-crank': {
        const r = value('Stroke')/2, length = value('RodLength')
        const x = r*Math.cos(start*rad), y = r*Math.sin(start*rad)
        const wrist = x+Math.sqrt(length**2-y**2)
        for (const angle of [0,90,180,270,360]) {
          pose(angle)
          const a = point('Crankpin',x,y), b = point('Wrist pin',wrist,0)
          close(a.distanceTo(point('Connecting rod',x,y)),0)
          close(b.distanceTo(point('Connecting rod',wrist,0)),0)
          close(a.distanceTo(b),length)
          close(b.y,0)
        }
        break
      }
    }
    move(0)
    for (const m of model.children) {
      close(m.position.length(),0)
      close(m.rotation.z,0)
      close(m.morphTargetInfluences?.[0] ?? 0,0)
    }
  }
})
