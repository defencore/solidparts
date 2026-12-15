import { BufferGeometry, Float32BufferAttribute, Mesh, type Group } from 'three'
import type { Variant } from './model'

// The two flexible parts follow the same sections and paths as handling.py.
// A fixed grid lets the sweep change its length and curvature without allocating
// new WebGL buffers each frame. Duplicate strip corners preserve sharp edges.
function sweep(mesh: Mesh, steps: number, sides: number, strip = false) {
  const stride = strip ? 2*sides : sides
  const end = (steps+1)*stride
  const count = end+2*sides
  const position = new Float32BufferAttribute(new Float32Array(count*3), 3)
  const normal = new Float32BufferAttribute(new Float32Array(count*3), 3)
  const faces = []
  for (let i=0; i<steps; i++) for (let j=0; j<sides; j++) {
    const a = i*stride+(strip ? 2*j : j)
    const b = strip ? a+1 : i*stride+(j+1)%sides
    faces.push(a,a+stride,b, b,a+stride,b+stride)
  }
  for (let j=1; j<sides-1; j++) {
    faces.push(end,end+j,end+j+1, end+sides,end+sides+j+1,end+sides+j)
  }
  const geometry = new BufferGeometry()
  geometry.setIndex(faces)
  geometry.setAttribute('position',position)
  geometry.setAttribute('normal',normal)
  mesh.geometry.dispose()
  mesh.geometry = geometry
  function cap(last: boolean, tx: number, ty: number) {
    const start = last ? end+sides : end
    const sign = last ? 1 : -1
    for (let j=0; j<sides; j++) {
      position.copyAt(start+j,position,(last ? end-stride : 0)+(strip ? 2*j : j))
      normal.setXYZ(start+j,sign*tx,sign*ty,0)
    }
  }
  function finish() {
    position.needsUpdate = normal.needsUpdate = true
    geometry.computeBoundingSphere()
  }
  return {position, normal, cap, finish}
}

function cableMotion(mesh: Mesh, radius: number, wire: number, z: number) {
  const steps = 144, sides = 20
  const cable = sweep(mesh,steps+1,sides)
  const circle = Array.from({length:sides},(_,i) => {
    const angle = i*2*Math.PI/sides
    return [Math.cos(angle),Math.sin(angle)]
  })
  return (wrap: number, drop: number) => {
    // The first interval is the free straight line, tangent to the stored arc.
    for (let i=0; i<=steps+1; i++) {
      const a = i ? wrap*(i-1)/steps : 0
      const x = Math.cos(a), y = Math.sin(a)
      for (let j=0; j<sides; j++) {
        const [u,v] = circle[j]
        const r = radius + wire*u/2
        cable.position.setXYZ(i*sides+j, r*x, i ? r*y : -drop, z+wire*v/2)
        cable.normal.setXYZ(i*sides+j, u*x,u*y,v)
      }
    }
    cable.cap(false,0,1)
    cable.cap(true,-Math.sin(wrap),Math.cos(wrap))
    cable.finish()
  }
}

function springMotion(mesh: Mesh, diameter: number, depth: number) {
  const steps = 960
  const spring = sweep(mesh,steps,4,true)
  const half = diameter*.0025, front = depth*.38, back = depth*.09
  const inner = diameter*.08, span = diameter*.22
  const weight = 2.5*(2*inner+span)/span
  return (rotation: number) => {
    for (let i=0; i<=steps; i++) {
      const t = i/steps
      const r = inner+span*t*t*(3-2*t), dr = 6*span*t*(1-t)
      const a = -9*Math.PI*t-rotation*t*(1+weight*(1-t))
      const da = -9*Math.PI-rotation*(1+weight*(1-2*t))
      const c = Math.cos(a), s = Math.sin(a)
      // Sweep normal to the centerline, keeping the strip thickness constant.
      const dl = Math.hypot(dr,r*da)
      const nx = -(s*dr+c*r*da)/dl, ny = (c*dr-s*r*da)/dl
      const ox = r*c+half*nx, oy = r*s+half*ny
      const ix = r*c-half*nx, iy = r*s-half*ny
      const j = i*8
      const {position:p,normal:n} = spring
      p.setXYZ(j,ox,oy,front).setXYZ(j+1,ox,oy,back)
      p.setXYZ(j+2,ox,oy,back).setXYZ(j+3,ix,iy,back)
      p.setXYZ(j+4,ix,iy,back).setXYZ(j+5,ix,iy,front)
      p.setXYZ(j+6,ix,iy,front).setXYZ(j+7,ox,oy,front)
      for (const k of [j,j+1]) {
        n.setXYZ(k,nx,ny,0).setXYZ(k+2,0,0,-1).setXYZ(k+4,-nx,-ny,0).setXYZ(k+6,0,0,1)
      }
      if (i===0 || i===steps) spring.cap(i===steps,ny,-nx)
    }
    spring.finish()
  }
}

export function balancerMotion(model: Group, {options,specs}: Variant): (angle: number) => void {
  const diameter = parseFloat(options['Case diameter']), depth = parseFloat(specs['Frame depth'])
  const start = parseFloat(options['Line extension']), eye = parseFloat(options['Eye bore'])
  const radius = diameter*.34, travel = radius*4.4, wire = parseFloat(specs['Line diameter'])
  const drum = model.getObjectByName('Drum'), bushing = model.getObjectByName('Bushing')
  const cable = model.getObjectByName('Cable'), spring = model.getObjectByName('Clock spring')
  const hook = model.getObjectByName('Hook')
  if (!(cable instanceof Mesh) || !(spring instanceof Mesh) || !drum || !bushing || !hook ||
      ![diameter,depth,start,eye,wire].every(Number.isFinite)) return () => {}
  const line = cableMotion(cable,radius,wire,-.205*depth)
  const wind = springMotion(spring,diameter,depth)
  // Include the entire stroke in the camera fit without tracking the hook.
  const top = diameter*.5+eye*1.85, bottom = -diameter*.59-travel-eye*2.04
  const scale = 2/Math.hypot(diameter,top-bottom,depth)
  model.scale.setScalar(scale)
  model.position.set(0,-(top+bottom)*scale/2,0)
  const phase = Math.acos(1-2*start/travel)
  const move = (angle: number) => {
    const payout = travel*(1-Math.cos(angle+phase))/2
    const rotation = payout/radius
    hook.position.y = start-payout
    drum.rotation.z = bushing.rotation.z = (start-payout)/radius
    line(310*Math.PI/180-rotation,diameter*.59+payout)
    wind(rotation)
  }
  move(0)
  return move
}
