import {Euler, Group, Mesh, MeshStandardMaterial, Quaternion, Vector3} from 'three'
import {balancerMotion} from './balancer'
import {doorMotion, initialPedalAngle, springMotion} from './doorMotion'
import {kinematicMotion} from './kinematic'
import {cycleMotion} from './robotCycle'
import {robotModuleMotion} from './robotModules'
import type {Result,Variant} from './model'

const rad = Math.PI/180
const cylinder = (id:string) => id === 'mal-air-cylinder' || id === 'sc-air-cylinder'
const mountedBearing = (id:string) => id === 'kp-pillow-block' || id === 'kfl-flange-unit'
const collarHome = 5 // ShaftAngle in the exported bearing models, in degrees
const turningBody: Record<string,string> = {
  'axial-fan':'Impeller', 'radial-blower':'Impeller', 'encoder-disc':'Disk', 'dial-knob':'Dial',
  'spoke-handwheel':'Handwheel', 'dish-handwheel':'Handwheel', 'perforated-handwheel':'Handwheel',
  'single-crank':'Handwheel',
}

// The canvas passes a degree slider through the same radians interface as
// the gear previews. Prismatic controls display millimetres instead.
export function motionRange(id: string, v: Variant) {
  if (v.specs['Cycle steps']) return {min:0,max:100,home:0,
    speed:100/Math.max(6,Number(v.specs['Cycle steps'])*1.7),label:'Operating cycle',unit:'%'}
  if (v.specs['Rotary axes']) return {min:0,max:360,home:0,speed:45,label:'Cycle angle'}
  if (mountedBearing(id) || id.endsWith('-stepper') || turningBody[id])
    return {min:0,max:360,home:mountedBearing(id) ? collarHome : 0,speed:45,label:'Shaft angle'}
  switch(id) {
    case 'panel-push-button': {
      const max = parseFloat(v.specs.Travel)
      return {min:0,max,home:0,speed:max/2,label:'Button travel',unit:'mm'}
    }
    case 'rack-and-pinion': return {min:-60,max:60,home:0,speed:24}
    case 'link-chain': return {min:-60,max:60,home:0,speed:24,label:'Link swing'}
    case 'floor-lock': return {min:0,max:40,home:initialPedalAngle(v)/rad,speed:10,label:'Pedal angle'}
    case 'hydraulic-door-closer': return {min:0,max:90,home:0,speed:18,label:'Door angle'}
    case 'v-slot-carriage': {
      const max = parseFloat(v.specs.Travel)
      return {min:0,max,home:max/2,speed:max/6,label:'Carriage position',unit:'mm'}
    }
  }
  if (cylinder(id)) {
    const max = parseFloat(v.options.Stroke)
    return {min:0,max,home:parseFloat(v.specs.Extension),speed:max/5,label:'Rod extension',unit:'mm'}
  }
  return {min:0,max:360,home:0,speed:45,label:id === 'tool-balancer' ? 'Balancer cycle' : undefined}
}

function cardan(group: Group, v: Variant) {
  const fork = group.getObjectByName('Input hub'), cross = group.getObjectByName('Cross')
  const out = group.getObjectByName('Output hub')
  if (!(fork && cross && out)) return
  const bend = parseFloat(v.seat['Initial joint angle'])*rad
  const home = 5*rad
  // Rotate the exported pose by R(new) · R(saved)^−1. The trunnions
  // remain perpendicular even though output and input speed differ.
  const crossPose = (q:number) => new Quaternion().setFromEuler(
    new Euler(Math.atan(Math.tan(bend)*Math.sin(q)),0,q,'ZYX'))
  const outputPose = (q:number) => new Quaternion().setFromEuler(
    new Euler(0,bend,Math.atan2(Math.sin(q), Math.cos(bend)*Math.cos(q)),'YXZ'))
  const baseCross = crossPose(home).invert(), baseOut = outputPose(home).invert()
  const inputParts = group.children.filter(m => m !== fork && m.name.startsWith('Input '))
  const outputParts = group.children.filter(m => m !== out && m.name.startsWith('Output '))
  return (a:number) => {
    fork.rotation.z = a
    cross.quaternion.copy(crossPose(home+a)).multiply(baseCross)
    out.quaternion.copy(outputPose(home+a)).multiply(baseOut)
    for (const part of inputParts) part.quaternion.copy(fork.quaternion)
    for (const part of outputParts) part.quaternion.copy(out.quaternion)
  }
}

export function machineMotion(model: Group, result: Result) {
  const {item,variant:v} = result
  const id = item.id
  if (item.operation) return cycleMotion(model,item.operation)
  if (item.robotAxes) return robotModuleMotion(model,result)
  if (item.family === 'stepper' || turningBody[id]) {
    const rotor = model.getObjectByName(turningBody[id] || 'Rotor')
    if (!rotor) return
    const grip = id === 'single-crank' && model.getObjectByName('Sleeve')
    const radius = parseFloat(v.options.Radius)
    if (grip) {
      // Frame the entire orbit around the spindle, not only the arm at rest.
      const reach = radius + parseFloat(v.specs['Grip diameter'])/2
      const halfDepth = -model.position.z / model.scale.x
      const scale = 1/Math.hypot(reach,halfDepth)
      model.position.set(0,0,-halfDepth*scale)
      model.scale.setScalar(scale)
    }
    return (angle:number) => {
      rotor.rotation.z = angle
      if (grip) grip.position.set(radius*(Math.cos(angle)-1), radius*Math.sin(angle), 0)
    }
  }
  if (mountedBearing(id)) {
    const inner = model.getObjectByName('Inner ring')
    const locks = model.children.filter(m => m.name.startsWith('Lock screw '))
    const orbit = model.children.filter(m => m.name === 'Cage' || m.name.startsWith('Ball '))
    if (!inner || !orbit.length) return
    const ratio = .5*(1-parseFloat(v.specs['Ball diameter'])/parseFloat(v.specs['Pitch diameter']))
    return (angle:number) => {
      inner.rotation.z = angle - collarHome*rad
      for (const screw of locks) screw.rotation.z = inner.rotation.z
      for (const part of orbit) part.rotation.z = inner.rotation.z * ratio
    }
  }
  if (id === 'panel-push-button') {
    const plunger = model.getObjectByName('Plunger'), bridge = model.getObjectByName('Contact bridge')
    const spring = model.getObjectByName('Return spring')
    if (!plunger || !bridge || !(spring instanceof Mesh)) return
    const depth = parseFloat(v.specs['Barrel depth']), travel = parseFloat(v.specs.Travel)
    const offset = parseFloat(v.specs['Spring wire'])/2 + .02
    const compress = springMotion(spring,'z',0,-depth+travel+2.8+offset,-2-offset)
    return (angle:number) => {
      const dz = -angle/rad
      plunger.position.z = bridge.position.z = dz
      compress(dz)
    }
  }
  if (item.family === 'kinematic') return kinematicMotion(model,result)
  if (id === 'floor-lock' || id === 'hydraulic-door-closer') return doorMotion(model,result)
  if (id === 'tool-balancer') return balancerMotion(model,v)
  if (id === 'universal-joint') return cardan(model,v)
  if (id === 'jaw-coupling' || id === 'disc-clutch') {
    const engaged = id === 'jaw-coupling' || parseFloat(v.seat['Face gap']) === 0
    const rotating = model.children.filter(m => engaged || m.name !== 'Output hub')
    return (angle:number) => { for (const m of rotating) m.rotation.z = angle }
  }
  if (id === 'link-chain') {
    const outer = [model.getObjectByName('First'),model.getObjectByName('Last')]
    const pivot = (parseFloat(v.options.Pitch)+parseFloat(v.options['Wire diameter']))/2
    return (angle:number) => outer.forEach((link,i) => {
      if (!link) return
      const y = i ? pivot : -pivot
      link.rotation.x = angle
      link.position.set(0,y*(1-Math.cos(angle)),-y*Math.sin(angle))
    })
  }
  if (id === 'v-slot-carriage') {
    const center = parseFloat(v.specs.Travel)/2
    const plate = parseFloat(v.options.Length)/2
    const moving = model.children.filter(m=>m.name !== 'Rail')
    const wheels = moving.filter(m=>m.name.startsWith('Wheel ')).map(mesh=>{
      const n = Number(mesh.name.slice(6))
      const x = n%2 ? -19.95 : 19.95
      const origin = new Vector3(x,0,plate+(n>2?1:-1)*(parseFloat(v.options['Plate length'])/2-10))
      return {mesh,origin}
    })
    return (angle:number) => {
      const dz = angle/rad-center
      for (const m of moving) m.position.z = dz
      for (const {mesh,origin} of wheels) {
        mesh.rotation.y = -Math.sign(origin.x)*dz/9.95
        mesh.position.copy(origin).applyQuaternion(mesh.quaternion).negate().add(origin)
        mesh.position.z += dz
      }
    }
  }
  if (cylinder(id)) {
    const sleeve = model.getObjectByName('Barrel')
    if (sleeve instanceof Mesh && sleeve.material instanceof MeshStandardMaterial) {
      Object.assign(sleeve.material,{opacity:.28,transparent:true,depthWrite:false})
    }
    const moving = model.children.filter(m=>['Piston','Rod','Piston seal'].includes(m.name))
    const initial = parseFloat(v.specs.Extension)
    const stroke = parseFloat(v.options.Stroke)
    const box = new Vector3(0,0,(stroke-initial)/2)
    const scale = 1/(1/model.scale.x+box.z)
    model.position.multiplyScalar(scale/model.scale.x).addScaledVector(box,-scale)
    model.scale.setScalar(scale)
    return (angle:number) => {for (const m of moving) m.position.z = angle/rad-initial}
  }
}
