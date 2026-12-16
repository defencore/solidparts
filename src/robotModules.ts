import {Box3, Matrix4, Mesh, Vector3, type Group} from 'three'
import type {Result} from './model'

type Triple = [number,number,number]
export interface RobotAxis {
  name?:string
  component?:string
  drives?:string
  origin: Triple // Joint datum in the preceding stage, mm
  twist: number // Clocking about local X, degrees
  law: Triple   // Center, signed amplitude and phase, degrees
}
const degree = Math.PI / 180

// All the hub, bracket, tube and downstream case meshes of a stage follow
// the same rigid occurrence. Each local transform is T * Rx * Rz.
export function stageFrames(axes:RobotAxis[], cycle:number) {
  const pose = new Matrix4()
  return axes.map(({origin, twist, law:[home, sweep, delay]}) => {
    const angle = home + sweep * Math.sin(cycle + delay*degree)
    pose.multiply(new Matrix4().makeRotationX(twist*degree).setPosition(...origin))
    return pose.multiply(new Matrix4().makeRotationZ(angle*degree)).clone()
  })
}

export function robotModuleMotion(model:Group,{item}:Result) {
  const axes = item.robotAxes
  if (!axes?.length) return
  const inverse = stageFrames(axes,0).map(m => m.invert())
  const meshes = model.children.filter((node):node is Mesh => node instanceof Mesh).map(mesh => {
    const i = Number(/^S(\d+) /.exec(mesh.name)?.[1] || 0)-1
    return {mesh,i}
  })
  if (!axes.every((_,i)=>meshes.some(b=>b.i===i)) || meshes.some(b=>b.i>=axes.length)) return

  // Frame the entire path. Compute each local box from its vertices once,
  // avoiding a second, inflated axis-aligned box around an oblique tube.
  const point = new Vector3()
  const bounds = meshes.map(({mesh,i}) => {
    const vertices = mesh.geometry.getAttribute('position')
    const box = new Box3()
    for (let k=0;k<vertices.count;k++) {
      point.fromBufferAttribute(vertices,k)
      if (i>=0) point.applyMatrix4(inverse[i])
      box.expandByPoint(point)
    }
    return box
  })
  const corners:Vector3[] = []
  const extent = new Box3()
  for (let k=0;k<32;k++) {
    const frames = stageFrames(axes,2*Math.PI*k/32)
    meshes.forEach(({i},n) => {
      if (i<0 && k) return
      const {min,max} = bounds[n]
      for (const x of [min.x,max.x]) for (const y of [min.y,max.y]) for (const z of [min.z,max.z]) {
        const corner = new Vector3(x,y,z)
        if (i>=0) corner.applyMatrix4(frames[i])
        corners.push(corner)
        extent.expandByPoint(corner)
      }
    })
  }
  const center = extent.getCenter(point)
  const scale = 1 / Math.sqrt(corners.reduce((r,c) => Math.max(r,c.distanceToSquared(center)),1))
  model.scale.setScalar(scale)
  model.position.copy(center).multiplyScalar(-scale)
  return (angle:number) => {
    const delta = stageFrames(axes,angle).map((m,i)=>m.multiply(inverse[i]))
    for (const {mesh,i} of meshes) if (i>=0) {
      mesh.position.setFromMatrixPosition(delta[i])
      mesh.quaternion.setFromRotationMatrix(delta[i])
    }
  }
}
