import {Box3, Group, Matrix4, Mesh, Vector3} from 'three'

type Vector = [number,number,number]
type Axis = {
  key:string
  parent:string
  name:string
  axis:Vector
  origin:Vector
  kind:'slider'|'revolute'
  values:number[]
  bodies:string[]
  component:string
  driver?:string
  ratio?:number
}
export interface Operation {
  axes:Axis[]
  phases:string[]
  covers:string[]
  flex?: {
    body:string
    axis:'X'|'Y'
    move:string
    sign:1|-1
    anchor:'min'|'max'
  }[]
}

export function axisPosition({values}:Axis, percent:number) {
  const step = Math.min(1,Math.max(0,percent/100))*(values.length-1)
  const i = Math.min(Math.floor(step),values.length-2)
  return values[i] + (values[i+1]-values[i])*(step-i)
}

// Mesh vertices and joint centers are both in the zero-pose world frame.
// Apply each local displacement before the upstream motion of its parent.
export function frames(op:Operation, percent:number) {
  const transforms = new Map<string,Matrix4>()
  transforms.set('base',new Matrix4())
  for (const j of op.axes) {
    const angle = axisPosition(j,percent)
    const axis = new Vector3(...j.axis)
    const relative = new Matrix4()
    if (j.kind === 'slider') relative.setPosition(axis.multiplyScalar(angle))
    else {
      relative.makeRotationAxis(axis,angle*Math.PI/180)
      const pivot = new Vector3(...j.origin)
      relative.setPosition(pivot.clone().sub(pivot.applyMatrix4(relative)))
    }
    transforms.set(j.key,relative.premultiply(transforms.get(j.parent)!))
  }
  return transforms
}

// Frame the swept volume of the selection without dropping upstream joints.
export function frameCycle(model:Group, op:Operation, selection?:Set<string>) {
  const keys = new Map(op.axes.flatMap(a=>a.bodies.map(name=>[name,a.key] as const)))
  const bounds = new Box3(), corner = new Vector3()
  const poses = Array.from({length:op.phases.length*8+1},(_,i)=>frames(op,i*100/(op.phases.length*8)))
  for (const mesh of model.children) {
    if (!(mesh instanceof Mesh) || selection && !selection.has(mesh.name)) continue
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox()
    const {min,max} = mesh.geometry.boundingBox
    // The free strand spans two carriages. Each end follows its own guide.
    const span = mesh.name==='Cutting strand' && poses[0].has('u')
    const lower = span ? 'x' : keys.get(mesh.name)
    if (!lower) { bounds.union(mesh.geometry.boundingBox); continue }
    for (const pose of poses) {
      const start = pose.get(lower)!
      const end = span ? pose.get('u')! : start
      for (const x of [min.x,max.x]) for (const y of [min.y,max.y]) {
        bounds.expandByPoint(corner.set(x,y,min.z).applyMatrix4(start))
        bounds.expandByPoint(corner.set(x,y,max.z).applyMatrix4(end))
      }
    }
  }
  const diameter = bounds.getSize(corner).length()
  if (!diameter) return
  const scale = 2 / diameter
  model.scale.setScalar(scale)
  model.position.copy(bounds.getCenter(corner)).multiplyScalar(-scale)
}

// A belt run trades free length with the opposite run as the carriage moves.
// Morph only along the tangent, about the fixed end in the carrier's frame.
// The rigid transform remains the same as the corresponding native joint.
function beltRun(mesh:Mesh, span:NonNullable<Operation['flex']>[number], axis:Axis) {
  const geometry = mesh.geometry = mesh.geometry.clone()
  geometry.computeBoundingBox()
  const component = span.axis==='X' ? 0 : 1
  const bounds = geometry.boundingBox!
  const fixed = bounds[span.anchor].getComponent(component)
  const length = bounds.max.getComponent(component)-bounds.min.getComponent(component)
  const travel = Math.max(...axis.values.map(Math.abs))
  const rest = geometry.getAttribute('position')
  geometry.morphAttributes.position = [-travel,travel].map(delta=>{
    const target = rest.clone()
    for (let i=0;i<rest.count;i++) {
      const p = rest.getComponent(i,component)
      target.setComponent(i,component,p + (p-fixed)*span.sign*delta/length)
    }
    return target
  })
  geometry.computeBoundingBox()
  geometry.computeBoundingSphere()
  mesh.updateMorphTargets()
  return (percent:number)=>{
    const t = axisPosition(axis,percent)/travel
    mesh.morphTargetInfluences![0] = Math.max(0,-t)
    mesh.morphTargetInfluences![1] = Math.max(0,t)
  }
}

function cuttingSpan(mesh:Mesh) {
  mesh.geometry.computeBoundingBox()
  const {min,max} = mesh.geometry.boundingBox!
  const z = new Vector3(0,0,1)
  const lower = new Vector3(), direction = new Vector3()
  const gap = max.z-min.z
  return (pose:Map<string,Matrix4>)=>{
    lower.set(0,0,min.z).applyMatrix4(pose.get('x')!)
    direction.set(0,0,max.z).applyMatrix4(pose.get('u')!).sub(lower)
    // Rotate about the lower guide and keep the physical wire diameter.
    mesh.position.copy(lower).addScaledVector(direction,-min.z/gap)
    mesh.scale.z = direction.length()/gap
    mesh.quaternion.setFromUnitVectors(z,direction.normalize())
  }
}

export function cycleMotion(model:Group, op:Operation) {
  const nodes = new Map(model.children.map(mesh=>[mesh.name,mesh]))
  const movers = op.axes.map(({key,bodies})=>({key,parts:bodies.map(name=>nodes.get(name)!)}))
  if (movers.some(m=>m.parts.some(mesh=>!mesh))) return
  const runs = (op.flex ?? []).map(span=>{
    const mesh = nodes.get(span.body)
    const axis = op.axes.find(a=>a.key===span.move)
    if (!(mesh instanceof Mesh) || !axis) throw new Error('Missing belt run or motion for '+span.body)
    return beltRun(mesh,span,axis)
  })
  const wire = nodes.get('Cutting strand')
  const tilt = wire instanceof Mesh && op.axes.some(a=>a.key==='u') ? cuttingSpan(wire) : undefined
  frameCycle(model,op)
  return (input:number) => {
    const percent = input*180/Math.PI
    const pose = frames(op,percent)
    for (const {key,parts} of movers) for (const mesh of parts) {
      const transform = pose.get(key)!
      mesh.position.setFromMatrixPosition(transform)
      mesh.quaternion.setFromRotationMatrix(transform)
    }
    for (const run of runs) run(percent)
    tilt?.(pose)
  }
}
