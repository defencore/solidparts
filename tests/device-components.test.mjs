import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {test} from 'node:test'
import {strFromU8, unzipSync} from 'fflate'
import {collect} from '../tools/catalog.mjs'
import {createIndex, matchingVariant, matingParts, search, typeChoices} from '../src/model.ts'
import {driveMotion} from '../src/drive.ts'

const {catalog} = await collect()
const {items} = catalog
const part = id => items.find(p => p.id === id)

test('the equipment catalog counts distinct designs and keeps each selected size editable', async () => {
  assert.ok(new Set(items.map(p => p.name)).size >= 500)
  const groups = new Set([
    'cnc/sensors','cnc/locating','cnc/drill-jigs','cnc/workholding','cnc/tooling',
    'enclosures/joining-plates','enclosures/ventilation','enclosures/end-caps','enclosures/frame-brackets','enclosures/fan-mounts',
    'mechanisms/controls','mechanisms/handwheels','fastening/rivets','fastening/board-hardware',
    'fastening/specialty-washers','fastening/specialty-nuts',
  ])
  const equipment = items.filter(p => groups.has(p.group) || /^(electronics|fluid|wiring)\//.test(p.group))
  assert.ok(equipment.length >= 192)
  for (const p of equipment) {
    assert.ok(p.principle && p.application && p.variants.length >= 3, p.id)
    for (const v of p.variants) {
      const path = 'catalog/'+p.group+'/'+v.model.slice(5)
      const {configs,assembly} = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      assert.ok(v.edit.names.length >= 2,path)
      assert.equal(configs.rows.length,p.variants.length,path)
      assert.equal(configs.active,Object.values(v.options).join(' × '),path)
      if (p.id === 'axial-fan' || p.id === 'radial-blower') {
        const study = assembly.studies.find(s => s.name === 'One impeller turn')
        assert.equal(study.keys[0].points.at(-1)[1],2*Math.PI)
        assert.ok(assembly.joints.some(j => j.id === study.keys[0].joint))
        assert.ok(v.edit.names.includes('ShaftAngle'))
      }
    }
  }
})

test('equipment queries select the right configuration, including leading zeros in package codes', () => {
  const index = createIndex(catalog)
  for (const [q,id,options] of [
    ['вентилятор 80×80×15','axial-fan',{'Fan size':'80 mm',Depth:'15 mm'}],
    ['blower 5015','radial-blower',{Width:'50 mm',Depth:'15 mm'}],
    ['fan 4010','axial-fan',{'Fan size':'40 mm',Depth:'10 mm'}],
    ['PCB 85x56','rectangular-pcb',{Length:'85 mm',Width:'56 mm'}],
    ['індуктивний датчик M18','inductive-sensor',{Diameter:'18 mm'}],
    ['кабельний ввід М16','metric-cable-gland',{Nominal:'16 mm'}],
    ...part('smd-chip').variants.map(v => ['SMD '+v.options.Package,'smd-chip',v.options]),
  ]) {
    const [result] = search(index,{q})
    assert.equal(result?.item.id,id,q)
    for (const [key,value] of Object.entries(options)) assert.equal(result.variant.options[key],value,q)
  }
  assert.equal(search(index,{q:'вентилятор 80×60×25'}).length,0)
  for (const [key,value,id] of [['fan','92 mm','axial-fan'],['tube','16 mm','socket-tee'],
    ['hose','8 mm','barbed-tee'],['package','0603','smd-chip']]) {
    assert.ok(search(index,{[key]:value}).some(r=>r.item.id===id),key)
  }
})

test('equipment links require a complete matching interface', () => {
  for (const [source,target,fields] of [
    ...['fan-ring-grille','fan-angle-mount','fan-gasket','fan-spacer','fan-duct-flange',
      'fan-slat-grille','fan-duct-reducer','fan-adapter-plate'].map(id => [id,'axial-fan',['Fan size','Hole pitch','Hole diameter']]),
    ['reservoir-lid','rectangular-reservoir',['Length','Width','Length pitch','Width pitch','Mounting hole']],
    ['sensor-angle-bracket','inductive-sensor',['Panel hole']],
    ['gland-locknut','metric-cable-gland',['Nominal']],
    ['duct-end-cap','slotted-wiring-duct',['Width','Height']],
    ['pin-header','socket-header',['Pitch']],
    ['angled-pin-header','socket-header',['Pitch']],
  ]) {
    for (const v of part(source).variants) {
      const match = matingParts(items,part(source),v).find(m=>m.item.id===target)
      assert.ok(match,source+'/'+v.id)
      for (const key of fields) {
        const size = v.options[key] || v.seat[key]
        assert.ok(size,key)
        assert.equal(match.variant.options[key] || match.variant.seat[key],size,source+'/'+key)
      }
      assert.ok(matingParts(items,match.item,match.variant).some(m=>m.item.id===source))
    }
  }
  const fan = part('axial-fan'), v = fan.variants[0]
  assert.equal(matingParts(items,fan,{...v,seat:{...v.seat,'Hole pitch':'70 mm'}}).length,0)
})

test('matching component links preserve mating dimensions in both directions', () => {
  for (const [source, target, fields] of [
    ['grooved-pin','crescent-ring', {Diameter:'Shaft diameter'}],
    ['linear-shaft','linear-bearing-block', {Diameter:'Bore'}],
    ['flat-belt','flat-belt-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt thickness':'Belt thickness'}],
    ['round-belt','round-belt-pulley', {'Pitch diameter':'Pitch diameter','Cord diameter':'Cord diameter'}],
    ['v-belt','v-groove-pulley', {'Pitch diameter':'Pitch diameter','Belt width':'Belt width','Belt height':'Belt height'}],
  ]) {
    for (const v of part(source).variants) {
      const [match] = matingParts(items,part(source),v)
      assert.equal(match?.item.id,target,source+'/'+v.id)
      const [back] = matingParts(items,match.item,match.variant)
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

test('each stepper fits its bracket and has a full shaft revolution in its motion study', async () => {
  const bracket = part('stepper-bracket')
  for (const frame of bracket.variants) {
    const [motor] = matingParts(items,bracket,frame)
    assert.equal(motor.item.family,'stepper')
    assert.equal(motor.variant.options.Motor,frame.options.Motor)
    for (const v of motor.item.variants) {
      const [match] = matingParts(items,motor.item,v)
      assert.equal(match.variant,frame)
      assert.equal(v.seat['Hole pitch'],frame.options['Hole pitch'])
      assert.ok(parseFloat(v.seat['Pilot diameter']) < parseFloat(frame.seat['Pilot clearance']))
      assert.ok(parseFloat(v.specs['Frame width'])/2 < parseFloat(frame.seat['Axis height']))
      const path = 'catalog/'+motor.item.group+'/'+v.model.slice(5)
      const {assembly} = JSON.parse(strFromU8(unzipSync(await readFile(path))['document.json']))
      const study = assembly.studies.find(s => s.name === 'One shaft turn')
      assert.equal(study.keys[0].points.at(-1)[1],2*Math.PI)
      assert.ok(assembly.joints.some(j => j.id === study.keys[0].joint))
    }
  }
})

test('supports link to a stock shaft with the correct bore and back to the selected support', () => {
  for (const p of items.filter(p=>p.group==='motion/shaft-supports')) {
    for (const v of p.variants) {
      const [shaft] = matingParts(items,p,v)
      assert.equal(shaft.item.id,v.options.Model.startsWith('K') ? 'round-shaft' : 'linear-shaft')
      assert.equal(shaft.variant.options.Diameter,v.options.Bore)
      const back = matingParts(items,shaft.item,shaft.variant).find(m=>m.item===p)
      assert.equal(back.variant,v)
    }
  }
})

test('panel clips clear the LED leads and tie anchors clear both strap dimensions', () => {
  const clip = part('led-panel-clip')
  const diode = part('through-hole-led')
  for (const v of diode.variants) {
    const tooShort = parseFloat(v.options.Diameter) >= 8 && v.options['Lead length'] === '8 mm'
    assert.equal(matingParts(items,diode,v).length,tooShort ? 0 : 1)
  }
  for (const v of clip.variants) {
    const [led] = matingParts(items,clip,v)
    assert.equal(led.variant.options.Diameter,v.options.Diameter)
    assert.equal(led.variant.seat['Flange diameter'],v.seat['LED flange'])
    assert.ok(parseFloat(led.variant.options['Lead length']) > parseFloat(v.specs['Overall length']))
    assert.equal(matingParts(items,led.item,led.variant)[0].variant,v)
  }
  for (const id of ['adhesive-tie-mount','saddle-tie-mount']) for (const v of part(id).variants) {
    const [strap] = matingParts(items,part(id),v)
    assert.equal(strap.item.id,'cable-tie')
    assert.equal(strap.variant.options.Width,v.seat['Tie width'])
    assert.ok(parseFloat(strap.variant.options.Width) < parseFloat(v.options['Slot width']))
    assert.ok(parseFloat(strap.variant.options.Thickness) < parseFloat(v.seat['Slot height']))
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
  assert.equal(find('кроковий двигун NEMA-17')[0],'nema17-stepper')
  assert.equal(find('DIN 35×7,5')[0],'din-rail')
  assert.equal(find('квадратна труба 20×20×2')[0],'square-tube')
  assert.equal(find('труба 40х20х2')[0],'rectangular-tube')
  assert.equal(find('DC 5.5×2.1')[0],'panel-dc-jack')
  assert.ok(!find('DC 2.1×5.5').length)
  assert.deepEqual(find('LED 8').sort(),['led-panel-clip','through-hole-led'])
  for (const {variant} of search(index,{q:'LED 8'})) assert.equal(variant.options.Diameter,'8 mm')
  assert.equal(search(index,{q:'KP 003'})[0].variant.options.Bore,'17 mm')
  assert.equal(search(index,{q:'SHF-20'})[0].variant.options.Bore,'20 mm')
  assert.equal(search(index,{motor:'NEMA 23',diameter:'10 mm'})[0].variant.options['Body length'],'113 mm')
  assert.equal(search(index,{cutout:'12 mm',q:'кнопка'})[0].variant.specs.Travel,'0.75 mm')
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
  const [drive] = matingParts(items,nut,nut.variants[0])
  assert.equal(drive.item.id,'t8-two-hole-drive')
  assert.equal(matingParts(items,drive.item,drive.variant)[0].item,nut)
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
    'nema11-stepper':'ShaftAngle','nema14-stepper':'ShaftAngle','nema17-stepper':'ShaftAngle','nema23-stepper':'ShaftAngle',
    'kp-pillow-block':'ShaftAngle','kfl-flange-unit':'ShaftAngle','sk-shaft-support':'Bore','shf-shaft-support':'Bore',
    'panel-push-button':['Press','Travel'],'through-hole-led':'LeadLength','led-panel-clip':'PanelHole','panel-dc-jack':'Pin',
    'adhesive-tie-mount':'SlotWidth','saddle-tie-mount':'SlotHeight','cable-p-clip':'Bundle','panel-grommet':'PanelThickness',
    'din-rail':['Pitch','Length'],'flat-bar':'Thickness','round-tube':'Wall','square-tube':'Wall',
    'rectangular-tube':'Wall','aluminum-angle':'Wall','u-channel':'Wall',
    'rubber-foot':'Hole','adhesive-foot':'Adhesive','stud-vibration-mount':'StudLength','socket-vibration-mount':'TapDepth',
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
