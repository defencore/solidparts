import { useEffect, useMemo, useRef, useState } from 'react'
import { BookOpen, Bookmark, ChevronDown, ChevronRight, Clock3, Github, LayoutGrid, Menu, Moon, Search, Sun, X } from 'lucide-react'
import { createCatalogQuery, getItem, href, inGroup, mountedVariant, ref, resolve, route } from './model'
import type { Catalog, Params, Result } from './model'
import Browse from './Browse'
import Details from './Details'
import { customCard, useDesign } from './Custom'
import { fullCatalog, needsLibrary } from './catalogData'
import { cardImage, fallbackImage } from './cardImage'

function useStored<T,>(name: string, initial: T) {
  const key = 'solidparts-' + name
  const [state, update] = useState<T>(() => {
    try { return JSON.parse(localStorage.getItem(key) || 'null') ?? initial } catch { return initial }
  })
  useEffect(() => { try { localStorage.setItem(key, JSON.stringify(state)) } catch { /* Storage may be disabled. */ } }, [key, state])
  return [state, update] as const
}

const parseHash = () => {
  const params = Object.fromEntries(new URLSearchParams(location.hash.slice(1)))
  const moved:Record<string,string> = {
    'robotics/arms':'robotics/robots', 'robotics/hands':'robotics/grippers',
    'robotics/motion':'robotics/axis',
    'robotics/legs':'robotics/mobile', 'robotics/link-parts':'robotics/parts', 'robotics/drive-parts':'robotics/parts',
  }
  if (Object.hasOwn(moved,params.group)) params.group = moved[params.group]
  return params
}

function Sidebar({data, selected, close}: {data: Catalog, selected: string, close: () => void}) {
  const [hidden, setHidden] = useState<string[]>(['robotics/parts','cnc/machine-parts'])
  useEffect(()=>{
    if (selected) setHidden(prev=>prev.filter(id=>!selected.startsWith(id+'/')))
  },[selected])
  const roots = data.groups.filter(g => !g.parent).map(g => g.id)
  const collapsed = roots.every(id => hidden.includes(id))
  function tree(parent: string, depth = 0): React.ReactNode {
    return data.groups.filter(g => g.parent === parent).map(group => {
      const parts = data.items.filter(p => inGroup(p, group.id))
      const nested = data.groups.some(g => g.parent === group.id)
      const open = !hidden.includes(group.id)
      return <div className={depth ? 'branch' : 'category'} key={group.id}>
        <div className={'category-row' + (selected === group.id ? ' selected' : '')}>
          <a href={href({group: group.id})} title={group.description} onClick={close}>
            {depth === 0 && <img alt="" src={cardImage(parts[0])} onError={e => fallbackImage(e.currentTarget,parts[0])}/>}
            <span>{group.name}</span>
            {!nested && <small>{parts.length}</small>}
          </a>
          {nested && <button className="icon" aria-label={(open ? 'Collapse ' : 'Expand ') + group.name}
            aria-expanded={open} onClick={() => setHidden(open ? [...hidden, group.id] : hidden.filter(k => k !== group.id))}>
            {open ? <ChevronDown/> : <ChevronRight/>}
          </button>}
        </div>
        {open && nested && <div className="branches">{tree(group.id, depth + 1)}</div>}
      </div>
    })
  }
  return <aside>
    <nav aria-label="Library navigation">
      <div className="side-title">Library<button className="icon mobile" aria-label="Close menu" onClick={close}><X/></button></div>
      <a className={'nav-item' + (!selected ? ' selected' : '')} href="#" onClick={close}><LayoutGrid/> All parts <small>{data.items.length}</small></a>
      <a className={'nav-item' + (selected === 'recent' ? ' selected' : '')} href="#view=recent" onClick={close}><Clock3/> Recently viewed</a>
      <div className="side-rule" />
      <div className="side-title">Categories
        <button className="text-action" onClick={() => setHidden(collapsed ? [] : roots)}>
          {collapsed ? 'Expand all' : 'Collapse all'}
        </button>
      </div>
      {tree('')}
    </nav>
    <div className="side-foot">
      <a href="#view=guide" onClick={close}><BookOpen/> Library guide</a>
    </div>
  </aside>
}

function Guide() {
  return <article className="guide">
    <a href="#">All parts</a>
    <h1>Library guide</h1>
    <h2>Find a dimension</h2>
    <p>Press <kbd>/</kbd> to search by name, designation or size. Try <a href="#q=M6x20">M6×20</a>, <a href="#q=ISO4762">ISO 4762</a> or <a href="#q=608">608</a>. The matching size opens automatically. All dimensions are metric.</p>
    <p>Choose a category to see its subgroups. For example, open <a href="#group=sealing">Sealing</a> to browse <a href="#group=sealing%2Fstatic">static seals</a> or <a href="#group=sealing%2Frotary">rotary seals</a>. Use Filters to narrow the results by material or standard.</p>
    <p>Try <a href="#q=fan+80x80x25">fan 80×80×25</a>, <a href="#q=SMD+0603">SMD 0603</a> or <a href="#q=PCB+85x56">PCB 85×56</a>. Pick a fan size to see matching mounting plates and guards. In SolidCraft, play <b>One impeller turn</b> or edit <b>ShaftAngle</b> to turn the rotor inside the housing.</p>
    <p>Find a <a href="#group=motion%2Fbearings">bearing</a> by number such as <b>608-2RS</b> or <b>LM8UU</b>, or by bore × outside diameter × width in millimeters. Try <b>8 × 22 × 7</b>. Pick a type from the thumbnails or the menu. Switching types keeps the bore when available. In SolidCraft, select the same number in the bearing and its separate seat tool.</p>
    <p>For a flanged bearing, choose a <a href="#part=flanged-ball-bearing">locating rim</a> for a rotating shaft, a <a href="#part=flanged-linear-bearing">round flange</a> for linear travel, or a <a href="#part=two-bolt-flange-bearing">two-bolt housing</a> for a mounting plate. Check the flange dimensions separately from the bearing outside diameter.</p>
    <h2>Reuse a model</h2>
    <p>Choose a configuration and drag the model to rotate it. Scroll to zoom. Download the native .sc file or open it directly in SolidCraft. Insert the design into your project to keep its feature history. Each link includes the selected size. Bookmarks and recent items stay in this browser.</p>
    <h2>Change dimensions in SolidCraft</h2>
    <p>Use <strong>Open in SolidCraft</strong> or download the same .sc file and open it with <strong>File → Open</strong>. If the model includes a <strong>Config Table</strong>, pick a starting size there first. Then open <strong>Parameters → Named</strong>, edit the <strong>Expression</strong> column and save a copy. Switching table rows can replace your edits. The SolidParts link always opens the original size.</p>
    <p>Open the <a href="#part=socket-head-cap&size=m6-30">M6 × 30 socket head screw</a>. Under <strong>Key Parameters</strong>, set <strong>FullThread</strong> to 1 to thread the entire straight shank. Set it to 0 and enter <strong>ThreadLength</strong> = 12 mm for a fixed 12 mm thread from the tip. Measure <strong>Length</strong> from under the head or, for a countersunk screw, from the rim. On ISO 7047 the crown sits above this plane.</p>
    <p>Choose an <a href="#part=hex-bolt">ISO 4014 bolt</a> to leave a smooth grip, a <a href="#part=shoulder-screw">shoulder screw</a> for a pivot or a <a href="#group=fastening%2Fset-screws">set screw</a> to locate a collar. Set screw length includes the point. Change the point type while keeping the same thread and length where available.</p>
    <h2>Configure gears and drives</h2>
    <p>Start with <a href="#group=motion%2Fgears">an individual gear</a> or <a href="#group=motion%2Fgear-drives">a gear drive</a>. Choose a module and tooth count or ratio. On internal and planetary drives, changing the ratio selects the matching tooth count. For a <a href="#part=planetary-gear-set">planetary stage</a>, use the Config Table in SolidCraft to switch ratios. You can then adjust the module, face width and bores in Parameters.</p>
    <p>For <a href="#group=motion%2Fbelt-drives">belt drives</a>, select the pulley diameter or belt pitch, ratio and width. For <a href="#group=motion%2Fchain-drives">chain drives</a>, choose a pitch and link count. Shaft spacing follows the pitch and loop length. Changing the drive type keeps the selected ratio when a matching configuration exists.</p>
    <h2>Retaining rings and springs</h2>
    <p>For <a href="#group=fastening%2Fretaining-rings">retaining rings</a>, choose the shaft or housing diameter. For an <a href="#part=e-clip">E-clip</a>, choose the standard and ring size, then check the shaft range and groove dimensions. Switching standards can change the groove even when the designation stays the same.</p>
    <p>Pick an unloaded <a href="#group=motion%2Fsprings">spring</a> and a starting size. Open the file in SolidCraft and adjust the named dimensions. The coil diameter runs through the center of the wire. Add one wire diameter to the mean diameter for the overall coil diameter. For double torsion springs, the turn count applies to each coil.</p>
    <h2>Match a shaft to a hub</h2>
    <p>Browse <a href="#group=motion%2Fdifferentials">differentials</a> for two outputs, <a href="#group=motion%2Fcouplings">couplings</a> to join shafts, <a href="#group=motion%2Fadapters">adapters</a> to change the interface and <a href="#group=motion%2Flinear-guides">linear guides</a> for carriage travel.</p>
    <p>Set the gear or drive size first. Under <b>Shaft mounting</b>, choose the shaft position, diameter and profile. A round bore accepts plain stock. A D-hole fits a shaft with one flat. For a Hex-hole, enter the width across opposite flats. An Internal key hole has a slot for a separate parallel key. An External key hole has a built-in key that fits the slot on the outside of the shaft. Use <b>Matching shaft</b> to select the length of the separate <a href="#group=motion%2Fshaft-hardware">shaft</a>.</p>
    <p>The cross section and the .sc file show the selected fit. The animated preview shows the catalog geometry. Each selection changes one shaft position. Changing the base model or choosing <b>Catalog bore</b> restores its original holes.</p>
    <p>On a drive, drag the angle slider or press Play to inspect the motion at a slow preview speed. Enter the input speed to calculate the ideal output speed. For a rack the result is linear speed. These controls leave the downloaded file in its starting position.</p>
    <h2>Fit screws in a printed part</h2>
    <p>Choose a <a href="#group=fastening%2Fself-tapping">self-tapping screw for plastic</a> by its outside diameter and length under the head. Print the matching <a href="#part=pilot-test-strip">test strip</a> in the same material and orientation as your part. The clipped corner marks the smallest hole. Start at the opposite end. Check for cracking and sufficient grip, and keep the tip clear of the floor.</p>
    <p>Choose <strong>Include pilot tool</strong>. In SolidCraft, set <strong>Grip</strong> to the thickness of the cover and <strong>PilotDiameter</strong> to the tested size. Reveal <strong>CUT TOOL - Pilot hole</strong> and subtract it from the receiving boss. Provide clearance in the cover separately.</p>
    <p>For a removable machine screw joint, pick the <a href="#group=fastening%2Fnuts">nut</a> with the matching thread. Use its seat tool to create a captive pocket when available.</p>
    <p>For a serviceable printed enclosure, compare <a href="#group=fastening%2Finserts">threaded inserts</a> by thread and length. Check the mounting holes for <a href="#group=enclosures">hinges, latches and cable supports</a> before positioning them on the panel.</p>
    <p>Open a <a href="#group=motion%2Flead-screws">lead screw</a> to find its nut under the same thread designation. On a belt, guide shaft or grooved pin, the matching part link follows the selected size.</p>
    <h2>Transfer a mounting seat</h2>
    <p>On a screw, select “Include seat tool” before downloading. Insert both bodies, then reveal <strong>CUT TOOL - Mounting seat</strong>. Set <strong>ThroughDepth</strong> to suit your host. Use <strong>Combine → Cut</strong> with only the tool as the cutter. Remove the tool from the finished assembly. The seat creates clearance geometry. Add a tapped hole separately if required.</p>
    <h2>Robot subsystems</h2>
    <p>Choose a <a href="#group=robotics&source=Assembly">working assembly</a> and press Play. For industrial models, choose a cycle step and open <b>Axes</b> to inspect the relative position of each joint. Choose <b>Inside</b> to hide the covers in the .sc file. Try dragging a jaw on the <a href="#part=cable-chuck&inside=yes">pneumatic chuck</a> in SolidCraft. Leave <b>Cycle</b> at −1 for manual movement. The parts list identifies stock sizes and machined parts.</p>
    <h2>Explore assemblies</h2>
    <p>The <a href="#part=pivot-lever">pivot lever</a> includes a movable subassembly. Follow the project tree to open individual components. Choose an eye pitch to see the matching arm in the project tree.</p>
    <h2>Contribute a part</h2>
    <p>Add a folder with a native design, a README and an item.yml file. Reference that file in the parent index.yml. List each part once in its subgroup. The parent category includes it automatically.</p>
    <p className="muted">These are nominal models for design and layout. Confirm tolerances, fit and load requirements against engineering drawings and supplier data before manufacturing.</p>
  </article>
}

export interface Shared {
  data: Catalog
  params: Params
  saved: string[]
  toggleSave: (result: Result) => void
  change: (next: Params, replace?: boolean) => void
}

export default function App({data:initial}: {data: Catalog}) {
  const [data, setData] = useState(initial)
  const [params, setParams] = useState(parseHash)
  const waiting = !!data.cards && needsLibrary(params)
  const [failed, setFailed] = useState(false)
  const submitted = useRef<Params | null>(null)
  function loadLibrary() {
    setFailed(false)
    fullCatalog().then(setData, () => setFailed(true))
  }
  useEffect(() => {
    if (waiting) loadLibrary()
  }, [waiting])
  const [dark, setDark] = useState(document.documentElement.dataset.theme === 'dark')
  const [menu, setMenu] = useState(false)
  const [saved, setSaved] = useStored<string[]>('saved', [])
  const [recent, setRecent] = useStored<string[]>('recent', [])
  const [layout, setLayout] = useStored('layout', 'grid')
  const searchBox = useRef<HTMLInputElement>(null)
  const findParts = useMemo(() => createCatalogQuery(data), [data])
  const item = data.cards ? undefined : getItem(data.items, params.part)
  const design = useDesign(item,item && params.size)
  const variant = useMemo(() => item && (design.variant || mountedVariant(
    item.variants.find(v => v.id === params.size) || item.variants[0], params.mode === 'custom' ? '' : params.mount
  )), [item,design.variant,params.size,params.mode,params.mount])
  const kit = !!variant?.kitModel && params.kit === 'yes'
  const inside = !!variant?.insideModel && params.inside === 'yes'
  const selected = item?.group || params.view || params.group || ''
  // Keep typing, changing sizes and toggling bookmarks from rebuilding the category tree.
  const sidebar = useMemo(() => <Sidebar data={data} selected={selected} close={() => setMenu(false)}/>, [data, selected])
  const collection = params.view === 'saved' ? saved : params.view === 'recent' ? recent : null
  const results = useMemo(() => {
    if (waiting || (!params.q && (params.part || params.view === 'guide'))) return []
    if (collection) return collection.map(key => resolve(data.items, key) || customCard(data.items,key)).filter(r => !!r)
    return findParts(params)
  }, [params, findParts, data, collection, waiting])
  useEffect(() => {
    if (submitted.current !== params || waiting) return
    submitted.current = null
    if (results.length) {
      location.hash = href(route(results[0].item, results[0].variant))
      searchBox.current?.blur()
    }
  }, [params, waiting, results])
  const change = (next: Params, replace = false) => {
    if (replace) {
      history.replaceState(null, '', href(next))
      setParams(parseHash())
    } else location.hash = href(next)
  }
  const toggleSave = ({item,variant,kit,inside}: Result) => {
    const key = ref(item, variant, kit, inside)
    setSaved(prev => prev.includes(key) ? prev.filter(k => k !== key) : [key, ...prev])
  }
  useEffect(() => {
    const sync = () => { setParams(parseHash()); setMenu(false); window.scrollTo(0,0) }
    const keyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { setMenu(false); searchBox.current?.blur() }
      if ((e.key === '/' && document.activeElement?.tagName !== 'INPUT') || ((e.metaKey || e.ctrlKey) && e.key === 'k')) {
        e.preventDefault()
        searchBox.current?.focus()
        searchBox.current?.select()
      }
    }
    window.addEventListener('keydown', keyDown)
    window.addEventListener('hashchange', sync)
    return () => { window.removeEventListener('keydown', keyDown); window.removeEventListener('hashchange', sync) }
  }, [])
  useEffect(() => {
    if (item && variant && params.mode !== 'custom' && (!design.code || design.variant)) {
      const key = ref(item, variant, kit, inside)
      setRecent(prev => [key, ...prev.filter(k => !k.startsWith(item.id + '/'))].slice(0, 16))
    }
    document.title = (item ? item.name + ' — ' : '') + 'SolidParts · SolidCraft library'
  }, [item, variant, kit, inside, setRecent, params.mode, design.code, design.variant])
  useEffect(() => {
    const theme = dark ? 'dark' : 'light'
    document.documentElement.dataset.theme = theme
    try { localStorage.setItem('solidparts-theme', theme) } catch { /* Private browsing. */ }
  }, [dark])

  const shared = {data, params, saved, toggleSave, change}
  const loadError = failed && <div role="alert">Could not load configurations. <button className="button subtle" onClick={loadLibrary}>Try again</button></div>
  const query = (q: string) => {
    const url = href(params.group ? {...params, q} : {q})
    if (params.q && !params.part) history.replaceState(null, '', url)
    else history.pushState(null, '', url)
    setParams(parseHash())
    window.scrollTo(0, 0)
  }
  return <>
    <header>
      <button className="icon mobile" aria-label="Open menu" onClick={() => setMenu(true)}><Menu/></button>
      <a className="brand" href="#"><img src="./solidparts.svg?v=2" width="33" height="36" alt="" />SolidParts</a>
      <div className="search">
        <Search/>
        <input ref={searchBox} type="search" aria-label="Search parts"
          placeholder={params.group ? 'Search in this category…' : 'Search by name, size, or standard…'}
          value={params.part ? '' : params.q || ''} onChange={e => query(e.target.value)}
          onKeyDown={e => {
            if (e.key === 'Escape') { if (params.q && !params.part) query(''); e.currentTarget.blur() }
            if (e.key === 'Enter' && params.q && waiting) submitted.current = params
            else if (e.key === 'Enter' && params.q && results.length) {
              change(route(results[0].item, results[0].variant))
              e.currentTarget.blur()
            }
          }}/>
        {params.q && !params.part ? <button className="icon" aria-label="Clear search" onClick={() => query('')}><X/></button> : <kbd>/</kbd>}
      </div>
      <div className="header-actions">
        <a className={'saved-link' + (selected === 'saved' ? ' active' : '')} href="#view=saved" aria-label="Saved parts">
          <Bookmark/><span>Saved</span>{saved.length > 0 && <small>{saved.length}</small>}
        </a>
        <span className="divider"/>
        <a className="icon" href="https://github.com/defencore/solidparts" target="_blank" rel="noopener noreferrer"
          aria-label="SolidParts on GitHub" title="SolidParts on GitHub">
          <Github aria-hidden="true"/>
        </a>
        <button className="icon" aria-label={dark ? 'Use light theme' : 'Use dark theme'} title="Switch theme" onClick={() => setDark(!dark)}>
          {dark ? <Sun/> : <Moon/>}
        </button>
      </div>
    </header>
    <div className={'shell' + (menu ? ' menu-open' : '')}>
      {menu && <button aria-label="Dismiss navigation" className="scrim" onClick={() => setMenu(false)}/>}
      {sidebar}
      <main>
        {waiting && loadError}
        {waiting ? !failed && <div className="initial" role="status">Loading configurations…</div> :
        item && variant ? <Details {...shared} item={item} variant={variant} kit={kit} inside={inside} design={design}/> :
        params.part ? <div className="empty"><h2>Part unavailable</h2><a href="#">Browse all parts</a></div> :
        params.view === 'guide' ? <Guide/> :
        <Browse {...shared} results={results} layout={layout} setLayout={setLayout} loadLibrary={loadLibrary} loadError={loadError} />}
      </main>
    </div>
  </>
}
