import { lazy, Suspense, useEffect, useState } from 'react'
import { ArrowUpRight, Check, ChevronDown, ChevronRight, Download, Link2, Network, SlidersHorizontal } from 'lucide-react'
import { CustomForm, supportsCustom, type Design } from './Custom'
import { RobotBuild } from './RobotBuild'
import { Save, Select } from './Browse'
import ParameterGuide from './ParameterGuide'
import ShaftSelector from './ShaftSelector'
import type { Shared } from './App'
import { bearingKeys, describe, driveChoices, driveGroups, driveSizes, driveSpeed, getItem, href, inGroup, isDrive, lineSpeed, matchingVariant, matingParts, mountedField, ref, route, sizes, solidcraft, typeChoices } from './model'
import type { Catalog, EditControls, Part, Result, Values } from './model'

const Viewer = lazy(() => import('./Viewer'))

const typeLabels: Record<string, string> = {
  'axial-fan':'Axial fan', 'radial-blower':'Blower', 'fan-angle-mount':'Bracket',
  'fan-duct-reducer':'Reducer', 'fan-adapter-plate':'Adapter', 'fan-ring-grille':'Ring guard',
  'fan-slat-grille':'Slat guard', 'fan-spacer':'Spacer', 'fan-duct-flange':'Flange', 'fan-gasket':'Gasket',
  'star-knob':'Star', 'ball-knob':'Ball', 'tee-knob':'T-bar', 'wing-knob':'Wing',
  'tapered-grip':'Tapered', 'locking-lever':'Lever', 'dial-knob':'Dial',
  'spoke-handwheel':'Spoked', 'dish-handwheel':'Dished', 'perforated-handwheel':'Perforated', 'single-crank':'Crank',
  'inductive-sensor':'Inductive', 'sensor-angle-bracket':'Bracket', 'block-proximity-sensor':'Block',
  'optical-fork':'Optical fork', 'optical-endstop':'Endstop', 'temperature-cartridge':'Probe',
  'bar-load-cell':'Load cell', 'encoder-disc':'Encoder',
  'rectangular-pcb':'Rectangle', 'circular-pcb':'Round', 'annular-pcb':'Ring', 'corner-pcb':'Corner',
  'slotted-pcb':'Slotted', 'radial-capacitor':'Radial cap', 'film-capacitor':'Film cap', 'smd-chip':'SMD chip',
  'countersunk-rivet':'Flush', 'castellated-nut':'Castle', 'machinist-parallel':'Parallel',
  'rectangular-tube-plug':'Box plug', 'rectangular-reservoir':'Reservoir', 'cylindrical-reservoir':'Drain tank',
  'feedthrough-stud':'Panel stud',
  'nema11-stepper':'NEMA 11', 'nema14-stepper':'NEMA 14', 'nema17-stepper':'NEMA 17', 'nema23-stepper':'NEMA 23',
  'sk-shaft-support':'SK', 'shf-shaft-support':'SHF', 'kp-pillow-block':'KP', 'kfl-flange-unit':'KFL',
  'round-tube':'Round', 'square-tube':'Square', 'rectangular-tube':'Rectangular', 'aluminum-angle':'Angle',
  'u-channel':'Channel', 'flat-bar':'Flat bar', 'din-rail':'DIN rail',
  'rubber-foot':'Screw-on', 'adhesive-foot':'Adhesive', 'stud-vibration-mount':'Stud–stud', 'socket-vibration-mount':'Stud–socket',
  'through-hole-led':'LED', 'led-panel-clip':'LED clip', 'panel-dc-jack':'DC jack', 'panel-push-button':'Push button',
  'panel-grommet':'Grommet', 'cable-p-clip':'P-clip', 'adhesive-tie-mount':'Stick-on', 'saddle-tie-mount':'Tie saddle',
  'opposed-heat-set-insert':'Opposed', 'short-heat-set-insert':'Short',
  'stepped-heat-set-insert':'Stepped', 'flanged-heat-set-insert':'Heat-set flange',
  't8-lead-screw':'T8 screw', 't8-flange-nut':'4-hole nut', 't8-screw-drive':'4-hole drive',
  't8-two-hole-nut':'2-hole nut', 't8-two-hole-drive':'2-hole drive',
  'geneva-drive':'Geneva', 'cam-follower':'Cam', 'slider-crank':'Crank', 'ratchet-drive':'Ratchet',
  'v-slot-carriage':'Carriage', 'v-slot-wheel':'V-wheel', 'friction-wheel-pair':'Parallel', 'disc-variator':'Disc',
  'mal-air-cylinder':'Round', 'sc-air-cylinder':'Tie rods',
  'straight-push-fitting':'Straight','elbow-push-fitting':'Elbow','bowden-push-fitting':'Bowden','pneumatic-tube':'Tube',
  'eccentric-spacer':'Eccentric','hammer-nut':'Drop-in','profile-gusset':'Gusset',
  'spindle-clamp':'Spindle','stepper-bracket':'Stepper',
  'brass-nozzle':'Nozzle','heater-block':'Block','heat-break':'Heat break','hotend-heatsink':'Heat sink','ptfe-guide':'PTFE',
  'cross-pin-pinion':'Cross pin', 'jaw-coupling':'Jaw', 'universal-joint':'Cardan',
  'barrel-spring':'Barrel', 'hourglass-spring':'Hourglass', 'crescent-ring':'Crescent',
  'heat-set-insert':'Heat-set', 'press-in-insert':'Press-in', 'helical-thread-insert':'Helical',
  'flanged-threaded-insert':'Flanged', 'male-female-standoff':'Male–female',
  'roller-chain-sprocket':'Sprocket', 'chain-connecting-link':'Link', 'chain-pitch-gauge':'Pitch gauge',
  'chain-tensioner':'Tensioner', 'timing-pulley':'Timing', 'round-belt-pulley':'Round',
  'flat-belt-pulley':'Flat', 'v-groove-pulley':'V-groove', 'belt-deflection-gauge':'Deflection',
  'belt-profile-gauge':'Profile gauge', 'linear-bearing-block':'Bearing block',
  'linear-actuator':'Actuator', 'shock-absorber':'Damper', 'rod-end':'Rod end', 'linear-shaft':'Guide shaft',
  'two-piece-shaft-collar':'Split collar', 'flanged-shaft-collar':'Flange collar',
  'stepped-shaft':'Stepped shaft', 'parallel-key-stock':'Key stock', 'acme-lead-screw':'Acme screw',
  'acme-flange-nut':'Acme nut', 'tr-lead-screw':'Tr screw', 'tr-flange-nut':'Tr nut',
  'inline-speed-reducer':'Inline', 'right-angle-reducer':'Right-angle',
  'flange-gasket':'Flange', 'cover-gasket':'Cover', 'epdm-o-ring':'EPDM ring',
  'o-ring':'Nitrile ring', 'copper-sealing-washer':'Copper',
  'shoulder-screw': 'Shoulder',
  'external-circlip': 'Shaft · 471', 'internal-circlip': 'Bore · 472',
  'e-clip': 'E · DIN', 'jis-e-clip': 'E · JIS',
  'shaft-wire-ring': 'Wire · shaft', 'bore-wire-ring': 'Wire · bore',
  'compression-spring': 'Compression', 'extension-spring': 'Extension', 'torsion-spring': 'Torsion',
  'double-torsion-spring': 'Double', 'hooked-double-torsion-spring': 'Double · eyes',
  'bent-leg-torsion-spring': 'Bent legs', 'hook-end-torsion-spring': 'Hook ends',
  'hooked-spiral-spring': 'Spiral · hook',
  'conical-spring': 'Conical', 'spiral-spring': 'Spiral', 'disc-spring': 'Disc',
  'leaf-spring': 'Leaf', 'curved-spring-washer': 'Curved washer',
  'two-pinion-differential': '2 pinions', 'four-pinion-differential': '4 pinions',
  'split-clamp-coupling': 'Split clamp', 'slit-beam-coupling': 'Slit beam',
  'oldham-coupling': 'Oldham', 'rigid-coupling': 'Rigid',
  'shaft-reducing-sleeve': 'Reducer', 'flange-hub-adapter': 'Flange hub', 'shaft-extension-adapter': 'Extension',
  'miniature-linear-guide': 'MGN rail', 'supported-round-guide': 'Supported shaft',
  'twin-rod-slide': 'Twin rods', 'dovetail-slide': 'Dovetail',
  'ball-bearing': 'Open ball', 'miniature-ball-bearing': 'Miniature', 'thin-section-bearing': 'Thin section',
  'shielded-ball-bearing': 'Shielded', 'sealed-ball-bearing': 'Sealed', 'angular-contact-bearing': 'Angular contact',
  'self-aligning-ball-bearing': 'Self-aligning', 'cylindrical-roller-bearing': 'Cylindrical',
  'tapered-roller-bearing': 'Tapered', 'drawn-cup-needle-bearing': 'Needle',
  'thrust-ball-bearing': 'Ball thrust', 'needle-thrust-bearing': 'Needle thrust',
  'spherical-plain-bearing': 'Spherical plain', 'linear-ball-bearing': 'Linear',
  'flanged-ball-bearing': 'Flanged ball', 'flanged-linear-bearing': 'Linear flange',
  'two-bolt-flange-bearing': '2-bolt flange',
  'internal-gear': 'Internal ring', 'gear-rack': 'Rack', 'bevel-gear': 'Bevel',
  'spur-gear-pair': 'Spur', 'helical-gear-pair': 'Helical', 'herringbone-gear-pair': 'Herringbone',
  'bevel-gear-pair': 'Bevel', 'spiral-bevel-gear-pair': 'Spiral bevel', 'hypoid-gear-pair': 'Hypoid',
  'miter-gear-pair': 'Miter', 'planetary-gear-set': 'Planetary', 'worm-gear-drive': 'Worm',
  'internal-gear-pair': 'Internal', 'compound-gear-train': 'Compound',
  'v-belt-drive': 'V-belt', 'flat-belt-drive': 'Flat belt', 'timing-belt-drive': 'Timing belt',
  'roller-chain-drive': 'Roller chain', 'duplex-chain-drive': 'Duplex chain',
}

function TypeButtons({item, parts, select}: {item: Part, parts: Part[], select: (part: Part) => void}) {
  const heads = !!item.head || item.group === 'fastening/screws'
  const label = item.family === 'spring' ? 'Spring type' : item.family === 'retaining-ring' ? 'Ring type' :
    item.family === 'shaft' ? 'Shaft type' : item.family === 'set-screw' ? 'Point type' : heads ? 'Head type' :
    item.family === 'bearing' ? 'Bearing type' : isDrive(item) ? 'Drive type' :
    item.group === 'motion/gears' ? 'Gear type' : 'Part type'
  const byStandard = ['nut','washer','pin','retaining-ring'].includes(item.family || '')
  const showLabel = heads || item.family === 'shaft' || (label === 'Part type' && !byStandard)
  return <div className={'field type-picker' + (showLabel ? '' : ' below-menu')}>
    {showLabel && label}
    <div className={heads ? 'heads' + (item.family === 'plastic-screw' ? ' plastic-heads' : '') : 'type-tiles'}
      role="group" aria-label={label + ' thumbnails'}>
      {parts.map(p => <button key={p.id} title={[p.name, p.standard].filter(Boolean).join(' · ')}
        aria-label={p.head || (byStandard ? p.standard + ' · ' + p.name : p.name)}
        aria-pressed={p.id === item.id} onClick={() => select(p)}>
        <img src={p.image} alt=""/>
        <span>{p.head || typeLabels[p.id] || ((byStandard || p.family==='extrusion') && p.standard !== 'Metric' ? p.standard : p.name)}</span>
      </button>)}
    </div>
  </div>
}

function Specs({values}: {values: Values}) {
  return <dl>{Object.entries(values).map(([key,value]) => <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}</dl>
}

function NativeControls({edit}: {edit?: EditControls}) {
  if (!edit?.names.length) return null
  const {names,rows,ratios,thread} = edit
  return <div className="native-controls">
    <strong><SlidersHorizontal/>Edit in SolidCraft</strong>
    {rows > 1 && <div>Choose a starting size in <b>Config Table</b> ({rows} options).</div>}
    <div>Open <b>Parameters</b> to change {names.map((name,i) =>
      <span key={name}>{i > 0 && ', '}<code>{name}</code></span>)}.</div>
    {thread && <div>Set <code>FullThread</code> to <b>1</b> for the full shank or <b>0</b> to use <code>ThreadLength</code> in mm.</div>}
    {ratios && <div>Ratio presets {ratios.length > 6 ?
      ratios[0] + ':1 to ' + ratios.at(-1) + ':1 (' + ratios.length + ' choices)' :
      ratios.map(n => n + ':1').join(' · ')}</div>}
  </div>
}

function DriveSpeed({variant, rpm, setRpm}: Pick<Result,'variant'> & {rpm: string, setRpm: (rpm: string) => void}) {
  const {options, specs, seat} = variant
  const ratio = options.Ratio || specs.Ratio
  const output = rpm ? driveSpeed(variant, Number(rpm)) : null
  const linear = rpm ? lineSpeed(variant, Number(rpm)) : null
  const spacing = specs['Center distance'] || seat['Center distance']
  return <div className="speed">
    {specs['Target ratio'] && specs['Target ratio'] !== ratio && <div className="row target"><span>Target ratio</span><strong>{specs['Target ratio']}</strong></div>}
    <div className="row"><strong>{ratio ? specs['Target ratio'] ? 'Actual ratio' : 'Speed ratio' : 'Travel per turn'}</strong>
      <strong>{ratio || specs['Travel per turn']}</strong>
    </div>
    {specs['Planet teeth'] && <div className="row computed"><span>Sun / planet / ring teeth</span>
      <strong>{options['Sun teeth']} / {specs['Planet teeth']} / {specs['Ring teeth']}</strong></div>}
    <div className="speed-fields">
      <label className="field">Input (rpm)
        <input type="number" min="0" step="any" inputMode="decimal" value={rpm} placeholder="rpm"
          aria-invalid={!!rpm && output === null} onChange={e => setRpm(e.target.value)}/>
      </label>
      <div className="field">{ratio ? 'Output speed' : 'Rack speed'}
        <output aria-label="Calculated speed">{output === null ? '—' :
          output.toLocaleString('en-US', {maximumFractionDigits: 3}) + (ratio ? ' rpm' : ' mm/s')}</output>
      </div>
    </div>
    {linear !== null && <div className="row computed"><span>{options.Links ? 'Chain speed' : 'Belt speed'}</span>
      <strong>{linear.toLocaleString('en-US',{maximumSignificantDigits:4})} m/s</strong></div>}
    {spacing && <div className="row computed"><span>Center distance</span><strong>{parseFloat(spacing).toLocaleString('en-US',{maximumFractionDigits:3})} mm</strong></div>}
    {specs['Shaft offset'] && <div className="row computed"><span>Shaft offset</span><strong>{parseFloat(specs['Shaft offset']).toFixed(3)} mm</strong></div>}
  </div>
}

function Tree({item,items,dimensions}: {item: Part,items: Part[],dimensions: Values}) {
  return <ul>{item.bom?.map(row => {
    const child = getItem(items, row.item)!
    const chosen = child.variants.find(v=>v.id===row.variant) ?? matchingVariant(child, dimensions)
    return <li key={row.code}>
      <a href={href(route(child,chosen))}>
        <img src={child.image} alt=""/>
        <span><code>{row.code}</code><strong>{child.name}</strong></span>
        <small>{row.quantity} × {child.source}</small><ChevronRight/>
      </a>
      {child.bom && <Tree item={child} items={items} dimensions={{...dimensions,...chosen.options,...chosen.specs}}/>}
    </li>
  })}</ul>
}

function Related({data, item, variant, mates}: Result & {data: Catalog, mates: Result[]}) {
  const thread = variant.options.Thread || variant.options['Screw size']
  const parts = data.items.filter(p => p.id !== item.id && (thread ?
    p.variants.some(v => (v.options.Thread || v.options['Screw size']) === thread)
    : mates.some(m => m.item === p) || p.group === item.group || p.bom?.some(row => row.item === item.id)))
  if (!parts.length) return null
  return <section className="related"><h2>{thread ? 'More parts for ' + thread : 'Related parts'}</h2>
    <div className="subgroups">{parts.map(p => {
      const choice = mates.find(m => m.item === p)?.variant ??
        matchingVariant(p, {...variant.options, Thread:thread, 'Screw size':thread})
      return <a key={p.id} href={href(route(p,choice))}><img src={p.image} alt=""/>{p.name}</a>
    })}</div>
  </section>
}

export default function Details({data, item, variant, kit, inside = false, change, saved, toggleSave, params, design}: Shared & Result & {design:Design}) {
  const [copied, setCopied] = useState(false)
  const [copyFail, setCopyFail] = useState(false)
  const [rpm, setRpm] = useState('60')
  const [dirty,setDirty] = useState(false)
  const custom = !!design.code || (params.mode === 'custom' && supportsCustom(item))
  const ready = !custom || (!!design.variant && !dirty)
  const formKey = item.id+'/'+params.size+'/'+params.mode
  useEffect(()=>{ setDirty(false); setCopied(false); setCopyFail(false) },[formKey])
  const plastic = item.family === 'plastic-screw'
  const coupon = plastic && getItem(data.items,'pilot-test-strip')
  const family = typeChoices(data.items, item)
  const mates = custom ? [] : matingParts(data.items, item, variant)
  const bearing = item.family === 'bearing'
  const spring = item.family === 'spring'
  const bearingSize = bearing ? Object.fromEntries(bearingKeys.map(key => [key,variant.specs[key]])) : {}
  const drive = isDrive(item)
  const interactive = !!(item.operation || item.robotAxes) && item.source === 'Assembly'
  const gear = item.group === 'motion/gears'
  const settings = driveChoices(item, variant)
  const edit = kit ? variant.kitEdit : variant.edit
  const model = inside ? variant.insideModel! : kit ? variant.kitModel! : variant.model
  const [localEditor,setLocalEditor] = useState(false)
  useEffect(() => {
    if (!['127.0.0.1','localhost','[::1]'].includes(location.hostname)) return
    fetch('/solidcraft/build.json').then(r => r.ok && r.json()).then(data => {
      if (data?.version && Array.isArray(data.files)) setLocalEditor(true)
    }).catch(()=>{})
  },[variant.id])
  const origin = import.meta.env.SOLIDPARTS_ORIGIN
  const onPages = location.hostname === new URL(origin).hostname
  const published = !custom && (onPages || (!inside && variant.published && location.protocol === 'http:'))
  const editor = published ? solidcraft(model,false,origin) : solidcraft(model,localEditor)
  const purchasedUnit = item.operation && item.bom?.length===1 ? getItem(data.items,item.bom[0].item)?.standard : null
  const standard = custom && variant.specs['Helix angle'] ?
    item.standard.replace(/\d+°/,variant.specs['Helix angle']) : variant.specs.Standard || item.standard
  const filename = item.id + '-' + variant.id + (variant.mount ? '-' + variant.mount : '') + (inside ? '-inside' : '')
  const choose = (result: Result) => {
    change(route(result.item, result.variant, kit), true)
    setCopied(false)
  }
  function selectPart(next: Part) {
    const preferred = bearing ? bearingSize :
      drive && variant.specs.Ratio ? {...settings, Ratio:variant.specs.Ratio} : settings
    const selected = matchingVariant(next, preferred)
    if (custom && supportsCustom(next)) change({...route(next,selected),mode:'custom'},true)
    else choose({item:next, variant:selected})
  }
  async function copyLink() {
    try {
      await navigator.clipboard.writeText(location.href)
      setCopied(true)
      setTimeout(() => setCopied(false), 1800)
    } catch { setCopyFail(true) }
  }
  const crumbs = data.groups.filter(g => inGroup(item, g.id))
  return <div className="detail">
    <div className="crumbs"><a href="#">All parts</a>
      {crumbs.map(g => <span key={g.id}><ChevronRight/><a href={href({group:g.id})}>{g.name}</a></span>)}
      <ChevronRight/>{item.name}
    </div>
    <div className="title-row">
      <div><h1>{item.name}</h1><div className="meta">{ready && item.standard && <span>{purchasedUnit || standard}</span>}<span>{custom ? 'Custom configuration' : item.source}</span>{ready && <span>{item.operation ? variant.specs['Moving axes']+' moving '+(item.operation.axes.length===1 ? 'axis' : 'axes') : describe(variant) || 'Native model'}</span>}</div></div>
      {ready && <div className="tools">
        <button className="button subtle" onClick={copyLink}>{copied ? <Check/> : <Link2/>}{copied ? 'Copied' : 'Copy link'}</button>
        <Save saved={saved.includes(ref(item,variant,kit,inside))} name={item.name} toggle={() => toggleSave({item, variant, kit, inside})}/>
      </div>}
    </div>
    {copyFail && ready && <input className="copy-fallback" readOnly value={location.href} onFocus={e => e.target.select()} aria-label="Configuration link"/>}
    <div className="detail-grid">
      {ready ? <Suspense fallback={<div className="viewer"><img src={item.image} alt={item.name}/></div>}>
        <Viewer item={item} variant={variant} parts={data.items} inside={inside} toggleInside={()=>{
          change({...params,inside:inside ? '' : 'yes'},true)
          setCopied(false)
        }}/>
      </Suspense> : <div className="viewer custom-reference" aria-busy={design.busy}>
        <img src={item.image} alt={item.name+' reference'}/>
        <span className="model-label">Reference model</span>
        <span className="viewer-tip" role="status">{design.busy ? 'Generating native geometry and 3D preview…' : 'Generate a model to see your dimensions.'}</span>
      </div>}
      <section className="configure panel">
        <div className="row"><h2>Configuration</h2><button className="text-action" onClick={() => { setRpm('60'); change(route(item),true) }}>Reset</button></div>
        {params.size?.startsWith('v1_') && !supportsCustom(item) &&
          <div role="status" className="custom-note">This link contains local dimensions. Showing the catalog starting size. Set your dimensions in SolidCraft after opening the file.</div>}
        {supportsCustom(item) && <div className="config-switch" aria-label="Configuration mode" role="group">
          <button aria-pressed={!custom} onClick={()=>change(route(item,matchingVariant(item,settings),kit),true)}>Catalog</button>
          <button aria-pressed={custom} onClick={()=>{ if (!custom) change({...route(item,variant,kit),mode:'custom'},true) }}><SlidersHorizontal/>Custom</button>
        </div>}
        {drive && <label className="field">Drive type
          <span className="select-box">
            <select value={item.name} onChange={e => selectPart(family.find(p => p.name === e.target.value)!)}>
              {data.groups.filter(g => driveGroups.includes(g.id)).map(g =>
                <optgroup key={g.id} label={g.name}>
                  {family.filter(p => p.group === g.id).map(p => <option key={p.id}>{p.name}</option>)}
                </optgroup>)}
            </select>
            <ChevronDown/>
          </span>
        </label>}
        {family.length > 1 && (!custom || gear || drive) && <>
          {(bearing || gear || spring) && <Select label={bearing ? 'Bearing type' : spring ? 'Spring type' : 'Gear type'} choices={family.map(p => p.name)} value={item.name}
            onSelect={name => selectPart(family.find(p => p.name === name)!)}/>}
          {item.group.startsWith('fastening/') && item.family && !plastic &&
            new Set(family.map(p => p.standard)).size === family.length && <label className="field">Standard
            <span className="select-box">
              <select value={item.standard} onChange={e => selectPart(family.find(p => p.standard === e.target.value)!)}>
                {family.map(p => <option key={p.id} value={p.standard}>
                  {p.standard} · {p.name}
                </option>)}
              </select><ChevronDown/>
            </span>
          </label>}
          {interactive ? <details key={item.id} className="matches">
            <summary>Other mechanisms in this group ({family.length})</summary>
            <TypeButtons item={item} parts={family} select={selectPart}/>
          </details> : <TypeButtons item={item} parts={family} select={selectPart}/>}
        </>}
        {bearing && <div className="dimension-fields bearing-fields">
          {bearingKeys.map((key,i) => {
            const choices = sizes(item.variants.filter(v => bearingKeys.slice(0,i).every(k => v.specs[k] === variant.specs[k]))
              .map(v => v.specs[key]))
            return <Select key={key} label={key} value={variant.specs[key]} choices={choices} onSelect={value =>
              choose({item,variant:matchingVariant(item,{...bearingSize,[key]:value})})}/>
          })}
        </div>}
        {custom ? <CustomForm key={formKey} item={item} base={variant} design={design} edit={setDirty}
          build={(part,size)=>change({part,size,kit:item.family==='screw' && params.kit==='yes'?'yes':''},true)}/> :
        <div className="dimension-fields">
          {Object.entries(settings).map(([key,value],i) => {
            if (item.family === 'stepper' && key === 'Motor') return null
            const choices = drive ? driveSizes(item, variant, key) :
              spring || item.family === 'stepper' || item.group === 'motion/shaft-supports' ||
                item.group === 'mechanisms/handwheels' || item.group === 'cnc/sensors' || item.id === 'dial-knob' ?
                sizes(item.variants.map(v => v.options[key])) :
              sizes(item.variants.filter(v => Object.keys(variant.options).slice(0,i)
                .every(k => v.options[k] === variant.options[k])).map(v => v.options[key]))
            const label = key === mountedField(variant) ? 'Catalog ' + key.toLowerCase() :
              key === 'Diameter' && item.id === 'hex-shaft' ? 'Across flats' : key
            return <Select key={key} label={label} value={value} choices={choices} onSelect={setting => choose({
              item, variant:matchingVariant(item, {...settings,[key]:setting}, key)
            })}/>
          })}
        </div>}
        {item.id === 'through-hole-led' && !mates.length &&
          <p className="hint">Choose 25 mm leads to reach beyond the panel clip.</p>}
        {mates.length > 3 ? <details className="matches">
          <summary>Matching parts ({mates.length})</summary>
          {mates.map(({item:other,variant:size}) => <a key={other.id} className="text-action" href={href(route(other,size))}>
            <img src={other.image} alt=""/>{other.name}<ArrowUpRight/>
          </a>)}
        </details> : mates.map(({item:other,variant:size}) => <a key={other.id} className="text-action" href={href(route(other,size))}>
          Matching {other.name.replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase())} <ArrowUpRight/>
        </a>)}
        {!custom && variant.shafts && <>
          <ShaftSelector item={item} items={data.items} variant={variant} value={variant.mount || ''}
            onChange={mount => change({...route(item,variant), mount},true)}/>
          {params.mount && !variant.mount && <p className="hint" role="status">This shaft option is unavailable for this size. The catalog bore is selected.</p>}
        </>}
        {ready && <>
        {item.family === 'retaining-ring' && <div className="pilot-fit" aria-live="polite">
          <div className="row"><strong>Groove Ø × width</strong><strong>{variant.seat['Groove diameter']} × {variant.seat['Groove width']}</strong></div>
          <span>{variant.seat['Shaft range'] ? 'For shaft Ø' + variant.seat['Shaft range'] + ' · ' : ''}
            {variant.seat['Groove radius'] ? 'Wire Ø' : 'Thickness '}{variant.specs.Thickness}</span>
        </div>}
        {spring && <p className="hint">Choosing a dimension selects a matching preset. Open Parameters in SolidCraft to edit individual dimensions.</p>}
        {drive && <DriveSpeed variant={variant} rpm={rpm} setRpm={setRpm}/>}
        {item.group === 'motion/gears' && <div className="pitch row">
          {variant.specs['Pitch diameter'] ?
            <><span>Pitch diameter</span><strong>{variant.specs['Pitch diameter']}</strong></> :
            <><span>Tooth pitch</span><strong>{variant.specs['Tooth pitch']}</strong></>}
        </div>}
        {coupon && <div className="pilot-fit">
          <div className="row"><strong>Trial pilot holes</strong>
            <strong>{variant.seat['Trial pilot']} – {variant.seat['Larger trial']}</strong>
          </div>
          <span>Check the fit in your print material before cutting the final hole.</span>
          <a className="text-action" href={href(route(coupon, matchingVariant(coupon,variant.options)))}>
            Test strip for Ø{variant.options.Diameter} screws <ChevronRight/>
          </a>
        </div>}
        {interactive && <div className="cycle-summary">
          {item.machine && <div className="machine-summary">
            <strong>{item.machine.application}</strong>
            <p>{item.machine.area}</p>
            <p>{item.machine.drive}</p>
            {item.machine.views?.Brake ?
              <p>Choose <b>Full assembly → Brake</b> to adjust preload. <b>Threading</b> pauses the feed and opens the pads. Choose <b>Wire path</b> to trace the wire through both heads. Measure actual tension on the machine.</p> :
              <p>Choose a subsystem from <b>Full assembly</b> to follow its motion. {variant.insideModel && <><b>Inside</b> hides covers in the preview and the .sc file.</>}</p>}
            <button type="button" className="text-action" onClick={()=>document.getElementById('build-list')?.scrollIntoView()}>Build steps & parts list ↓</button>
          </div>}
          <strong>{item.robotAxes ? 'Coordinated cycle' : 'Operating cycle'}</strong>
          <p>{item.application}</p>
          {item.operation ? <p>Drag a moving part in SolidCraft or use <b>Assemble → Drive Joints</b>. Try <b>{item.operation.axes.find(a=>!a.driver)?.name}</b> first.</p> :
          <p>{variant.specs['Rotary axes']} rotary axes · {variant.specs['Frame sequence']}</p>}
        </div>}
        {variant.kitModel && <label className="kit">
          <input type="checkbox" checked={kit} onChange={e => change(route(item, variant, e.target.checked),true)}/> {plastic ? 'Include pilot tool' : 'Include seat tool'}
        </label>}
        {variant.insideModel && <label className="kit">
          <input type="checkbox" checked={inside} onChange={e=>{
            change({...params,inside:e.target.checked ? 'yes' : ''},true)
            setCopied(false)
          }}/> Hide covers in preview and .sc file
        </label>}
        {kit && <p className="hint">{plastic ?
          'Set Grip to the cover thickness, then edit PilotDiameter. Reveal CUT TOOL - Pilot hole and subtract it from the boss.' :
          'The cutting body is hidden in the .sc file. Reveal it in SolidCraft to cut the host part.'}</p>}
        <div className="downloads">
          <a className="button primary" href={model} download={filename + (kit ? '-with-seat' : '') + '.sc'}><Download/>Download .sc</a>
          {editor ? <a className="button subtle" target="_blank" rel="noreferrer" href={editor}>Open in SolidCraft <ArrowUpRight/></a> :
            <><button className="button subtle" disabled>Open in SolidCraft <ArrowUpRight/></button>
              <div className="custom-note">Local model · To open directly, start the local editor. You can also download the file and use File → Open.</div></>}
        </div>
        {item.operation ? <div className="native-controls">
          <strong><SlidersHorizontal/>Edit in SolidCraft</strong>
          {item.machine?.views?.Brake && <div>In <b>Parameters → Named</b>, set <code>BrakeTurns</code> from 0 to 5. Each turn advances the spring seat 0.8 mm. Stop the feed and set <code>Threading = 1</code> to open the pads. Set it back to <code>0</code> before feeding. Preview settings are local. Enter the same values in the downloaded file.</div>}
          {item.operation.flex?.length ?
            <div>Set <code>Cycle</code> to 0–100 to update the belt spans and wire angle at each pose. For free dragging, open the <b>Inside</b> file with <code>Cycle = −1</code>. That file hides the flexible spans because they update only with Cycle.</div> :
            <div>Keep <code>Cycle = −1</code> for manual movement or play <b>Operating cycle</b>. Set it to 0–100 to hold a pose. See the drive map below.</div>}
        </div> : <NativeControls edit={edit}/>}
        </>}
      </section>
    </div>
    {ready && !custom && !interactive && item.bom && <section className="panel tree">
      <h2><Network/> Project tree</h2>
      <div className="tree-root"><code>{item.standard}</code> {item.name}</div>
      <Tree item={item} items={data.items} dimensions={{...variant.options,...variant.specs}}/>
    </section>}
    {ready && <div className="detail-grid lower">
      <section className="panel">
        <h2>About this {item.source === 'Assembly' ? 'assembly' : 'part'}</h2>
        <p>{item.description}</p>
        {!interactive && item.application && <p>{item.application}</p>}
        {item.principle && <p>{item.principle}</p>}
        {edit && <ParameterGuide item={item} edit={edit} variant={variant}/>}
        {!!Object.keys(variant.seat).length && <>
          <h3>Mounting & fit</h3><Specs values={variant.seat}/>
          {variant.seatModel && <a className="button subtle seat" href={variant.seatModel} download={filename + '-seat.sc'}><Download/>{plastic ? 'Pilot tool .sc' : 'Seat tool .sc'}</a>}
        </>}
      </section>
      <section className="panel">
        <h2>Specifications</h2><Specs values={item.id === 'hex-shaft' ?
          {'Across flats':variant.options.Diameter, Length:variant.options.Length, ...variant.specs} :
          {...item.order && {'Order reference':item.order},...variant.options,...variant.specs}}/>
        {item.quote && <p className="hint">Request a quotation and an interface drawing from the supplier. This model reserves installation space.</p>}
        <p className="hint">Nominal geometry for CAD layouts. Verify tolerances and fit before manufacture.</p>
      </section>
    </div>}
    {ready && interactive && <RobotBuild key={item.id} item={item} items={data.items}/>}
    <Related item={item} variant={variant} data={data} mates={mates}/>
  </div>
}
