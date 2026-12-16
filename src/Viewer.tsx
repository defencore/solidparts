import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Box, Expand, Minus, Pause, Play, Plus, RotateCcw, Shrink } from 'lucide-react'
import { axisPosition } from './robotCycle'
import { brakeSetting } from './brake'
import { createScene } from './scene'
import { acquireRenderer, releaseRenderer } from './viewerRenderer'
import { motionRange } from './machineMotion'
import type { Part, Result } from './model'

export default function Viewer({item, variant, parts, inside, toggleInside}: Result & {parts:Part[], inside:boolean, toggleInside:()=>void}) {
  const surface = useRef<HTMLDivElement>(null)
  const scene = useRef<ReturnType<typeof createScene> | null>(null)
  const [generation, setGeneration] = useState(0)
  const [lost, setLost] = useState(false)
  const previous = useRef('')
  // Mount changes affect the native file and section diagram. They share
  // the catalog preview and should leave the current motion and camera intact.
  const preview = variant.mount ? item.variants.find(v => v.id === variant.id)! : variant
  const [loaded, setLoaded] = useState<{url: string, canMove: boolean} | null>(null)
  const [failed, setFailed] = useState(false)
  const status = failed || lost ? 'error' : loaded?.url === variant.preview ? 'ready' : 'loading'
  const [expanded, setExpanded] = useState(false)
  const operation = item.operation
  const [inspect, setInspect] = useState(false)
  const [view,setView] = useState('')
  const views = item.machine?.views
  const [brakeTurns,setBrakeTurns] = useState(2)
  const [threading,setThreading] = useState(false)
  const motion = status === 'ready' && loaded?.canMove
  const cycle = !!(operation || item.robotAxes)
  const oneWay = item.group === 'cnc/machines/edm'
  const direction = useRef(1)
  const [playing, setPlaying] = useState(false)
  const {min:start,max:limit,home,speed,label,unit} = motionRange(item.id,variant)
  const [angle, setAngle] = useState(home)
  // Keep the cumulative shaft rotation for multi-stage reductions. A single
  // input revolution generally leaves the output at a different orientation.
  const continuous = cycle && limit-start === 360
  const turns = continuous && angle > limit ? Math.floor((angle-start)/360) : 0
  const displayAngle = angle - 360*turns
  function rewind() {
    direction.current = 1
    setPlaying(false)
    setAngle(home)
    setBrakeTurns(2)
    setThreading(false)
  }
  // OrbitControls binds to the canvas's root document. Disconnect before
  // React detaches the host and before returning the canvas to the idle slot.
  useLayoutEffect(() => {
    let active: ReturnType<typeof acquireRenderer>
    try { active = acquireRenderer() } catch { setFailed(true); return }
    const canvas = active.renderer.domElement
    surface.current!.append(canvas)
    try {
      scene.current = createScene(active.renderer,active.lighting.texture)
    } catch {
      releaseRenderer(active,false)
      setFailed(true)
      return
    }
    let reusable = true
    const onLost = () => {
      reusable = false
      setPlaying(false)
      setLost(true)
    }
    const onRestored = () => {
      // WebGL render targets lose their contents, including the room texture.
      previous.current = ''
      setLoaded(null)
      setLost(false)
      setGeneration(n => n+1)
    }
    canvas.addEventListener('webglcontextlost',onLost)
    canvas.addEventListener('webglcontextrestored',onRestored)
    return () => {
      canvas.removeEventListener('webglcontextlost',onLost)
      canvas.removeEventListener('webglcontextrestored',onRestored)
      scene.current?.dispose()
      scene.current = null
      releaseRenderer(active,reusable)
    }
  }, [generation])
  useLayoutEffect(() => {
    surface.current?.firstElementChild?.setAttribute('aria-label',item.name + ' ' + variant.id)
  }, [generation,item.name,variant.id])
  useEffect(() => {
    const control = new AbortController()
    rewind()
    setInspect(false)
    setView('')
    if (scene.current && !lost) {
      setFailed(false)
      setLoaded(null)
      const angled = item.family?.endsWith('screw') || item.group.endsWith('/pins') || item.group.endsWith('/spacers')
      const details = item.machine?.views?.['Die seat'] ? item.bom!.flatMap(row=>{
        if (!['edm-guide','edm-guide-sleeve','edm-die-retainer'].includes(row.item)) return []
        const part = parts.find(p=>p.id===row.item)!
        return part.variants.filter(v=>v.id===row.variant)
      }) : []
      scene.current.load({item, variant:preview}, control.signal, angled, previous.current !== item.id, details)
        .then(canMove => {
          if (!control.signal.aborted) {
            previous.current = item.id
            setLoaded({url:preview.preview,canMove:!!canMove})
          }
        })
        .catch(() => { if (!control.signal.aborted) setFailed(true) })
    }
    return () => control.abort()
  }, [preview, item, parts, generation, lost])
  useEffect(() => {
    if (motion && views?.Brake) scene.current?.brake(brakeTurns,Number(threading))
  },[motion,views,brakeTurns,threading])
  useEffect(() => {
    if (motion && operation) scene.current?.showAssembly(operation,inside,views?.[view],view)
  },[operation,motion,inside,views,view])
  useEffect(() => {
    if (motion) scene.current?.drive(angle)
  }, [angle, motion])
  useEffect(() => {
    if (!playing) return
    let last = performance.now()
    let position = angle
    let frame: number
    const tick = (now: number) => {
      const seconds = Math.max(0, Math.min(.1, (now - last) / 1000))
      last = now
      position += direction.current * seconds * speed
      // A pay-off reel cannot push used wire backwards through the brake.
      if (oneWay && position >= limit) {
        setAngle(limit)
        setPlaying(false)
        return
      }
      if (operation && position > limit && operation.axes.every(a=>a.values.at(-1)===0)) {
        position -= limit
      } else if (cycle && !continuous && (position > limit || position < start)) {
        const bound = position >= limit ? limit : start
        position = 2*bound - position
        direction.current *= -1
      }
      setAngle(continuous ? position : Math.min(limit,position))
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [playing, limit, speed, start, cycle, continuous, oneWay, item])
  useEffect(() => {
    if (!cycle && angle >= limit) setPlaying(false)
  }, [angle, limit, cycle])
  useEffect(() => {
    if (!expanded) return
    const escape = (e: KeyboardEvent) => { if (e.key === 'Escape') setExpanded(false) }
    window.addEventListener('keydown', escape)
    return () => window.removeEventListener('keydown', escape)
  }, [expanded])
  return <section className={'viewer' + (expanded ? ' expanded' : '')} aria-label="Model preview" aria-busy={status === 'loading'}>
    <div ref={surface} style={{display:'contents',visibility:status === 'ready' ? 'visible' : 'hidden'}}/>
    {status !== 'ready' && <img src={item.image} alt={item.name + ' reference render'}/>}
    {operation && motion ? <>
      <div className="viewer-switch" role="group" aria-label="Motion controls">
        <button aria-pressed={inspect} onClick={()=>setInspect(!inspect)}>Axes · {operation.axes.length}</button>
        {variant.insideModel && <button aria-pressed={inside} onClick={toggleInside}>Inside</button>}
        {views && Object.keys(views).length>0 && <select aria-label="Inspect assembly" title="Inspect assembly"
          value={view} onChange={event=>{
            setThreading(false)
            setView(event.target.value)
            scene.current?.reset()
          }}>
          <option value="">Full assembly</option>
          {Object.keys(views).map(name=><option key={name}>{name}</option>)}
        </select>}
      </div>
      {inspect && <div className="axis-readings">{operation.axes.map((axis,i)=>
        <div key={axis.key}><span>{i+1} · {axis.name}</span><strong>{Number(axisPosition(axis,angle).toFixed(2))}{axis.kind==='slider' ? ' mm' : '°'}</strong></div>)}
      </div>}
      {view==='Brake' ? <div className="brake-controls" role="group" aria-label="Wire brake">
        <span>BrakeTurns <strong>{brakeTurns.toFixed(2)}</strong></span>
        <output aria-label="Fitted spring length">Spring {brakeSetting(brakeTurns,Number(threading)).length.toFixed(2)} mm</output>
        <input type="range" aria-label="BrakeTurns" min={0} max={5} step={.25} value={brakeTurns}
          onChange={e=>setBrakeTurns(e.target.valueAsNumber)}/>
        <button aria-pressed={threading} title={threading ? 'Close the pads to resume feeding' : 'Stop feed and open the brake pads'}
          onClick={()=>{setPlaying(false);setThreading(!threading)}}>Threading</button>
      </div> : <div className="cycle-stage">
        <select aria-label="Cycle step" value={Math.min(operation.phases.length-1,Math.floor(angle*operation.phases.length/100+1e-7))}
          onChange={e=>{setPlaying(false); setAngle(100*Number(e.target.value)/operation.phases.length); direction.current=1}}>
          {operation.phases.map((phase,i)=><option key={i} value={i}>{i+1} / {operation.phases.length} · {phase}</option>)}
        </select>
      </div>}
    </> : <span className="model-label"><Box/> {status === 'ready' ? '3D view' : status === 'error' ? 'Reference render' : 'Loading 3D…'}{variant.mount && ' · Catalog bore'}</span>}
    <button className="icon expand" aria-label={expanded ? 'Exit full screen' : 'Full screen'} onClick={() => setExpanded(!expanded)}>{expanded ? <Shrink/> : <Expand/>}</button>
    {status === 'ready' && <div className="zoom">
      <button className="icon" aria-label="Zoom out" onClick={() => scene.current?.zoom(.8)}><Minus/></button>
      <button className="icon" aria-label="Zoom in" onClick={() => scene.current?.zoom(1.25)}><Plus/></button>
      <button className="icon" aria-label="Reset view" onClick={() => { rewind(); setView(''); scene.current?.reset() }}><RotateCcw/></button>
    </div>}
    {motion ? <div className="motion">
      <button className="icon" aria-label={playing ? 'Pause motion' : 'Play motion'} disabled={threading}
        title={threading ? 'Turn off Threading to resume feeding' : 'Preview motion at reduced speed'}
        onClick={() => {
          if (!playing && (!cycle || oneWay) && angle >= limit) setAngle(start)
          if (angle <= start) direction.current = 1
          if (cycle && !continuous && !oneWay && angle >= limit) direction.current = -1
          setPlaying(!playing)
        }}>{playing ? <Pause/> : <Play/>}</button>
      <input type="range" aria-label={label || (item.family === 'differential' ? 'Carrier angle · one output fixed' : 'Input angle')} disabled={threading} min={start} max={limit} step={unit === 'mm' ? .01 : .1} value={displayAngle}
        onChange={e => { setPlaying(false); setAngle(e.target.valueAsNumber + 360*turns) }}/>
      <span>{Number(displayAngle.toFixed(unit === 'mm' ? 2 : 1))}{unit || '°'}</span>
    </div> :
      <div className="viewer-tip">{status === 'error' ? '3D preview unavailable. Open the selected size in SolidCraft.' : 'Drag to rotate · Scroll to zoom'}</div>}
  </section>
}
