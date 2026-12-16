import { useState } from 'react'
import { cardImage, cardSizes, fallbackImage } from './cardImage'
import { ArrowDownWideNarrow, ArrowRight, Bookmark, ChevronDown, ChevronLeft, ChevronRight, Clock3, LayoutGrid, List, SearchX, SlidersHorizontal, X } from 'lucide-react'
import { bearingFilters, bearingKeys, byNumber, cardLabels, describe, driveGroups, filterNames, filterValue, getItem, href, inGroup, ref, robotSupply, route, sizes } from './model'
import type { Catalog, Part, Result } from './model'
import type { Shared } from './App'

const shaftGroups = ['motion/shaft-hardware','motion/springs','motion/couplings','motion/adapters','motion/linear-guides','motion/differentials']
const transmissionGroups = [...driveGroups,'motion/gears','motion/differentials','motion/reducers']
const relatedGroups = [
  ['electronics/boards','electronics/connectors','electronics/packages','fastening/board-hardware'],
  ['electronics/cooling','enclosures/fan-mounts','enclosures/ventilation'],
  ['enclosures/sections','enclosures/end-caps','enclosures/frame-brackets','enclosures/joining-plates'],
  ['wiring/wire-routing','wiring/cable-entry','enclosures/cable-routing'],
  ['wiring/terminals','wiring/distribution','electronics/connectors'],
  ['cnc/tooling','cnc/locating','cnc/workholding','cnc/drill-jigs'],
  ['cnc/sensors','enclosures/panel-parts','wiring/cable-entry'],
  ['mechanisms/controls','mechanisms/handwheels','mechanisms/lever-parts'],
  ['fluid/tanks','fluid/flanges','fluid/hose-barbs','fluid/socket-fittings'],
  ['fastening/specialty-washers','fastening/washers','fastening/specialty-nuts','fastening/nuts'],
  ['fastening/rivets','fastening/board-hardware','fastening/spacers'],
  ['cnc/steppers','cnc/fittings','motion/couplings','motion/lead-screws'],
  ['motion/shaft-supports','motion/shaft-hardware','motion/linear-motion','motion/bearings'],
  ['enclosures/sections','enclosures/framing','cnc/rails','enclosures/feet'],
  ['enclosures/panel-parts','enclosures/cable-routing','enclosures/sections'],
  ['cnc','motion/lead-screws','motion/linear-guides','motion/belt-drives','fastening/inserts'],
  ['cnc/rails','cnc/fittings','motion/lead-screws','motion/linear-motion'],
  ['cnc/printing','cnc/pneumatics','fastening/inserts','fastening/self-tapping'],
  ['mechanisms/kinematic','motion/friction-drives','motion/reducers','motion/gear-drives'],
  ['motion/pulleys','motion/belts','motion/belt-drives'],
  ['motion/chain-components','motion/chain-drives'],
  ['motion/linear-motion','motion/lead-screws','motion/linear-guides','motion/rollers','motion/bearings'],
  ['motion/reducers','motion/gear-drives','motion/clutches','motion/couplings'],
  ['fastening/inserts','fastening/screws','fastening/self-tapping','fastening/anchors'],
  ['fastening/threaded-rods','fastening/eye-bolts','fastening/nuts','fastening/spacers'],
  ['fastening/shims','fastening/washers','fastening/pins'],
  ['mechanisms/cable-fittings','mechanisms/handling','fastening/eye-bolts'],
]

function Blueprint() {
  return <svg aria-hidden="true" viewBox="0 0 660 250" className="blueprint">
    <defs>
      <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M0 20V0H20" stroke="currentColor" strokeWidth=".6" fill="none" opacity=".55"/></pattern>
      <pattern id="large" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M0 100V0H100" stroke="currentColor" strokeWidth=".85" fill="none"/><path d="M5 0H0V5M95 0H100V5M0 95V100H5M95 100H100V95" stroke="currentColor" fill="none" strokeWidth="1.5"/></pattern>
    </defs>
    <rect width="660" height="250" fill="url(#grid)"/><rect width="660" height="250" fill="url(#large)"/>
    <g stroke="currentColor" fill="none" strokeWidth=".9">
      <g transform="translate(363 126) rotate(-22) scale(1 .75)">
        <circle r="254" strokeDasharray="6 5"/><circle r="238"/><circle r="231" opacity=".5"/>
        <path d="M-400 0H345M0 -300V300" strokeDasharray="20,4,4,4"/>
        {Array.from({length:72},(_,i)=><path key={i} d={i%3 ? 'M220 0h4' : 'M217 0h12'} transform={'rotate(' + i*5 + ')'}/>)}
      </g>
      <path d="M575 62l31-31h49M124 176l-49 49H20M510 182l65 65M113 16v69M108 22h81M108 79h35M120 22v57"/>
      <circle cx="575" cy="62" r="2" fill="currentColor"/><circle cx="124" cy="176" r="2" fill="currentColor"/>
      <path fill="currentColor" d="m120 22 2 7h-4zM120 79l-2-7h4z" />
    </g>
  </svg>
}

function Feature({data}: {data: Catalog}) {
  const [slide, setSlide] = useState(0)
  const parts = data.featured.map(id => getItem(data.items, id)!)
  const part = parts[slide]
  if (!part) return null
  const {options, specs, seat} = part.variants[0]
  const label = options.Teeth && seat['Shaft diameter'] ? ['Module ' + parseFloat(options.Module), options.Teeth + ' teeth', seat['Shaft diameter'] + ' bore'] :
    options['Bearing number'] && specs.Bore && specs.Width ? [options['Bearing number'], specs.Bore + ' bore', specs.Width + ' width'] :
    [part.standard, ...Object.entries(options).map(([k, v]) => v + ' ' + k.toLowerCase())]
  return <section className="hero" aria-label="Featured models">
    <Blueprint/>
    <a className="feature" href={href(route(part))}>
      <img className="hero-part" key={part.id} src={part.image} alt={part.name} fetchPriority="high" />
      <div className="hero-info">
        <div className="eyebrow"><span/>Featured model</div>
        <h2>{part.name}</h2>
        <div className="feature-specs">{label.map(s => <span key={s}>{s}</span>)}</div>
        <div className="hero-link">View model <ArrowRight/></div>
      </div>
    </a>
    {parts.length > 1 && <div className="slide-actions">
      <button aria-label="Previous model" onClick={() => setSlide((slide + parts.length - 1) % parts.length)}><ChevronLeft/></button>
      <button aria-label="Next model" onClick={() => setSlide((slide + 1) % parts.length)}><ChevronRight/></button>
    </div>}
    <div className="slide-dots">{parts.map((p,i) => <button key={p.id} aria-label={'Show ' + p.name} aria-pressed={i===slide} onClick={() => setSlide(i)} />)}</div>
  </section>
}

export function Save({saved, toggle, name}: {saved: boolean, toggle: () => void, name: string}) {
  return <button className="save icon" aria-pressed={saved} title={saved ? 'Remove bookmark' : 'Save configuration'}
    aria-label={(saved ? 'Unsave ' : 'Save ') + name} onClick={toggle}><Bookmark fill={saved ? 'currentColor' : 'none'}/></button>
}

export function Select({label, value, choices, onSelect, placeholder}: {
  label: string, value: string, choices: string[], onSelect: (value: string) => void, placeholder?: string
}) {
  return <label className="field">{label}
    <span className="select-box">
      <select value={value || ''} onChange={event => onSelect(event.target.value)}>
        {placeholder && <option value="">{placeholder}</option>}
        {choices.map(c => <option key={c}>{c}</option>)}
      </select>
      <ChevronDown/>
    </span>
  </label>
}

export function PartMeta({part}: {part: Part}) {
  return <div className="meta">{cardLabels(part).map((label,i) => <span key={i}>{label}</span>)}</div>
}

export default function Browse({data, params, saved, toggleSave, change, results, layout, setLayout, loadLibrary, loadError}:
  Shared & {results: Result[], layout: string, setLayout: (layout: string) => void, loadLibrary: () => void, loadError: React.ReactNode}) {
  const [expanded, setExpanded] = useState(false)
  const group = data.groups.find(g => g.id === params.group)
  const children = data.groups.filter(g => g.parent === group?.id)
  const related = group && [
    ...(driveGroups.includes(group.id) ? transmissionGroups : []),
    ...(group.id === 'motion/differentials' ? ['motion/gear-drives'] : []),
    ...(shaftGroups.includes(group.id) ? shaftGroups : []),
    ...relatedGroups.filter(row => row.includes(group.id)).flat(),
  ]
  const isSaved = params.view === 'saved'
  const isRecent = params.view === 'recent'
  const isCollection = isSaved || isRecent
  const title = isSaved ? 'Saved parts' : isRecent ? 'Recently viewed' : params.q ? 'Search results' : group?.name || 'All parts'
  const count = filterNames.filter(k => params[k]).length
  const filters = expanded || count > 0
  const reset = () => { change({view: params.view, group: params.group, q: params.q, sort: params.sort}, true); setExpanded(false) }
  const list = [...results]
  if (params.sort === 'az') list.sort((a,b) => byNumber(a.item.name, b.item.name))
  if (params.sort === 'za') list.sort((a,b) => byNumber(b.item.name, a.item.name))
  if (params.sort === 'size') {
    const countSizes = (p: Part) => p.card?.sizes ?? p.variants.length
    list.sort((a,b) => countSizes(b.item) - countSizes(a.item))
  }
  const scoped = data.items.filter(i => inGroup(i, params.group))
  const sizesFor = (key: string) => sizes(scoped
    .flatMap(p => p.variants.map(v => filterValue(p, v, key))).filter((value): value is string => !!value))
  return <>
    {!group && !isCollection && !params.q && !count && <Feature data={data}/>}
    {group && <div className="category-head">
      <div className="crumbs"><a href="#">All parts</a>
        {data.groups.filter(g => group.id.startsWith(g.id + '/')).map(g => <span key={g.id}><ChevronRight/><a href={href({group:g.id})}>{g.name}</a></span>)}
        <ChevronRight/>{group.name}
      </div>
      <p>{group.description}</p>
      {(group.id === 'cnc' || group.id === 'cnc/printing') && <div className="fastener-links">
        <a className="text-action" href={href({group:'cnc/machines'})}>All machine builds <ArrowRight/></a>
        <a className="text-action" href={href({group:'cnc/machines/openprinters'})}>Open 3D printers <ArrowRight/></a>
        <a className="text-action" href={href({group:'cnc/machines/closedprinters'})}>Enclosed 3D printers <ArrowRight/></a>
      </div>}
      {group.id.startsWith('cnc/machine') && <div className="fastener-links">
        {group.id.startsWith('cnc/machines') ?
          <a className="text-action" href={href({group:group.id.replace('machines','machine-parts')})}>Matching components <ArrowRight/></a> :
          <a className="text-action" href={href({group:group.id.replace('machine-parts','machines')})}>Machine builds <ArrowRight/></a>}
        {group.id.endsWith('/mills') && <a className="text-action" href={href({group:'cnc/machines/fixtures'})}>Linear & rotary stages <ArrowRight/></a>}
        {group.id.endsWith('/fixtures') && <a className="text-action" href={href({group:'cnc/machines/mills'})}>CNC mills <ArrowRight/></a>}
      </div>}
      {group.id === 'robotics' && <div className="fastener-links">
        <a className="text-action" href={href({group:group.id,supply:'Build from parts'})}>
          Build from parts ({scoped.filter(p=>robotSupply(p)==='Build from parts').length}) <ArrowRight/>
        </a>
        {['Assembly','Purchased','Custom'].map(source => <a className="text-action" key={source}
          href={href({group:group.id,source})}>
          {scoped.filter(p=>p.source===source).length} {source==='Assembly' ? 'animated mechanisms' : source==='Purchased' ? 'stock components' : 'machined components'} <ArrowRight/>
        </a>)}
      </div>}
      {group.id === 'robotics/robot-drives' && <div className="fastener-links">
        <a className="text-action" href={href({part:'cycloidal-actuator'})}>Inside a cycloidal joint <ArrowRight/></a>
        <a className="text-action" href={href({group:'robotics/mobile'})}>Mobile drives <ArrowRight/></a>
      </div>}
      {group.id === 'fastening/screws' &&
        <a className="text-action" href={href({group:'fastening/set-screws'})}>Socket set screws <ArrowRight/></a>}
      {group.id === 'motion/springs' && !params.q && <div className="fastener-links">
        <a className="text-action" href={href({...params,q:'torsion'})}>Torsion springs <ArrowRight/></a>
        <a className="text-action" href={href({...params,q:'spiral'})}>Flat spiral springs <ArrowRight/></a>
      </div>}
      {group.id === 'fastening/retaining-rings' && !params.q &&
        <a className="text-action" href={href({...params,q:'E-clip'})}>E-clips for shafts <ArrowRight/></a>}
      {['motion/shaft-hardware','mechanisms/lever-parts','fastening/washers','fastening/pins'].includes(group.id) &&
        <a className="text-action" href={href({group:'fastening/retaining-rings'})}>Retaining rings and E-clips <ArrowRight/></a>}
      {['mechanisms/lever-parts','fastening/washers','motion/gear-drives'].includes(group.id) &&
        <div><a className="text-action" href={href({group:'motion/springs'})}>Browse springs <ArrowRight/></a></div>}
      {group.id === 'motion/gears' && <a className="text-action" href={href({group:'motion/gear-drives'})}>Browse assembled gear drives <ArrowRight/></a>}
      {group.id === 'motion/bearings' && !params.q &&
        <a className="text-action" href={href({...params, q:'flanged bearings'})}>Flanged bearings <ArrowRight/></a>}
      {group && related && related.length > 0 && <div className="subgroups">
        {data.groups.filter(g => g.id !== group.id && related.includes(g.id)).map(g =>
          <a key={g.id} href={href({group:g.id})}><img src={data.items.find(p => inGroup(p,g.id))?.image} alt=""/>{g.name}</a>)}
      </div>}
      {children.length > 0 && <div className="subgroups">{children.map(g => <a key={g.id} href={href({group: g.id})}>
        <img src={data.items.find(p => inGroup(p, g.id))?.image} alt=""/>{g.name}</a>)}</div>}
    </div>}
    <div className="toolbar">
      <h1>{title}<span>{results.length}</span></h1>
      <div className="tools">
        {!isCollection && <button className={'button subtle' + (filters ? ' on' : '')} aria-expanded={filters}
          onClick={() => {
            if (count) return reset()
            if (!expanded && data.cards) loadLibrary()
            setExpanded(!expanded)
          }}>
          {count ? <X/> : <SlidersHorizontal/>} {count ? 'Clear filters (' + count + ')' : 'Filters'}
        </button>}
        <div className="sort button subtle">
          <ArrowDownWideNarrow/>
          <select aria-label="Sort parts" value={params.sort || ''} onChange={e => change({...params, sort:e.target.value},true)}>
            <option value="">{isCollection ? 'Newest' : params.q ? 'Relevance' : 'Featured'}</option>
            <option value="az">Name A–Z</option><option value="za">Name Z–A</option>
            <option value="size">Most sizes</option>
          </select>
          <ChevronDown/>
        </div>
        <div className="views">
          <button className="icon" aria-label="Grid view" aria-pressed={layout === 'grid'} onClick={() => setLayout('grid')}><LayoutGrid/></button>
          <button className="icon" aria-label="List view" aria-pressed={layout === 'list'} onClick={() => setLayout('list')}><List/></button>
        </div>
      </div>
    </div>
    {filters && data.cards && (loadError || <span role="status">Loading filters…</span>)}
    {filters && !data.cards && !isCollection && <div className="filters">
      {filterNames.map(key => {
        const values = sizesFor(key)
        const label = key === 'groove' ? 'Groove diameter' : key === 'wire' ? 'Wire diameter' :
          key === 'cutout' ? 'Panel hole' : key === 'wall' ? 'Wall thickness' :
          key === 'fan' ? 'Fan size' : key === 'hose' ? 'Hose ID' : key === 'tube' ? 'Tube OD' :
          bearingKeys[bearingFilters.indexOf(key)] || key[0].toUpperCase() + key.slice(1)
        return values.length ? <Select key={key} label={label} value={params[key]}
          choices={values} placeholder="Any" onSelect={value => change({...params,[key]:value},true)}/> : null
      })}
    </div>}
    {!!list.length && <div className={'parts ' + layout}>
      {list.map(({item,variant,kit,inside},i) => {
        const info = isCollection || params.q || count
        const key = ref(item,variant,kit,inside)
        // Reuse the full render already requested by the initial hero.
        const compact = item.cardWidth && (group || info || data.featured[0] !== item.id)
        return <article className="part" key={key}>
          <a href={href(route(item, variant, kit, inside))}>
            <div className="product"><img src={item.image} alt="" loading={i < 8 ? 'eager' : 'lazy'}
              srcSet={compact ? `${cardImage(item)} 320w, ${item.image} ${item.cardWidth}w` : undefined}
              sizes={compact ? layout === 'list' ? '88px' : cardSizes : undefined}
              onError={compact ? e => fallbackImage(e.currentTarget,item) : undefined}/></div>
            <div className="part-copy">
              <h2>{item.name}</h2>
              {info && (describe(variant) || kit || inside) ? <div className="meta">
                <span>{item.standard || item.source}</span>
                {describe(variant) && <span>{describe(variant)}</span>}
                {inside && <span>Inside</span>}
                {kit && <span>{item.family === 'plastic-screw' ? 'With pilot tool' : 'With seat tool'}</span>}
              </div> : <PartMeta part={item}/>}
            </div>
            {layout === 'list' && <><div className="list-desc">{item.description}</div><span className="source">{item.source}</span></>}
          </a>
          <Save saved={saved.includes(key)} name={item.name} toggle={() => toggleSave({item, variant, kit, inside})}/>
        </article>
      })}
    </div>}
    {!list.length && <div className="empty">
      {isSaved ? <Bookmark/> : isRecent ? <Clock3/> : <SearchX/>}
      <h2>{isSaved ? 'No saved parts yet' : isRecent ? 'No recent parts' : 'No matching parts'}</h2>
      <p>{isSaved ? 'Bookmark a part to keep its size and configuration here.' :
        isRecent ? 'Parts you open will appear here.' : 'Try a different size or standard, or clear your filters.'}</p>
      <a className="button primary" href="#" onClick={() => setExpanded(false)}>Browse all parts</a>
    </div>}
  </>
}
