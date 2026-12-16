import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {BoxGeometry, Group, Mesh, Vector3} from 'three'
import {collect,driveView} from '../tools/catalog.mjs'
import {createIndex,search} from '../src/model.ts'
import {axisPosition, cycleMotion, frames} from '../src/robotCycle.ts'

const {catalog} = await collect()
const components = new Map(catalog.items.map(i=>[i.id,i]))
const robots = catalog.items.filter(i=>i.group.startsWith('robotics/') && i.source==='Assembly')
const industrial = catalog.items.filter(i=>i.operation)
const rad = Math.PI / 180

test('robot filters count independent inputs and distinguish complete units from builds',()=>{
  const index=createIndex(catalog)
  const find=params=>search(index,{group:'robotics',...params}).map(result=>result.item.id)
  const builds=find({supply:'Build from parts'})
  const units=find({supply:'Complete unit'})
  assert.deepEqual([...builds,...units].sort(),robots.map(i=>i.id).sort())
  assert.ok(builds.includes('opposed-handoff') && builds.includes('amr-rocker-bogie'))
  assert.ok(units.includes('machine-tending-arm'))
  assert.ok(find({supply:'Build from parts',inputs:'1'}).includes('cable-chuck'))
  assert.ok(find({inputs:'6'}).includes('machine-tending-arm'))
})

async function documentOf({group,variants:[v]}) {
  const archive = await readFile('catalog/'+group+'/'+v.model.slice('data/'.length))
  const files = unzipSync(archive,{filter:f=>f.name==='document.json'})
  return JSON.parse(strFromU8(files['document.json']))
}

test('robot mechanisms have individual motion archives, installation data and exact supply references',async ()=>{
  assert.ok(robots.length>=100 && robots.filter(i=>i.operation).length>=80)
  for (const field of ['id','standard','name']) assert.equal(new Set(robots.map(i=>i[field])).size,robots.length,field)
  assert.equal(new Set(robots.map(i=>i.variants[0].preview.split('/').at(-1))).size,robots.length)
  for (const robot of robots) {
    const {id,bom,variants:[v]} = robot
    assert.ok(v.edit.names.includes(robot.operation?'Cycle':'DriveAngle'),id)
    assert.ok(robot.application && robot.principle && Object.keys(v.seat).length && bom.length,id)
    assert.equal(new Set(bom.map(r=>r.item+'/'+r.variant)).size,bom.length,id)
    for (const row of bom) {
      const part = components.get(row.item)
      const variant = part.variants.find(s=>s.id===row.variant)
      assert.ok(variant?.model && row.note?.trim(),id+' / '+row.item+' / '+row.variant)
      assert.ok(Number.isInteger(row.quantity) && row.quantity>0,id)
      if (part.source==='Custom') assert.ok(part.family==='robot-stock' && part.standard,part.id)
    }
    const {assembly:{joints,studies}} = await documentOf(robot)
    const {name,steps,keys} = studies[0]
    assert.ok(name && steps>0 && keys.length,id)
    assert.ok(keys.some(k=>k.points.some(p=>p[1]!==k.points[0][1])),id)
    assert.ok(keys.every(k=>joints.some(j=>j.id===k.joint)),id)
  }
})

// Reconstruct the absolute position of a test point using the transforms and
// parent occurrences in the delivered SolidCraft archive, independently of
// the viewer's node hierarchy and matrix multiplication.
function worldPoint(doc,occurrence,time,point) {
  while (occurrence) {
    const joint=doc.joints.find(j=>j.b.occurrence===occurrence)
    const link=doc.links?.find(l=>l.b===joint.id)
    const {points}=doc.studies[0].keys.find(k=>k.joint===(link?.a ?? joint.id))
    const i=points.findIndex(([frame],i)=>i>0 && frame>=time)
    const [start,a]=points[i-1], [end,b]=points[i]
    const input=a+(b-a)*(time-start)/(end-start)
    const value=link ? input*link.ratio + link.offset : input
    const axis=new Vector3(...joint.a.snap.z)
    const pivot=new Vector3(...joint.a.snap.point)
    if (joint.kind==='slider') point.addScaledVector(axis,value)
    else point.sub(pivot).applyAxisAngle(axis,value).add(pivot)
    occurrence=joint.a.occurrence
  }
  return point
}

test('production previews follow the native rotary and prismatic chain at every operating step',async()=>{
  const probe=new Vector3(8.5,-17,13.4)
  const cube=new BoxGeometry()
  for (const item of industrial) {
    const {operation:op,id}=item
    const {assembly,features,occurrences,components,params}=await documentOf(item)
    const study=assembly.studies[0]
    assert.equal(study.name,'Operating cycle',id)
    assert.equal(study.keys.length,op.axes.filter(a=>!a.driver).length,id)
    assert.equal(assembly.links?.length||0,op.axes.filter(a=>a.driver).length,id)
    assert.equal(params.find(p=>p.name==='Cycle').expr,'-1',id)
    const model=new Group()
    for (const name of features.flatMap(f=>f.body_names||[])) {
      const mesh=new Mesh(cube)
      mesh.name=name
      model.add(mesh)
    }
    const animate=cycleMotion(model,op)
    assert.equal(typeof animate,'function',id)
    const mapped=op.axes.flatMap(j=>j.bodies)
    assert.equal(new Set(mapped).size,mapped.length,id)
    for(const axis of op.axes) {
      assert.equal(axis.values.length,op.phases.length+1,id)
      assert.ok(axis.values.some(x=>x!==0),id)
      if (!axis.bodies.length) {
        assert.equal(item.group,'cnc/machines/edm',id)
        assert.match(axis.key,/^belt_[ABCD][23]?_frame$/)
        assert.ok(['x','u'].includes(axis.driver),id)
        assert.ok(op.axes.some(a=>a.parent===axis.key && a.driver===(axis.driver==='x'?'y':'v') && a.bodies.length),id)
      }
      const joint=assembly.joints.find(j=>j.name===axis.name)
      const occurrence=occurrences.find(o=>o.id===joint.b.occurrence)
      const component=components.find(c=>c.id===occurrence.component)
      assert.equal(component.name,axis.component,id)
      assert.ok(component.properties['Moving bodies'] && component.properties['Assembly parts'],id)
      assert.equal(occurrence.grounded,false,id)
      assert.equal(joint.exprs?.values,undefined,id)
      if (axis.driver) {
        const input=op.axes.find(a=>a.key===axis.driver)
        const source=assembly.joints.find(j=>j.name===input.name)
        const link=assembly.links.find(l=>l.b===joint.id)
        assert.equal(link.a,source.id,id)
        assert.ok(!study.keys.some(k=>k.joint===joint.id),id)
        assert.ok(axis.values.every((v,k)=>Math.abs(v-axis.ratio*input.values[k])<1e-6),id)
      } else {
        assert.ok(joint.exprs.limits[0].every(v=>v.includes('FreeMotion')),id)
      }
    }
    for (let k=0;k<=study.steps;k++) {
      const percent=100*k/study.steps
      animate(percent*rad)
      for(const axis of op.axes) {
        const joint=assembly.joints.find(j=>j.name===axis.name)
        const expected=worldPoint(assembly,joint.b.occurrence,k,probe.clone())
        for (const name of axis.bodies) {
          const mesh=model.getObjectByName(name)
          mesh.updateMatrix()
          const actual=probe.clone().applyMatrix4(mesh.matrix)
          assert.ok(expected.distanceTo(actual)<1e-5,id+' '+name+' '+k)
        }
      }
    }
  }
  cube.dispose()
})

test('cycloidal output follows the disc, with the pin orbit fitting the output windows',()=>{
  const op=components.get('cycloidal-actuator').operation
  for (let i=0;i<=720;i++) {
    const p=i/7.2, transforms=frames(op,p)
    assert.ok(Math.abs(axisPosition(op.axes[0],p)+11*axisPosition(op.axes[2],p))<1e-6)
    for (let j=0;j<4;j++) {
      const pin=new Vector3(22*Math.cos(j*Math.PI/2),22*Math.sin(j*Math.PI/2),16)
      const hole=pin.clone().add(new Vector3(1.5,0,0)).applyMatrix4(transforms.get('disc'))
      pin.applyMatrix4(transforms.get('carrier'))
      const separation=hole.distanceTo(pin)
      assert.ok(Math.abs(separation-1.5)<1e-6 && separation+2.5<4.1)
    }
  }
})

test('inside files hide covers without removing any geometry or disconnecting the drive',async()=>{
  for(const item of industrial) {
    const {operation,id,group,variants:[v]}=item
    if (!operation.covers.length) {assert.ok(!v.insideModel,id);continue}
    assert.equal(v.insideModel,'data/'+id+'/inside.sc')
    const raw=await readFile('catalog/'+group+'/'+v.model.slice(5))
    const cut=JSON.parse(strFromU8(unzipSync(driveView(raw,operation.covers))['document.json']))
    const original=await documentOf(item)
    assert.deepEqual(cut.visibility.hidden_bodies,[...new Set(operation.covers)],id)
    assert.deepEqual(cut.assembly,original.assembly,id)
    assert.deepEqual(cut.features,original.features,id)
  }
})

test('four-axis EDM keeps wire centred in the two die lands and conserves each open belt length',async()=>{
  const item=components.get('wire-edm')
  const op=item.operation
  const {features,params}=await documentOf(item)
  const axis=key=>op.axes.find(j=>j.key===key)
  const body=name=>features.find(f=>f.body_names?.includes(name))
  assert.deepEqual(op.axes.slice(0,4).map(j=>j.key),['y','x','v','u'])
  assert.equal(axis('x').parent,'y')
  assert.equal(axis('u').parent,'v')
  assert.equal(axis('takeup').parent,'u')
  assert.ok(axis('x').bodies.includes('Brake lever'))
  assert.ok(axis('u').bodies.includes('Upper wire die'))
  assert.equal(params.find(p=>p.name==='SlopeX').expr,'(Pose4-Pose2)/(72 mm)')
  assert.equal(params.find(p=>p.name==='SlopeY').expr,'(Pose3-Pose1)/(72 mm)')
  assert.match(body('Cutting strand').height,/WireScale/)
  assert.equal(op.flex.length,16)
  for(const run of op.flex) {
    const dim=run.axis==='X'?'length':'width'
    assert.match(body(run.body)[dim],/Pose[1-4]/)
  }
  const model=new Group()
  for(const name of features.flatMap(f=>f.body_names || [])) {
    const isWire=name==='Cutting strand'
    const geometry=isWire ? new BoxGeometry(.3,.3,72).translate(0,0,165) : new BoxGeometry(200,200,1)
    const mesh=new Mesh(geometry)
    mesh.name=name
    model.add(mesh)
  }
  const cycle=cycleMotion(model,op)
  const wire=model.getObjectByName('Cutting strand')
  for(let i=0;i<=120;i++){
    const p=i*100/120
    cycle(p*rad)
    const at=key=>axisPosition(axis(key),p)
    wire.updateMatrix()
    const bottom=new Vector3(at('x'),at('y'),129)
    const top=new Vector3(at('u'),at('v'),201)
    assert.ok(new Vector3(0,0,129).applyMatrix4(wire.matrix).distanceTo(bottom)<1e-6)
    assert.ok(new Vector3(0,0,201).applyMatrix4(wire.matrix).distanceTo(top)<1e-6)
    const slope=Math.hypot(top.x-bottom.x,top.y-bottom.y)/72
    assert.ok(.125*slope+.15*Math.hypot(1,slope)<.33/2)
    const changes={A:0,B:0,C:0,D:0}
    for(const run of op.flex) {
      const part=model.getObjectByName(run.body)
      const coordinate=run.axis.toLowerCase()
      let min=Infinity,max=-Infinity
      const point=new Vector3()
      for(let n=0;n<part.geometry.attributes.position.count;n++) {
        part.getVertexPosition(n,point)
        min=Math.min(min,point[coordinate])
        max=Math.max(max,point[coordinate])
      }
      assert.ok(Math.abs(max-min-200-at(run.move)*run.sign)<1e-5)
      changes[run.body[0]]+=max-min-200
    }
    for(const delta of Object.values(changes))assert.ok(Math.abs(delta)<1e-5)
    for(const [key,mm] of Object.entries({A:at('u')+at('v'),B:at('u')-at('v'),C:at('y')-at('x'),D:-at('x')-at('y')})){
      assert.ok(Math.abs(at('belt_'+key+'_frame')+at('belt_'+key)-11.25*mm)<1e-6)
    }
  }
})
