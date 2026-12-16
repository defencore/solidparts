import { BufferGeometry, Group, Matrix4, Mesh } from 'three'

// Neutral mesh comes from the native file at BrakeTurns=2, Threading=0.
// Rebuild these local transforms from that mesh so repeated edits do not drift.
const neutral = new WeakMap<Mesh,BufferGeometry>()
export function brakeSetting(turns:number,release:number) {
  const angle=Math.max(0,Math.min(1,release))*2.86*Math.PI/180
  const advance=Math.max(0,Math.min(5,turns))*.8
  const shift=(7+40*Math.sin(angle))/Math.cos(angle)-7
  return {angle,advance,shift,length:18-advance-shift}
}
export function adjustBrake(model:Group,turns:number,release:number) {
  const {angle,advance,shift,length}=brakeSetting(turns,release)
  function transform(name:string, matrix:Matrix4) {
    const body=model.getObjectByName(name)
    if (!(body instanceof Mesh)) return
    const geometry=body.geometry as BufferGeometry
    if (!neutral.has(body)) neutral.set(body,geometry.clone())
    const source=neutral.get(body)!
    for (const key of ['position','normal']) geometry.getAttribute(key).array.set(source.getAttribute(key).array)
    geometry.applyMatrix4(matrix)
  }
  const offset=(x:number,z=0)=>new Matrix4().makeTranslation(x,0,z)
  const lever=offset(-12,56).multiply(new Matrix4().makeRotationY(-angle)).multiply(offset(12,-56))
  transform('Brake lever',lever)
  transform('Brake pressure pad',lever)
  transform('Brake follower',offset(-shift))
  transform('Brake screw',offset(advance-1.6,96).multiply(new Matrix4().makeRotationX(turns*2*Math.PI)).multiply(offset(0,-96)))
  transform('Brake spring',offset(-42+advance).multiply(new Matrix4().makeScale(length/16.4,1,1)).multiply(offset(40.4)))
}
