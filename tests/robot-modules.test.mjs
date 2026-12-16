import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {BoxGeometry, Group, Matrix4, Mesh, Vector3} from 'three'
import {parse} from 'yaml'
import {robotModuleMotion} from '../src/robotModules.ts'

const root = 'catalog/robotics/'
const data = async path => parse(await readFile(root+path,'utf8'))
const entries = (await data('modules/index.yml')).items
const stock = new Map()
for (const path of (await data('parts/module-parts/index.yml')).items) {
  stock.set(path.split('/')[0],await data('parts/module-parts/'+path))
}
const arms = await Promise.all(entries.map(path=>data('modules/'+path)))

test('serial arm layouts have distinct joint frames and matching tube lengths, adapters and drives',()=>{
  const layouts = arms.map(item => item.robotAxes.map(({origin,twist})=>[origin[0]===0,twist]))
  assert.equal(new Set(layouts.map(x=>JSON.stringify(x))).size,20)
  for (const {robotAxes,bom,name} of arms) {
    const required = new Map()
    function add(part, variant='default') {
      const key = part+'/'+variant
      required.set(key,(required.get(key)??0)+1)
    }
    add('t8-rail-plate')
    for (const [i,{origin:[span]}] of robotAxes.entries()) {
      add('t8-rotary-module')
      if (i===0) continue
      if (span===0) add('t8-light-elbow')
      else {
        add('t8-output-adapter')
        add('t8-housing-adapter')
        add('t8-index-tube',span-25)
      }
    }
    for (const {item,variant,quantity} of bom) {
      const part = stock.get(item)
      assert.equal(part.source,'Purchased')
      assert.ok(part.variants.some(v=>v.id===variant))
      const key = item+'/'+variant
      assert.equal(required.get(key),quantity,name)
      required.delete(key)
    }
    assert.equal(required.size,0,name)
  }
})

test('serial arm preview agrees with each native motion key and each moving body',async ()=>{
  const geometry = new BoxGeometry()
  for (const [index,item] of [...arms,stock.get('t8-rotary-module')].entries()) {
    const path = index<arms.length ? 'modules/'+entries[index].replace('item.yml','model.sc')
      : 'parts/module-parts/t8-rotary-module/model.sc'
    const doc = JSON.parse(strFromU8(unzipSync(await readFile(root+path))['document.json']))
    const {joints,studies:[{keys,steps}]} = doc.assembly
    assert.equal(joints.length,item.robotAxes.length)
    assert.equal(steps,48)
    const model = new Group()
    for (const name of doc.features.flatMap(f=>f.body_names??[])) {
      const mesh = new Mesh(geometry)
      mesh.name = name
      model.add(mesh)
    }
    const move = robotModuleMotion(model,{item})
    assert.equal(typeof move,'function',item.name)
    const stages = joints.map(({id,name,a,b,exprs,kind,angle,values},i)=>{
      assert.equal(kind,'revolute')
      assert.ok(Math.abs(angle)<1e-9)
      assert.equal(a.occurrence,i===0 ? 0 : joints[i-1].b.occurrence)
      const occurrence=doc.occurrences.find(o=>o.id===b.occurrence)
      if (item.source==='Assembly') {
        // A coordinate with an expression plays in a study but cannot be
        // dragged. Apply the cycle offset to the frame, keeping the DOF free.
        const axis=item.robotAxes[i]
        const stage=doc.components.find(c=>c.id===occurrence.component)
        assert.equal(occurrence.grounded,false)
        assert.equal(exprs.values,undefined)
        assert.ok(exprs.angle.startsWith('Axis'+(i+1)+' - '))
        assert.equal(name,axis.name)
        assert.equal(stage.name,axis.component)
        assert.equal(stage.properties.Drive,name)
        assert.equal(stage.metadata.description,axis.drives)
        assert.equal(stage.metadata.part_number,item.standard+'-J'+(i+1))
        assert.equal(doc.metadata.part_number,item.standard)
      } else {
        // The single actuator has no downstream chain.
        assert.equal(joints.length,1)
        assert.ok(exprs.values?.[0]==='Axis1' || exprs.angle?.startsWith('Axis1 - '))
      }
      const x = new Vector3(...a.snap.x), z = new Vector3(...a.snap.z)
      const seat = new Matrix4().makeBasis(x,new Vector3().crossVectors(z,x),z).setPosition(...a.snap.point)
      const initial = occurrence.transform
      const points = keys.find(k=>k.joint===id).points
      assert.ok(Math.abs(values[0]-points[0][1])<1e-9)
      assert.equal(points.length,steps+1)
      return {seat,initial:new Matrix4().fromArray(initial.flat()),points}
    })
    for (let k=0;k<=steps;k++) {
      move(2*Math.PI*k/steps)
      const expected = new Matrix4()
      for (const [i,{seat,initial,points}] of stages.entries()) {
        expected.multiply(seat).multiply(new Matrix4().makeRotationZ(points[k][1]))
        for (const mesh of model.children.filter(m=>m.name.startsWith('S'+(i+1)+' '))) {
          mesh.updateMatrix()
          const actual = mesh.matrix.clone().multiply(initial)
          assert.ok(actual.elements.every((n,j)=>Math.abs(n-expected.elements[j])<1e-6),
            item.name+' / '+mesh.name+' at key '+k)
        }
      }
    }
  }
})
