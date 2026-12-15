import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {BufferGeometry, Float32BufferAttribute, Group, Mesh, Vector3} from 'three'
import {parse} from 'yaml'
import {doorMotion, initialPedalAngle} from '../src/doorMotion.ts'

const variants = path => parse(readFileSync('catalog/enclosures/'+path+'/item.yml','utf8')).variants
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-4, a+' vs '+b)

function assembly(names,points) {
  const model = new Group()
  const bodies = {}
  for (const name of names) {
    const body = new Mesh()
    body.name = name
    bodies[name] = body
    model.add(body)
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(points.flat(),3))
  geometry.setAttribute('normal',new Float32BufferAttribute(points.flatMap(()=>[0,1,0]),3))
  const spring = new Mesh(geometry)
  spring.name = 'Return spring'
  model.add(spring)
  return {model,bodies,point:i=>spring.getVertexPosition(i,new Vector3())}
}

test('door moves around its hinge while both links meet at the same pin and the shoe stays fixed', () => {
  for (const variant of variants('hinges/hydraulic-door-closer')) {
    const [w,a,b] = ['Case width','Main arm','Return arm'].map(key=>parseFloat(variant.options[key]))
    const pivot = parseFloat(variant.seat['Hinge to spindle'])
    const shoe = parseFloat(variant.seat['Hinge to shoe'])
    const span = shoe-pivot
    const dx = (span**2+a**2-b**2)/(2*span)
    const origin = new Vector3(pivot,0,0)
    const pin = new Vector3(pivot+dx,Math.sqrt(a*a-dx*dx),0)
    const fixed = new Vector3(shoe,0,0)
    const start = pivot+1.318*w+.05-.22*w*pin.y/a
    const end = pivot+.54*parseFloat(variant.options['Case length'])-.118*w-.05
    const {model,bodies,point} = assembly(['Arm','Link','Case','Piston','Elbow pin','Shoe'],
      [[start,0,.27*w],[end,0,.27*w]])
    const move = doorMotion(model,{item:{id:'hydraulic-door-closer'},variant})
    for (const angle of [0,.8,Math.PI/2,.5,0]) {
      move(angle)
      model.updateMatrixWorld()
      const elbow = pin.clone().applyMatrix4(bodies['Elbow pin'].matrix)
      near(pin.clone().applyMatrix4(bodies.Arm.matrix).distanceTo(elbow),0)
      near(pin.clone().applyMatrix4(bodies.Link.matrix).distanceTo(elbow),0)
      near(fixed.clone().applyMatrix4(bodies.Link.matrix).distanceTo(fixed),0)
      near(origin.clone().applyMatrix4(bodies.Case.matrix).distanceTo(elbow),a)
      near(bodies.Shoe.position.length(),0)
      const displacement = .22*w*(pin.y+elbow.x*Math.sin(angle)-elbow.y*Math.cos(angle))/a
      near(bodies.Piston.position.x,displacement*Math.cos(angle))
      near(bodies.Piston.position.y,displacement*Math.sin(angle))
      near(point(0).x,start+displacement)
      near(point(1).x,end)
    }
  }
})

test('pedal drives a vertical foot and a changing helix pitch with constant wire diameter', () => {
  for (const variant of variants('framing/floor-lock')) {
    const [d,h,s] = ['Foot diameter','Guide length','Stroke'].map(key=>parseFloat(variant.options[key]))
    const e = parseFloat(variant.specs.Extension)
    const wire = d*.023
    const start = -h+.08*d+wire/2+.05
    const end = -.405*h-e-.105*d-wire/2-.05
    const {model,bodies,point} = assembly(['Foot','Pad','Pedal','Lock pin'],
      [start,end-wire/2,end+wire/2].map(z=>[.19*d,0,z]))
    const move = doorMotion(model,{item:{id:'floor-lock'},variant})
    move(initialPedalAngle(variant))
    near(bodies.Foot.position.z,0)
    for (const f of [0,.5,1,0]) {
      move(f*Math.PI*2/9)
      near(bodies.Foot.position.z,e-f*s)
      near(bodies.Pad.position.z,bodies.Foot.position.z)
      near(point(0).z,start)
      near(point(1).distanceTo(point(2)),wire)
      near(point(2).z,end+wire/2+e-f*s)
      near(bodies['Lock pin'].position.y,f===1 ? -.1*d : 0)
    }
  }
})
