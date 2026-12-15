import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {collect} from '../tools/catalog.mjs'
import {createIndex, matchingVariant, matingPart, search, typeChoices} from '../src/model.ts'
import {driveMotion} from '../src/drive.ts'

const {catalog} = await collect()
const {items} = catalog
const part = id => items.find(p => p.id === id)

test('matching component links preserve mating dimensions in both directions', () => {
  for (const [source, target, fields] of [
    ['grooved-pin','crescent-ring', {Diameter:'Shaft diameter'}],
    ['linear-shaft','linear-bearing-block', {Diameter:'Bore'}],
    ['flat-belt','flat-belt-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt thickness':'Belt thickness'}],
    ['round-belt','round-belt-pulley', {'Pitch diameter':'Pitch diameter','Cord diameter':'Cord diameter'}],
    ['v-belt','v-groove-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt height':'Belt height'}],
  ]) {
    for (const v of part(source).variants) {
      const match = matingPart(items,part(source),v)
      assert.equal(match?.item.id,target,source+'/'+v.id)
      const back = matingPart(items,match.item,match.variant)
      assert.equal(back?.item.id,source)
      for (const [x,y] of Object.entries(fields)) {
        assert.ok(v.options[x])
        assert.equal(match.variant.options[y],v.options[x])
        assert.equal(back.variant.options[x],v.options[x])
      }
      if (source === 'grooved-pin') for (const key of ['Groove diameter','Groove width']) {
        assert.ok(v.seat[key])
        assert.equal(match.variant.seat[key],v.seat[key])
      }
    }
  }
})

test('Acme and metric trapezoidal screws share their profile and travel with the selected nut', () => {
  for (const series of ['tr','acme']) {
    for (const v of part(series+'-lead-screw').variants) {
      const nut = matchingVariant(part(series+'-flange-nut'),v.options)
      assert.equal(nut.options.Thread,v.options.Thread)
      for (const key of ['Major diameter','Lead per turn','Included angle']) {
        assert.ok(v.specs[key])
        assert.equal(nut.specs[key],v.specs[key])
      }
    }
  }
})

test('component searches distinguish size, thread notation and Ukrainian terms', () => {
  const index = createIndex(catalog)
  const find = q => search(index,{q}).map(r => r.item.id)
  assert.equal(find('M3 x 5,7')[0],'heat-set-insert')
  assert.equal(find('Т-паз')[0],'t-slot-nut')
  assert.equal(find('карданний шарнір')[0],'universal-joint')
  assert.equal(find('роликова каретка')[0],'v-slot-carriage')
  assert.ok(find('планетарний редуктор').includes('inline-speed-reducer'))
  assert.deepEqual(find('T8 lead 8 Ø8 L300mm'),['t8-screw-drive','t8-lead-screw'])
  assert.deepEqual(find('T8 lead 2 Ø8 L100mm').sort(),['t8-lead-screw','t8-screw-drive','t8-two-hole-drive'])
  for (const q of ['TR8x2','гайка ТР8х2','TR8×2 гайка з двома вушками','T8 two-hole brass nut']) {
    assert.equal(find(q)[0],'t8-two-hole-nut')
  }
  assert.ok(!find('T8×4').includes('t8-two-hole-nut'))
  assert.ok(find('T8×4').includes('t8-flange-nut'))
  assert.equal(find('Disc magnet 10x3')[0],'disc-magnet')
  assert.equal(find('Ring shim 8,1×0,2')[0],'ring-shim')
  assert.equal(find('Slotted shim 7x0.25')[0],'slotted-shim')
  assert.equal(find('Disc magnet 3x10').length,0)
  for (const id of ['s-hook','v-belt','acme-lead-screw','roller-chain-sprocket']) {
    assert.equal(find(part(id).name)[0],id)
  }
  assert.deepEqual(find('Tr 8x2').sort(),['t8-two-hole-drive','t8-two-hole-nut','tr-flange-nut','tr-lead-screw'])
})

test('the narrow TR8×2 flange and the assembled nut have the same mounting dimensions', async () => {
  const nut = part('t8-two-hole-nut')
  assert.ok(typeChoices(items,part('t8-flange-nut')).includes(nut))
  const drive = matingPart(items,nut,nut.variants[0])
  assert.equal(drive.item.id,'t8-two-hole-drive')
  assert.equal(matingPart(items,drive.item,drive.variant).item,nut)
  const screw = matchingVariant(part('t8-lead-screw'),drive.variant.options)
  assert.equal(screw.options.Thread,'T8×2')
  assert.equal(screw.options.Length,'100 mm')
  for (const item of [nut,drive.item]) {
    const [v] = item.variants
    const path = 'catalog/'+item.group+'/'+v.model.slice(5)
    const doc = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
    const params = Object.fromEntries(doc.params.map(p=>[p.name,parseFloat(p.expr)]))
    for (const [k,n] of Object.entries({
      Major:8,Pitch:2,Starts:1,NutLength:10.5,Hub:10.2,FlangeLength:27,FlangeWidth:12.6,
      EndRadius:12,Thickness:3.5,FlangeOffset:5,HoleSpacing:18,Hole:3,
    })) {
      assert.equal(params[k],n,k)
      assert.ok(v.edit.names.includes(k),k)
    }
    assert.equal(params.NutLength-params.FlangeOffset-params.Thickness,2)
  }
})

test('heat-set inserts share a selector and preserve the thread when switching designs', () => {
  const designs = typeChoices(items,part('heat-set-insert')).filter(p=>p.id.endsWith('heat-set-insert'))
  for (const style of ['opposed','flanged','short','stepped']) {
    const item = designs.find(p=>p.id===style+'-heat-set-insert')
    for (const Thread of ['M2','M2.5','M3','M4','M5','M6']) {
      const v = matchingVariant(item,{Thread})
      assert.equal(v.options.Thread, Thread)
      assert.ok(v.edit.names.includes('PilotDiameter'))
    }
  }
})

test('the preview and native motion study agree on travel and reduction', async () => {
  for (const id of ['inline-speed-reducer','right-angle-reducer','t8-screw-drive','t8-two-hole-drive']) {
    const item = part(id)
    for (const v of item.variants) {
      const path = 'catalog/'+item.group+'/'+v.model.slice(5)
      const {assembly} = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      const motion = driveMotion(id,v)
      const [study] = assembly.studies
      const [input] = study.keys
      const link = assembly.links.find(l=>l.a===input.joint)
      assert.ok(assembly.joints.some(j=>j.id===link.b),path)
      assert.equal(input.points[1][1],2*Math.PI)
      if (id.startsWith('t8-')) {
        const lead = parseFloat(v.specs['Axial pitch'])*Number(v.specs.Starts)
        assert.equal(lead,parseFloat(v.specs['Lead per turn']))
        assert.equal(motion['Lead screw'].spin,-1)
        assert.equal(motion['Travel nut'].axial,link.ratio)
        assert.ok(Math.abs(link.ratio*2*Math.PI-lead)<1e-9)
        assert.equal(input.points.at(-1)[1],0)
      } else {
        assert.equal(link.ratio,id==='inline-speed-reducer' ? motion.Carrier.spin : motion.Driven.spin)
      }
    }
  }
})

test('native chain indexing drives both sprockets and every individual link', async () => {
  for (const id of ['roller-chain-drive','duplex-chain-drive']) {
    const item = part(id)
    for (const v of item.variants) {
      const path = 'catalog/'+item.group+'/'+v.model.slice(5)
      const doc = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      assert.ok(v.edit.names.includes('LinkAdvance'),path)
      assert.equal(doc.params.find(p=>p.name==='LinkAdvance').expr,'0')
      const [input,output,...links] = doc.assembly.joints
      assert.match(input.exprs.angle,/Steps/)
      assert.match(output.exprs.angle,/Steps/)
      assert.equal(links.length,Number(v.options.Links)*(id==='duplex-chain-drive' ? 1.5 : 1))
      for (const link of links) {
        for (const property of ['offset_x','offset_y','angle']) assert.match(link.exprs[property],/Steps/,path)
      }
    }
  }
})

test('native component files open at the chosen preset with their editable dimensions', async () => {
  for (const [id,control] of Object.entries({
    'heat-set-insert':'PilotDiameter','universal-joint':'JointAngle','linear-actuator':'Stroke',
    'butt-hinge':'PinDiameter','roller-chain-sprocket':'Teeth','tr-lead-screw':'Pitch',
    'mechanical-face-seal':'SeatLength','swivel-hoist-ring':'Swivel','cross-pin-pinion':'PinDiameter',
    'thumb-screw':'FullThread',
    'link-chain':['FirstSwing','LastSwing'],'s-hook':'ReturnAngle','floor-lock':'PedalAngle',
    'hydraulic-door-closer':'DoorAngle','tool-balancer':['Extension','HookSwivel'],
    'inline-speed-reducer':'InputAngle','right-angle-reducer':'InputAngle',
    't8-screw-drive':['Position','DriveAngle'],'v-slot-carriage':'Position',
    'disc-variator':['DriveAngle','ContactRadius'],'friction-wheel-pair':'DriveAngle',
    'mal-air-cylinder':'Extension','sc-air-cylinder':'Extension',
  })) {
    const item = part(id)
    const rows = new Set()
    for (const v of item.variants) {
      const path = 'catalog/'+item.group+'/'+v.model.slice(5)
      const doc = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      for (const name of [control].flat()) {
        assert.ok(v.edit.names.includes(name) && doc.params.some(p=>p.name===name),path+' '+name)
      }
      assert.equal(doc.configs.rows.length,item.variants.length,path)
      const row = doc.configs.rows.find(r => r.name === doc.configs.active)
      rows.add(row.name)
      const params = Object.fromEntries(doc.params.map(p => [p.name,p.expr]))
      for (const [i,c] of doc.configs.columns.entries()) {
        if (c.param) assert.equal(params[c.param],row.cells[i],path+' '+c.param)
      }
    }
    assert.equal(rows.size,item.variants.length,id)
  }
})
