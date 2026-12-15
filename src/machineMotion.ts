import {Euler, Group, Mesh, MeshStandardMaterial, Quaternion, Vector3} from 'three'
import {balancerMotion} from './balancer'
import {doorMotion, initialPedalAngle} from './doorMotion'
import {kinematicMotion} from './kinematic'
import type {Result,Variant} from './model'

const rad = Math.PI/180
const cylinder = (id:string) => id === 'mal-air-cylinder' || id === 'sc-air-cylinder'

// The canvas passes a degree slider through the same radians interface as
// the gear previews. Prismatic controls display millimetres instead.
export function motionRange(id: string, v: Variant) {
  switch(id) {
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
  return (a:number) => {
    fork.rotation.z = a
    cross.quaternion.copy(crossPose(home+a)).multiply(baseCross)
    out.quaternion.copy(outputPose(home+a)).multiply(baseOut)
  }
}

export function machineMotion(model: Group, result: Result) {
  const {item,variant:v} = result
  const id = item.id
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
