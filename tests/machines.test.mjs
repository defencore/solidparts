import assert from 'node:assert/strict'
import {test} from 'node:test'
import {readFile} from 'node:fs/promises'
import {strFromU8,unzipSync} from 'fflate'
import {collect,driveView} from '../tools/catalog.mjs'
import {buildList,machineKit} from '../src/machineKit.ts'
import {search,createIndex} from '../src/model.ts'

const {catalog} = await collect()
const machines = catalog.items.filter(i=>i.machine)
const stock = catalog.items.filter(i=>i.family==='machine-stock')
const byId = new Map(catalog.items.map(i=>[i.id,i]))
const xyWireModels = ['wire-edm-xy','edm-dancer-feed']
const axes = id=>Object.fromEntries(byId.get(id).operation.axes.map(a=>[a.key,a]))

test('machine builds and their stock are reachable by machine type and Ukrainian search terms',()=>{
  const index = createIndex(catalog)
  const find = q=>search(index,{group:'cnc/machines',q}).map(hit=>hit.item.id)
  for (const [q,id] of [['лазерний гравер','laser-diode-xy'],['фрезер','cnc-mill-5'],
      ['натяг дроту','edm-wire-feed'],['натяг дроту','edm-dancer-feed'],['електроерозійна різка','wire-edm-xy'],
      ['великий відкритий принтер','printer-open-large'],
      ['малий закритий принтер','printer-enclosed-mini']]) assert.ok(find(q).includes(id),q)
  assert.deepEqual(find('350 × 350 × 360'),['printer-open-large'])
  assert.deepEqual(find('360 × 350 × 350'),[])
  const used = new Set(machines.flatMap(i=>i.bom.map(r=>r.item)))
  for (const item of stock) {
    assert.ok(used.has(item.id),item.id)
    assert.ok(item.variants[0].edit.names.length,item.id)
    assert.ok(item.image.endsWith('.webp'),item.id)
  }
  for (const item of machines) {
    assert.equal(item.family,'machine')
    assert.ok(item.machine.area && item.machine.application && item.machine.drive,item.id)
    assert.ok(item.machine.steps.length>=3 && item.variants[0].edit.names.includes('Cycle'),item.id)
    assert.ok(item.bom.every(r=>r.note && r.variant),item.id)
    assert.ok(item.bom.some(r=>byId.get(r.item).group===item.group.replace('/machines/','/machine-parts/')),item.id)
  }
})

test('mill guide cuts, paired supports and supplier codes survive catalog generation',()=>{
  const index=createIndex(catalog)
  const find=q=>search(index,{group:'cnc/machine-parts',q}).map(hit=>hit.item.id)
  for(const [q,id] of [['BK12','mill-bk12'],['BF-12','mill-bf12'],['6000ZZ','mill-bf12'],
    ['7001ATYDFC8P5','mill-bk12'],['HGH15CAZAH','mill-hgh15'],['5-001624','mill-hgh15'],
    ['HGR20R4000H','fixture-cnc-hgr20']]) assert.equal(find(q)[0],id,q)
  for(const id of ['cnc-mill-3','cnc-mill-4','cnc-mill-5']){
    const {rows,buyCsv}=buildList(byId.get(id),catalog.items)
    const feeds=rows.filter(r=>r.item.startsWith('mill-sfu1605-'))
    const guides=rows.filter(r=>r.item.startsWith('mill-hgr15-'))
    assert.equal(feeds.length,3)
    assert.equal(guides.length,3)
    for(const length of [300,400,500]){
      const guide=guides.find(r=>r.item.endsWith('-'+length))
      assert.equal(guide.quantity,2)
      assert.ok(guide.reference.includes('HGR15R4000H') && guide.reference.includes('cut to '+length+' mm'))
      const feed=feeds.find(r=>r.item.endsWith('-'+length))
      assert.equal(feed.quantity,1)
      assert.ok(feed.reference.includes('SFNU01605-4') && feed.reference.includes('L'+length+' mm'))
      assert.ok(buyCsv.includes(guide.reference) && buyCsv.includes(feed.reference))
    }
    for(const [key,count] of [['mill-hgh15',12],['mill-bk12',3],['mill-bf12',3],['mill-coupling',3]]){
      assert.equal(rows.find(r=>r.item===key).quantity,count)
    }
    assert.equal(buyCsv.match(/23HS32-4004S/gi).length,1)
    assert.ok(buyCsv.includes('23HS32-4004S","'+(id==='cnc-mill-4'?4:3)+'"'))
  }
})

test('supplier quotations and fabricated plates stay out of the shopping list',()=>{
  for (const item of machines) {
    const {rows,buyCsv}=buildList(item,catalog.items)
    for (const r of rows) {
      assert.equal(buyCsv.includes(r.code),r.action==='Buy',r.code)
      if(r.action==='Buy') assert.ok(r.reference && !r.reference.startsWith('OEM '),r.item)
    }
    if (item.group==='cnc/machines/lasers') {
      assert.ok(rows.some(r=>r.item.endsWith('-package') && r.action==='Quote'))
      assert.ok(rows.some(r=>r.action==='Buy' && /Zaber|Festo/i.test(r.reference)))
    }
  }
})

test('native machine inputs follow nominal screw leads and rotary drives',()=>{
  for (const id of ['laser-diode-xy','laser-co2-xy','laser-fiber-xy']) {
    const a=axes(id)
    assert.equal(Object.values(a).filter(j=>!j.driver).length,2)
    for (const k of ['x','y']) assert.equal(a[k].driver,'motor_'+k)
  }
  for (const id of ['cnc-mill-3','cnc-mill-4','cnc-mill-5']) {
    const a=axes(id)
    for (const k of ['x','y','z']) {
      assert.equal(a[k].ratio*360,5)
      for (const bearing of ['BK12','BF12']) {
        const cage=a[bearing+'_motor_'+k]
        assert.equal(cage.driver,'motor_'+k)
        assert.ok(cage.ratio>0 && cage.ratio<.5)
        assert.equal(cage.bodies.filter(n=>n.includes(' ball ')).length,bearing==='BK12'?22:7)
      }
    }
    assert.ok(a.blower && !a.blower.driver)
  }
  assert.equal(axes('mill-sfu1605-stage').saddle.ratio*360,5)
  for (const id of ['mill-a-indexer','cnc-mill-4']) assert.equal(axes(id).spindle.ratio,.25)
  for (const id of ['mill-ac-trunnion','cnc-mill-5']) {
    const a=axes(id)
    assert.equal(a.turntable.parent,'cradle')
    assert.equal(a.turntable.driver,'cRotor')
    assert.equal(a.cradle.driver,'aRotor')
  }
  for (const type of ['open','enclosed']) for(const size of ['mini','large']) {
    const a=axes('printer-'+type+'-'+size)
    assert.equal(a.z.ratio*360,8)
    assert.equal(a.twin_z.driver,'motor_z')
    assert.equal((a.hobB || a.hob2).ratio,-1)
    assert.ok((a.reel || a.payout).driver)
    assert.equal(Object.keys(a).filter(k=>k.startsWith('door')).length,type==='open'?0:size==='mini'?1:2)
  }
})

test('XY wire EDM uses one native definition per stock item and independently placed copies',async()=>{
  const load=async id=>JSON.parse(strFromU8(unzipSync(await readAsset(byId.get(id).variants[0].model))['document.json']))
  const parts=[
    ['edm-roll-bearing','Y roll 1 bearing',10],
    ['edm-shielded-bearing','Supply bearing 1',12],
    ['edm-drive-spacer','Supply spacer 1',12],
    ['edm-drive-screw','Supply motor screw 1',12],
    ['edm-disc-coupling','Pull coupling',3]
  ]
  for(const id of xyWireModels) {
    const doc=await load(id)
    assert.ok(!doc.links?.length)
    const body=name=>doc.features.find(f=>f.body_names?.includes(name))
    for(const [slug,source,count] of parts) {
      const stock=await load(slug)
      const row=byId.get(id).bom.find(r=>r.item===slug)
      assert.equal(row.quantity,count,slug)
      const template=body(source)
      const cuts=doc.features.filter(f=>f.participants?.includes(source))
      const values=Object.fromEntries(stock.params.map(p=>[p.name,p.expr]))
      const normalized=(f,origin)=>[f.operation,f.radius.replace('StockDiameter',values.StockDiameter),
        parseFloat(values[f.height] || f.height),f.base[1]-origin.base[1]]
      assert.deepEqual([template,...cuts].map(f=>normalized(f,template)),
        stock.features.map(f=>normalized(f,stock.features[0])),slug)
      const copies=doc.features.filter(f=>f.type==='move' && f.copy && f.bodies[0]===source)
      assert.equal(copies.length,count-1,slug)
      assert.equal(new Set([source,...copies.flatMap(f=>f.body_names)]).size,count)
    }
    for(const plane of ['X','Y']) for(let i=1;i<=5;i++) {
      const name=plane+' roll '+i
      const roll=body(name), bearing=body(name+' bearing')
      assert.equal(bearing.component,roll.component)
      const [x,y,z]=body('Y roll 1 bearing').base
      const origin=plane==='Y'?[x,y,z]:[y,-x,z]
      if(plane==='X') {
        assert.deepEqual(bearing.rotate_axis,[0,0,1])
        assert.equal(Number(bearing.angle),-90)
      }
      const center=origin.map((v,k)=>v+Number(bearing.translate?.[k] || 0))
      assert.deepEqual(center,roll.base,name)
    }
  }
})

test('XY wire EDM draws one continuous strand across the load pin, two grooved wheels and the adjustable nip',async()=>{
  for (const id of xyWireModels) {
    const item=byId.get(id)
    const a=axes(id)
    const files=unzipSync(await readAsset(item.variants[0].model))
    const {features}=JSON.parse(strFromU8(files['document.json']))
    const body=name=>features.find(f=>f.body_names?.includes(name))
    const cuts=name=>features.filter(f=>f.operation==='cut' && f.participants?.includes(name))
    const radius=f=>Number(f.radius.match(/^\(([\d.]+) mm\) \/ 2$/)[1])/2
    const wire=radius(body('Cutting strand'))
    assert.equal(wire,.125)
    assert.equal(Object.keys(a).length,id==='wire-edm-xy'?22:16)
    assert.deepEqual(a.feed.axis,[0,-1,0])
    assert.equal(a.feed.driver,undefined)
    const transport=(key,signedRadius)=>{
      assert.equal(a[key].parent,'base',id+' '+key)
      assert.equal(a[key].driver,'feed',id+' '+key)
      assert.ok(Math.abs(a[key].ratio*signedRadius-16)<1e-9,key)
      a[key].values.forEach((v,i)=>assert.ok(Math.abs(v*signedRadius-a.feed.values[i]*16)<1e-6,key))
    }
    // The sensor stays fixed as both halves of the 180° wrap pull upwards.
    assert.ok(body('Load roller transducer'))
    assert.ok(!Object.values(a).some(j=>j.bodies.includes('Load roller transducer')))
    assert.ok(a.dancer.bodies.includes('Dancer roller') && a.dancer.bodies.includes('Dancer hub'))
    assert.equal(buildList(item,catalog.items).rows.find(r=>r.item==='edm-dancer-axle').action,'Quote')
    const lower=body('Dancer wrap'), upper=body('Return wrap')
    for (const [wrap,roller,key,sign] of [[lower,'Dancer roller','dancer',-1],[upper,'Guide roller','crown',1]]) {
      assert.deepEqual(wrap.center,a[key].origin)
      assert.equal(Number(wrap.minor),wire)
      assert.equal(Number(wrap.major),radius(body(roller))+wire)
      transport(key,sign*Number(wrap.major))
    }
    const span=(name,x,z0,z1)=>{
      const leg=body(name)
      assert.deepEqual(leg.base,[x,0,z0],name)
      assert.equal(leg.base[2]+Number(leg.height),z1,name)
      assert.equal(radius(leg),wire)
    }
    const takeOff=name=>body(name).base[0]+radius(body(name))+wire
    const left=lower.center[0]-Number(lower.major), right=lower.center[0]+Number(lower.major)
    assert.equal(takeOff('Supply winding'),left)
    assert.equal(upper.center[0]-Number(upper.major),right)
    assert.equal(takeOff('Return winding'),upper.center[0]+Number(upper.major))
    span('Down fixed strand',left,lower.center[2],body('Supply winding').base[2])
    span('Up fixed strand',right,lower.center[2],upper.center[2])
    span('Cutting strand',0,body('Return winding').base[2],upper.center[2])
    for(const [reel,key] of [['Supply','supply'],['Return','collect']]) {
      const pack=body(reel+' winding')
      assert.equal(pack.base[1]+Number(pack.height)/2,0)
      assert.equal(Number(pack.height),12)
      transport(key,radius(pack)+wire)
      for(const part of ['collar','collar screw','face clamp','arbor']) {
        assert.ok(a[key].bodies.includes(reel+' '+part),reel+' '+part)
      }
    }
    const capstan=body('Capstan roller'), pinch=body('Pinch roller')
    assert.equal(capstan.base[0]-radius(capstan),wire)
    assert.equal(pinch.base[0]+radius(pinch),-wire)
    transport('nip',radius(pinch)+wire)
    // The eccentric must be able to advance the pressure wheel toward +X.
    assert.equal(cuts('Nip eccentric')[0].base[0],pinch.base[0])
    assert.equal(body('Nip eccentric').base[0]-pinch.base[0],.5)
    for(const plane of ['X','Y']) for(let i=1;i<=5;i++) {
      const across=plane==='Y'?0:1
      const roll=body(plane+' roll '+i)
      const side=i%2?-1:1
      const pivot=cuts(plane+' straightener carrier').find(f=>f.base[2]===roll.base[2])
      assert.equal(roll.base[across],side*(radius(roll)+wire))
      assert.equal(roll.base[across]-pivot.base[across],side*.25)
      transport('roll'+plane+i,side*(plane==='X'?1:-1)*(radius(roll)+wire))
    }
  }
})

test('XY wire EDM seats interchangeable diamond dies and drives the capstan on a milled flat',async()=>{
  for (const id of xyWireModels) {
    const item=byId.get(id)
    const {rows,buyCsv}=buildList(item,catalog.items)
    for(const [part,action] of [['guide','Quote'],['guide-sleeve','Make'],['die-retainer','Make']]) {
      const row=rows.find(r=>r.item==='edm-'+part)
      assert.equal(row.quantity,2)
      assert.equal(row.action,action)
    }
    assert.ok(!buyCsv.includes('X052B040G65'))
    const files=unzipSync(await readAsset(item.variants[0].model))
    const {features}=JSON.parse(strFromU8(files['document.json']))
    const cuts=name=>features.filter(f=>f.participants?.includes(name) && f.operation==='cut')
    for (const [side,z] of [['Upper',261],['Lower',170]]) {
      const [hole,entry,exit]=cuts(side+' diamond guide')
      assert.equal(hole.radius,'(0.255 mm) / 2')
      assert.equal(entry.type,'cone')
      assert.equal(exit.type,'cone')
      assert.equal(entry.top_radius,hole.radius)
      assert.equal(exit.radius,hole.radius)
      assert.ok(Math.abs(entry.base[2]+Number(entry.height)-(z-.2))<1e-8)
      assert.ok(Math.abs(exit.base[2]-(z+.2))<1e-8)
      assert.equal(cuts(side+' guide sleeve').length,2)
      assert.equal(cuts(side+' die retainer').length,3)
    }
    assert.equal(cuts('Capstan axle').length,1)
    assert.equal(features.filter(f=>f.type==='thread' && f.modeled).length,13)
    assert.ok(item.machine.views['Die seat'].includes('Upper diamond guide'))
  }
})

test('XY wire EDM separates wire transport, flushing, tank level and the resin side stream',()=>{
  const item=byId.get('wire-edm-xy')
  const a=axes(item.id)
  assert.equal(a.flush.driver,undefined)
  assert.equal(a.level.kind,'slider')
  assert.deepEqual(a.flush.bodies,['Flush impeller'])
  const {rows,buyCsv}=buildList(item,catalog.items)
  const qty=key=>rows.find(r=>r.item==='edm-'+key)?.quantity
  for (const key of ['sediment','polisher','settler','drain','jet-feed','upper-jet','lower-jet','conductivity','pressure','flush-pump']) {
    assert.equal(qty(key),1,key)
  }
  for (const key of ['filter-body','contact','jet-needle','guide','pack-sensor']) assert.equal(qty(key),2,key)
  assert.ok(buyCsv.includes('155225-43') && buyCsv.includes('155273-43'))
  assert.ok(buyCsv.includes('ISO 4032 M5') && buyCsv.includes('ISO 4032 M8'))
  assert.equal(rows.find(r=>r.item==='edm-flush-pump').action,'Quote')
  assert.equal(qty('contact-adapter'),2)
  assert.equal(qty('pan-arm'),1)
  assert.equal(qty('die-arm'),1)
  assert.equal(qty('guide-adapter'),undefined)
  const feed=byId.get('edm-dancer-feed').bom
  assert.equal(feed.find(r=>r.item==='edm-guide-adapter').quantity,2)
  assert.equal(feed.find(r=>r.item==='edm-die-arm').quantity,2)
  assert.ok(!feed.some(r=>['edm-contact-adapter','edm-pan-arm','edm-flush-pump'].includes(r.item)))
})

test('inspection groups map to solid bodies in the native assembly, including in Inside mode',async()=>{
  for (const item of machines) {
    const files=unzipSync(await readAsset(item.variants[0].model))
    const doc=JSON.parse(strFromU8(files['document.json']))
    const bodies=new Set(doc.features.flatMap(f=>f.body_names || []))
    const entries=Object.entries(item.machine.views)
    assert.ok(entries.length,item.id)
    for(const [label,names] of entries) {
      assert.ok(names.length>1 && names.every(name=>bodies.has(name)),item.id+' '+label)
      assert.ok(names.some(n=>!item.operation.covers.includes(n)),item.id+' '+label)
    }
  }
})

async function readAsset(url) {
  const [,id,filename] = url.split('/')
  const item=byId.get(id)
  const raw=await readFile('catalog/'+item.group+'/'+url.slice(5).replace(/inside\.sc$/,'model.sc'))
  return filename==='inside.sc' ? driveView(raw,item.operation.covers) : raw
}

test('offline build packages include exact model variants, rotary subassemblies and component quantities',async()=>{
  for(const item of machines) {
    const list=buildList(item,catalog.items)
    const fetched = new Set()
    const files=unzipSync(await machineKit(item,list,url=>{
      assert.ok(!fetched.has(url), 'Duplicate model request in ' + item.id + ': ' + url)
      fetched.add(url)
      return readAsset(url)
    }))
    assert.equal(strFromU8(files['Parts.csv']).replace(/^\uFEFF/,''),list.csv)
    assert.equal(strFromU8(files['Buy.csv']).replace(/^\uFEFF/,''),list.buyCsv)
    assert.ok(strFromU8(files['Build.txt']).includes(item.machine.steps[0]))
    assert.equal(Buffer.compare(files[item.id+'.sc'],await readAsset(item.variants[0].model)),0)
    assert.ok(list.rows.some(r=>r.action==='Buy') && list.rows.some(r=>r.action==='Make'),item.id)
    assert.equal(new Set(list.rows.map(r=>r.code)).size,list.rows.length,item.id)
    for (const r of list.rows) {
      const path=r.action+'/'+r.code+'-'+r.part.id+'-'+r.variant.id+'.sc'
      assert.equal(Buffer.compare(files[path],await readAsset(r.variant.model)),0,path)
      if (r.part.machine) for (const child of r.part.bom) {
        assert.equal(list.rows.find(line=>line.code===child.code).quantity,child.quantity*r.quantity)
      }
    }
  }
  const item=machines[0]
  await assert.rejects(machineKit(item,buildList(item,catalog.items),async()=>new Uint8Array()),/model.sc/)
})

test('upward EDM feed has tangent reels, a grooved turn, opposed pads and a releasable spring', async()=>{
  for (const id of ['wire-edm','edm-wire-feed']) {
    const item=byId.get(id), a=axes(id)
    const files=unzipSync(await readAsset(item.variants[0].model))
    const {features,params}=JSON.parse(strFromU8(files['document.json']))
    const body=name=>features.find(f=>f.body_names?.includes(name))
    const radius=name=>Number(body(name).radius.match(/^\(([\d.]+) mm\) \/ 2$/)[1])/2
    const param=name=>params.find(p=>p.name===name).expr
    const wire=radius('Rising strand')
    assert.equal(wire,.15)
    const [x,,z]=body('Inlet wire').base
    assert.equal(x,a.payoff.origin[0])
    assert.equal(z,a.payoff.origin[2]-radius('Supply wire pack')-wire)
    const turn=body('Entry wire bend')
    assert.deepEqual(turn.center,a.entry.origin)
    assert.equal(x+Number(body('Inlet wire').height),turn.center[0])
    assert.equal(z+Number(turn.major),turn.center[2])
    assert.equal(radius('Entry sheave')+wire,Number(turn.major))
    assert.equal(turn.center[0]+Number(turn.major),0)
    assert.deepEqual(body('Rising strand').base,[0,0,turn.center[2]])
    assert.equal(body('Brake fixed pad').corner[0],wire)
    assert.ok(Math.abs(body('Brake pressure pad').corner[0]+Number(body('Brake pressure pad').length)+wire)<1e-8)
    assert.equal(param('BrakeTurns'),'2')
    assert.equal(param('Threading'),'0')
    assert.match(param('Advance'),/0\.8 mm.*BrakeTurns/)
    assert.match(param('ReleaseAngle'),/Threading/)
    assert.match(param('SpringLength'),/Advance.*LiftOff/)
    assert.match(body('Brake spring').pitch,/SpringLength/)
    const reel=radius('Take-up wire pack')+wire
    assert.equal(reel,a.takeup.origin[0])
    assert.equal(a.takeup.origin[2],body('Winding strand').base[2]+Number(body('Winding strand').height))
    for(const [key,r] of [['payoff',radius('Supply wire pack')+wire],['entry',Number(turn.major)]]) {
      assert.equal(a[key].driver,'takeup')
      assert.equal(a[key].parent,id==='wire-edm'?'x':'base')
      assert.deepEqual(a[key].axis,[0,-1,0])
      assert.ok(Math.abs(a[key].ratio*r-reel)<1e-9)
    }
    assert.equal(a.takepinion.driver,'takeup')
    assert.ok(Math.abs(a.takepinion.ratio*24+28)<1e-8)
    assert.ok(item.machine.views.Brake.includes('Brake spring'))
    assert.ok(item.machine.views['Pay-off'].includes('Supply bobbin'))
    assert.equal(item.bom.find(r=>r.item==='sealed-ball-bearing' && r.variant==='6252rs').quantity,3)
  }
})
