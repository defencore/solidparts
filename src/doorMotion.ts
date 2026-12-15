import * as THREE from 'three'
import type { Result, Variant } from './model'

const halfStroke = Math.PI/9

export function initialPedalAngle(variant: Variant) {
  const ratio = parseFloat(variant.specs.Extension) / parseFloat(variant.options.Stroke)
  return halfStroke + Math.atan((2*ratio-1)*Math.tan(halfStroke))
}

// The CAD coil has four turns. Unwrap the centerline angle at each vertex
// using its axial coordinate to select the turn. Moving an entire radial
// section together changes pitch without flattening the round wire.
export function springMotion(mesh: THREE.Mesh, axis: 'x'|'z', center: number, start: number, end: number) {
  const g = mesh.geometry
  const {position, normal} = g.attributes
  const shift = new THREE.BufferAttribute(new Float32Array(position.count*3),3)
  const slopes = new THREE.BufferAttribute(new Float32Array(position.count*3),3)
  for (let i=0; i<position.count; i++) {
    const x = axis === 'x' ? center-position.getZ(i) : position.getX(i)
    const y = position.getY(i)
    const z = axis === 'x' ? position.getX(i) : position.getZ(i)
    const phase = Math.atan2(y,x)/(2*Math.PI)
    const turn = phase + Math.round(4*(z-start)/(end-start)-phase)
    const t = THREE.MathUtils.clamp(turn/4,0,1)
    // Transform normals by the inverse transpose of the pitch change.
    const k = 1/(8*Math.PI*(x*x+y*y))
    if (axis === 'x') {
      shift.setX(i,1-t)
      slopes.setXYZ(i,0,k*x*normal.getX(i),k*y*normal.getX(i))
    } else {
      shift.setZ(i,t)
      slopes.setXYZ(i,k*y*normal.getZ(i),-k*x*normal.getZ(i),0)
    }
  }
  g.morphTargetsRelative = true
  g.morphAttributes.position = [shift]
  g.morphAttributes.normal = [slopes]
  mesh.updateMorphTargets()
  mesh.frustumCulled = false
  return (travel: number) => { mesh.morphTargetInfluences![0] = travel }
}

// A pose is absolute. Transform the pivot on the exported mesh to its
// destination, then rotate the part around that pivot.
function turnZ(mesh: THREE.Object3D, angle: number, x: number, y: number, toX: number, toY: number) {
  mesh.rotation.z = angle
  mesh.position.set(-x,-y,0).applyQuaternion(mesh.quaternion)
  mesh.position.x += toX
  mesh.position.y += toY
}

function closer(model: THREE.Group, variant: Variant, spring: THREE.Mesh) {
  const [housing,piston,arm,link,pin] = ['Case','Piston','Arm','Link','Elbow pin'].map(k=>model.getObjectByName(k))
  if (!(housing && piston && arm && link && pin)) return
  const [length,width,main,rod] = ['Case length','Case width','Main arm','Return arm']
    .map(k=>parseFloat(variant.options[k]))
  const spindle = length*.4, shoe = length*1.32
  const pose = (swing: number) => {
    const x = spindle*Math.cos(swing), y = spindle*Math.sin(swing)
    const span = Math.hypot(shoe-x,y)
    const bearing = Math.atan2(-y,shoe-x)
    const a = bearing+Math.acos((main*main+span*span-rod*rod)/(2*main*span))
    const ex = x+main*Math.cos(a), ey = y+main*Math.sin(a)
    const b = Math.atan2(-ey,shoe-ex)
    return {x,y,a,b,ex,ey,offset:-.22*width*Math.sin(a-swing)}
  }
  const rest = pose(0)
  const compress = springMotion(spring,'x',.475*width,
    spindle+rest.offset+1.318*width+.05, spindle+.54*length-.118*width-.05)
  // Keep the whole door sweep in view, including the far end of the case.
  model.scale.setScalar(1/length)
  model.position.set(-.67,-.49,-.55*width/length)
  return (angle: number) => {
    const swing = THREE.MathUtils.clamp(angle,0,Math.PI/2)
    const p = pose(swing)
    housing.rotation.z = piston.rotation.z = spring.rotation.z = swing
    const travel = p.offset-rest.offset
    piston.position.set(travel,0,0).applyQuaternion(piston.quaternion)
    compress(travel)
    turnZ(arm,p.a-rest.a,spindle,0,p.x,p.y)
    turnZ(link,p.b-rest.b,shoe,0,shoe,0)
    pin.position.set(p.ex-rest.ex,p.ey-rest.ey,0)
  }
}

function floorLock(model: THREE.Group, variant: Variant, spring: THREE.Mesh) {
  const [foot,pad,pedal,pin] = ['Foot','Pad','Pedal','Lock pin'].map(k=>model.getObjectByName(k))
  if (!(foot && pad && pedal && pin)) return
  const [d,h,stroke] = ['Foot diameter','Guide length','Stroke'].map(k=>parseFloat(variant.options[k]))
  const extension = parseFloat(variant.specs.Extension)
  const rest = initialPedalAngle(variant)
  const pivot = stroke/(2*Math.tan(halfStroke)), z = -.405*h-stroke/2
  const compress = springMotion(spring,'z',0,-h+.0915*d+.05,-.405*h-extension-.1165*d-.05)
  return (angle: number) => {
    const press = THREE.MathUtils.clamp(angle,0,2*halfStroke)
    const travel = stroke/2+pivot*Math.tan(press-halfStroke)
    const shift = extension-travel
    pedal.rotation.y = press-rest
    pedal.position.set(pivot,0,-z).applyQuaternion(pedal.quaternion)
    pedal.position.x -= pivot
    pedal.position.z += z
    foot.position.z = pad.position.z = shift
    compress(shift)
    pin.position.y = -.1*d*Math.max(0,1-(2*halfStroke-press)/THREE.MathUtils.degToRad(.05))
  }
}

export function doorMotion(model: THREE.Group, {item, variant}: Result) {
  const spring = model.getObjectByName('Return spring')
  if (!(spring instanceof THREE.Mesh)) return
  if (item.id === 'hydraulic-door-closer') return closer(model, variant, spring)
  if (item.id === 'floor-lock') return floorLock(model, variant, spring)
}
