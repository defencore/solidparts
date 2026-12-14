import { lazy, Suspense, useState } from 'react'
import { ArrowUpRight, Check, ChevronRight, Download, Link2, Network } from 'lucide-react'
import { Save, Select } from './Browse'
import type { Shared } from './App'
import { describe, driveSpeed, getItem, href, inGroup, matchingVariant, ref, route, sizes, solidcraft } from './model'
import type { Catalog, Part, Result, Values } from './model'

const Viewer = lazy(() => import('./Viewer'))

function Specs({values}: {values: Values}) {
  return <dl>{Object.entries(values).map(([key,value]) => <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}</dl>
}

function DriveSpeed({variant, rpm, setRpm}: Pick<Result,'variant'> & {rpm: string, setRpm: (rpm: string) => void}) {
  const {options, specs} = variant
  const ratio = options.Ratio || specs.Ratio
  const output = rpm ? driveSpeed(variant, Number(rpm)) : null
  return <div className="speed">
    <div className="row"><strong>{ratio ? 'Speed ratio' : 'Travel per turn'}</strong>
      <strong>{ratio || specs['Travel per turn']}</strong>
    </div>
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
  </div>
}

function Tree({item,items,dimensions}: {item: Part,items: Part[],dimensions: Values}) {
  return <ul>{item.bom?.map(row => {
    const child = getItem(items, row.item)!
    const chosen = matchingVariant(child, dimensions)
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

function Related({data, item, variant}: Result & {data: Catalog}) {
  const thread = variant.options.Thread || variant.options['Screw size']
  const parts = data.items.filter(p => p.id !== item.id && (thread ?
    p.variants.some(v => (v.options.Thread || v.options['Screw size']) === thread)
    : p.group === item.group || p.bom?.some(row => row.item === item.id)))
  if (!parts.length) return null
  return <section className="related"><h2>{thread ? 'More parts for ' + thread : 'Related parts'}</h2>
    <div className="subgroups">{parts.map(p => {
      const choice = matchingVariant(p, {...variant.options, Thread:thread, 'Screw size':thread})
      return <a key={p.id} href={href(route(p,choice))}><img src={p.image} alt=""/>{p.name}</a>
    })}</div>
  </section>
}

export default function Details({data, item, variant, kit, change, saved, toggleSave}: Shared & Result) {
  const [copied, setCopied] = useState(false)
  const [copyFail, setCopyFail] = useState(false)
  const [rpm, setRpm] = useState('60')
  const family = item.family && data.items.filter(p => p.family === item.family)
  const drive = item.group === 'motion/gear-drives'
  const gears = drive || item.group === 'motion/gears' ? data.items.filter(p => p.group === item.group) : []
  const model = kit ? variant.kitModel! : variant.model
  const filename = item.id + '-' + variant.id
  const choose = (result: Result) => {
    change(route(result.item, result.variant, kit), true)
    setCopied(false)
  }
  function selectPart(next: Part) {
    choose({item:next, variant:matchingVariant(next, variant.options)})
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
      <div><h1>{item.name}</h1><div className="meta">{item.standard && <span>{item.standard}</span>}<span>{item.source}</span><span>{describe(variant) || 'Native model'}</span></div></div>
      <div className="tools">
        <button className="button subtle" onClick={copyLink}>{copied ? <Check/> : <Link2/>}{copied ? 'Copied' : 'Copy link'}</button>
        <Save saved={saved.includes(ref(item,variant,kit))} name={item.name} toggle={() => toggleSave({item, variant, kit})}/>
      </div>
    </div>
    {copyFail && <input className="copy-fallback" readOnly value={location.href} onFocus={e => e.target.select()} aria-label="Configuration link"/>}
    <div className="detail-grid">
      <Suspense fallback={<div className="viewer"><img src={item.image} alt={item.name}/></div>}>
        <Viewer item={item} variant={variant}/>
      </Suspense>
      <section className="configure panel">
        <div className="row"><h2>Configuration</h2><button className="text-action" onClick={() => { setRpm('60'); change(route(item),true) }}>Reset</button></div>
        {gears.length > 1 && <Select label={drive ? 'Drive type' : 'Gear type'} choices={gears.map(p => p.name)}
          value={item.name} onSelect={name => selectPart(gears.find(p => p.name === name)!)}/>}
        {family && family.length > 1 && <>
          <Select label="Standard" choices={family.map(p => p.standard)} value={item.standard}
            onSelect={value => selectPart(family.find(p => p.standard === value)!)}/>
          <div className="field">Head type
            <div className="heads">{family.map(p => <button key={p.id} title={p.name} aria-pressed={p.id === item.id} onClick={() => selectPart(p)}>
              <img src={p.image} alt=""/><span>{p.head}</span>
            </button>)}</div>
          </div>
        </>}
        <div className="dimension-fields">
          {Object.entries(variant.options).map(([key,value],i) => {
            const choices = sizes(item.variants.filter(v => Object.keys(variant.options).slice(0,i)
              .every(k => v.options[k] === variant.options[k])).map(v => v.options[key]))
            return <Select key={key} label={key} value={value} choices={choices} onSelect={setting => choose({
              item, variant:matchingVariant(item, {...variant.options,[key]:setting}, key)
            })}/>
          })}
        </div>
        {drive && <DriveSpeed variant={variant} rpm={rpm} setRpm={setRpm}/>}
        {item.group === 'motion/gears' && <div className="pitch row">
          {variant.specs['Pitch diameter'] ?
            <><span>Pitch diameter</span><strong>{variant.specs['Pitch diameter']}</strong></> :
            <><span>Tooth pitch</span><strong>{variant.specs['Tooth pitch']}</strong></>}
        </div>}
        {variant.kitModel && <label className="kit">
          <input type="checkbox" checked={kit} onChange={e => change(route(item, variant, e.target.checked),true)}/> Include seat tool
        </label>}
        {kit && <p className="hint">The cutting body is hidden in the .sc file. Reveal it in SolidCraft to cut the host part.</p>}
        <div className="downloads">
          <a className="button primary" href={model} download={filename + (kit ? '-with-seat' : '') + '.sc'}><Download/>Download .sc</a>
          <a className="button subtle" target="_blank" rel="noreferrer" href={solidcraft(model)}>Open in SolidCraft <ArrowUpRight/></a>
        </div>
      </section>
    </div>
    {item.bom && <section className="panel tree">
      <h2><Network/> Project tree</h2>
      <div className="tree-root"><code>{item.standard}</code> {item.name}</div>
      <Tree item={item} items={data.items} dimensions={{...variant.options,...variant.specs}}/>
    </section>}
    <div className="detail-grid lower">
      <section className="panel">
        <h2>About this {item.source === 'Assembly' ? 'assembly' : 'part'}</h2>
        <p>{item.description}</p>
        {item.application && <p>{item.application}</p>}
        {item.principle && <p>{item.principle}</p>}
        {!!Object.keys(variant.seat).length && <>
          <h3>Mounting & fit</h3><Specs values={variant.seat}/>
          {variant.seatModel && <a className="button subtle seat" href={variant.seatModel} download={filename + '-seat.sc'}><Download/>Seat tool .sc</a>}
        </>}
      </section>
      <section className="panel">
        <h2>Specifications</h2><Specs values={{...variant.options,...variant.specs}}/>
        <p className="hint">Nominal geometry for CAD layouts. Verify tolerances and fit before manufacture.</p>
      </section>
    </div>
    <Related item={item} variant={variant} data={data}/>
  </div>
}
