import { useEffect, useRef, useState } from 'react'
import { Box, Expand, Minus, Pause, Play, Plus, RotateCcw, Shrink } from 'lucide-react'
import { createScene } from './scene'
import { motionRange } from './machineMotion'
import type { Result } from './model'

export default function Viewer({item, variant}: Result) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const scene = useRef<ReturnType<typeof createScene> | null>(null)
  const previous = useRef('')
  const [loaded, setLoaded] = useState<{url: string, canMove: boolean} | null>(null)
  const [failed, setFailed] = useState(false)
  const status = failed ? 'error' : loaded?.url === variant.preview ? 'ready' : 'loading'
  const [expanded, setExpanded] = useState(false)
  const motion = status === 'ready' && loaded?.canMove
  const [playing, setPlaying] = useState(false)
  const {min:start,max:limit,home,speed,label,unit} = motionRange(item.id,variant)
  const [angle, setAngle] = useState(home)
  function rewind() {
    setPlaying(false)
    setAngle(home)
  }
  useEffect(() => {
    try { scene.current = createScene(canvas.current!) } catch { setFailed(true) }
    return () => { scene.current?.dispose(); scene.current = null }
  }, [])
  useEffect(() => {
    const control = new AbortController()
    if (scene.current) {
      rewind()
      setFailed(false)
      setLoaded(null)
      const angled = item.family?.endsWith('screw') || item.group.endsWith('/pins') || item.group.endsWith('/spacers')
      scene.current.load({item, variant}, control.signal, angled, previous.current !== item.id)
        .then(canMove => {
          if (!control.signal.aborted) {
            previous.current = item.id
            setLoaded({url:variant.preview,canMove:!!canMove})
          }
        })
        .catch(() => { if (!control.signal.aborted) setFailed(true) })
    }
    return () => control.abort()
  }, [variant, item])
  useEffect(() => {
    if (motion) scene.current?.drive(angle)
  }, [angle, motion])
  useEffect(() => {
    if (!playing) return
    let last = performance.now()
    let frame: number
    const tick = (now: number) => {
      const seconds = Math.min(.1, (now - last) / 1000)
      last = now
      setAngle(a => Math.min(limit, a + seconds * speed))
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [playing, limit, speed])
  useEffect(() => {
    if (angle >= limit) setPlaying(false)
  }, [angle, limit])
  useEffect(() => {
    if (!expanded) return
    const escape = (e: KeyboardEvent) => { if (e.key === 'Escape') setExpanded(false) }
    window.addEventListener('keydown', escape)
    return () => window.removeEventListener('keydown', escape)
  }, [expanded])
  return <section className={'viewer' + (expanded ? ' expanded' : '')} aria-label="Model preview" aria-busy={status === 'loading'}>
    <canvas ref={canvas} aria-label={item.name + ' ' + variant.id} style={{visibility:status === 'ready' ? 'visible' : 'hidden'}}/>
    {status !== 'ready' && <img src={item.image} alt={item.name + ' reference render'}/>}
    <span className="model-label"><Box/> {status === 'ready' ? '3D view' : status === 'error' ? 'Reference render' : 'Loading 3D…'}{variant.mount && ' · Catalog bore'}</span>
    <button className="icon expand" aria-label={expanded ? 'Exit full screen' : 'Full screen'} onClick={() => setExpanded(!expanded)}>{expanded ? <Shrink/> : <Expand/>}</button>
    {status === 'ready' && <div className="zoom">
      <button className="icon" aria-label="Zoom out" onClick={() => scene.current?.zoom(.8)}><Minus/></button>
      <button className="icon" aria-label="Zoom in" onClick={() => scene.current?.zoom(1.25)}><Plus/></button>
      <button className="icon" aria-label="Reset view" onClick={() => { rewind(); scene.current?.reset() }}><RotateCcw/></button>
    </div>}
    {motion ? <div className="motion">
      <button className="icon" aria-label={playing ? 'Pause motion' : 'Play motion'} title="Preview motion at reduced speed"
        onClick={() => { if (angle >= limit) setAngle(start); setPlaying(!playing) }}>{playing ? <Pause/> : <Play/>}</button>
      <input type="range" aria-label={label || (item.family === 'differential' ? 'Carrier angle · one output fixed' : 'Input angle')} min={start} max={limit} step={unit === 'mm' ? .01 : .1} value={angle}
        onChange={e => { setPlaying(false); setAngle(e.target.valueAsNumber) }}/>
      <span>{Number(angle.toFixed(unit === 'mm' ? 2 : 1))}{unit || '°'}</span>
    </div> :
      <div className="viewer-tip">{status === 'error' ? '3D preview unavailable. Open the selected size in SolidCraft.' : 'Drag to rotate · Scroll to zoom'}</div>}
  </section>
}
