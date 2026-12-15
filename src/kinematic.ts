import {BufferAttribute, Mesh, Vector3, type Group} from 'three'
import type {Result} from './model'

// The OBJ vertices are in the assembly's saved pose, in millimetres.
const deg = Math.PI / 180
const turn = 2 * Math.PI
const clamp = (x: number) => Math.min(1, Math.max(0, x))

function indexAngle(theta: number) {
  const turns = Math.floor((theta + Math.PI) / turn)
  const active = Math.max(-Math.PI/4, Math.min(Math.PI/4, theta - turns*turn))
  return -turns * Math.PI/2 - Math.atan2(Math.sin(active), Math.SQRT2 - Math.cos(active))
}

function crank(theta: number, radius: number, length: number) {
  const x = radius * Math.cos(theta)
  const y = radius * Math.sin(theta)
  return {x, y, angle:-Math.asin(y/length), slide:x + Math.sqrt(length**2 - y**2)}
}

function ratchet(theta: number, k: number) {
  const cycles = Math.floor(theta/turn)
  const phase = (theta - cycles*turn) / deg
  const advance = clamp(phase/120)
  const back = clamp((phase-165)/165)
  const step = 30 * deg
  // The pawl rides along a straight ramp between adjacent tooth tips and
  // roots, then drops into the next valley while the lever pauses.
  const slope = (1/.82 - Math.cos(step))/Math.sin(step)
  function radius(progress: number, drop: number) {
    const a = step*(1-progress)
    return k*(20/(Math.cos(a) + slope*Math.sin(a)) + .08 - 3.6*clamp(drop))
  }
  return {
    wheel:step*(cycles+advance), lever:step*(advance-back),
    drive:radius(back,(phase-330)/30), hold:radius(advance,(phase-120)/45),
  }
}

// A SolidCraft coil sweeps circular sections in radial planes. Each section
// moves by the pitch change times the number of turns to the fixed seat.
// Moving all vertices in that section equally keeps the wire diameter intact.
function spring(mesh: Mesh, start: Vector3, axis: Vector3, radial: Vector3, turns: number, span: number) {
  const tangent = new Vector3().crossVectors(axis,radial)
  const position = mesh.geometry.getAttribute('position')
  const delta = new Float32Array(3 * position.count)
  const v = new Vector3()
  for (let i=0; i<position.count; i++) {
    v.fromBufferAttribute(position,i).sub(start)
    const fraction = Math.atan2(v.dot(tangent),v.dot(radial)) / turn
    const whole = Math.round(v.dot(axis)*turns/span - fraction)
    v.copy(axis).multiplyScalar(clamp(1 - (whole+fraction)/turns)).toArray(delta,3*i)
  }
  mesh.geometry.morphTargetsRelative = true
  mesh.geometry.morphAttributes.position = [new BufferAttribute(delta,3)]
  mesh.updateMorphTargets()
  return (travel: number) => { mesh.morphTargetInfluences![0] = travel }
}

export function kinematicMotion(model: Group, {item,variant}: Result): ((angle: number) => void) | undefined {
  const meshes = new Map<string,Mesh>()
  for (const child of model.children) if (child instanceof Mesh) meshes.set(child.name,child)
  const found = (...names: string[]) => names.every(name => meshes.has(name))
  const size = (name: string) => parseFloat(variant.options[name])
  switch (item.id) {
    case 'geneva-drive': {
      if (!found('Driver','Drive pin','Input shaft','Output shaft','Cross')) return
      const start = 25*deg
      const center = size('Center distance')
      const driver = ['Driver','Drive pin','Input shaft'].map(n => meshes.get(n)!)
      const driven = ['Cross','Output shaft'].map(n => meshes.get(n)!)
      return angle => {
        const step = indexAngle(start+angle) - indexAngle(start)
        for (const m of driver) m.rotation.z = angle
        for (const m of driven) {
          m.rotation.z = step
          m.position.set(center*(1-Math.cos(step)), -center*Math.sin(step),0)
        }
      }
    }
    case 'slider-crank': {
      if (!found('Crank axle','Crank','Crankpin','Wrist pin','Slider','Connecting rod')) return
      const radius = size('Stroke')/2, length = size('Rod length')
      const start = 55*deg
      const rest = crank(start,radius,length)
      const wheel = ['Crank axle','Crank','Crankpin'].map(n => meshes.get(n)!)
      const rod = meshes.get('Connecting rod')!
      const ram = meshes.get('Slider')!, pin = meshes.get('Wrist pin')!
      return angle => {
        const pose = crank(start+angle,radius,length)
        const a = pose.angle-rest.angle
        const c = Math.cos(a), s = Math.sin(a)
        for (const m of wheel) m.rotation.z = angle
        rod.rotation.z = a
        rod.position.set(pose.x-rest.x*c+rest.y*s,pose.y-rest.x*s-rest.y*c,0)
        ram.position.x = pin.position.x = pose.slide-rest.slide
      }
    }
    case 'cam-follower': {
      if (!found('Camshaft','Eccentric','Follower','Return spring')) return
      const start = 30*deg
      const k = size('Cam diameter')/40
      const eccentricity = size('Lift')/2
      const lower = 24.55*k + eccentricity*Math.sin(start)
      const shaft = meshes.get('Camshaft')!, disc = meshes.get('Eccentric')!
      const shoe = meshes.get('Follower')!
      const compress = spring(meshes.get('Return spring')!, new Vector3(0,lower,6.08*k),
        new Vector3(0,1,0),new Vector3(1,0,0),7,55.45*k-lower)
      return angle => {
        shaft.rotation.z = disc.rotation.z = angle
        shoe.position.y = eccentricity * (Math.sin(start+angle)-Math.sin(start))
        compress(shoe.position.y)
      }
    }
    case 'ratchet-drive': {
      const parts = ['Ratchet wheel','Ratchet shaft','Ratchet shaft retainer']
      if (!found(...parts,'Lever','Drive pawl','Drive spring','Hold pawl','Hold spring')) return
      const wheel = parts.map(n => meshes.get(n)!)
      const lever = meshes.get('Lever')!
      const start = 75*deg
      const k = size('Wheel diameter')/40
      const rest = ratchet(start,k)
      function pawl(name: string, radius: number, orientation: number) {
        const slide = meshes.get(name+' pawl')!, coil = meshes.get(name+' spring')!
        const axis = new Vector3(Math.cos(orientation),Math.sin(orientation),0)
        const z = new Vector3(0,0,1)
        const seat = new Vector3(radius+3.67*k,-1.48*k,size('Thickness')/2+.08*k).applyAxisAngle(z,orientation)
        const compress = spring(coil,seat,axis,z,5,23.66*k-radius)
        return (distance: number, rotation: number) => {
          slide.rotation.z = coil.rotation.z = rotation
          slide.position.copy(axis).applyAxisAngle(z,rotation).multiplyScalar(distance-radius)
          compress(distance-radius)
        }
      }
      const drive = pawl('Drive',rest.drive,rest.lever)
      const hold = pawl('Hold',rest.hold,Math.PI)
      return angle => {
        const pose = ratchet(start+angle,k)
        for (const m of wheel) m.rotation.z = pose.wheel-rest.wheel
        lever.rotation.z = pose.lever-rest.lever
        drive(pose.drive,lever.rotation.z)
        hold(pose.hold,0)
      }
    }
  }
}
