import { useEffect, useRef, useState } from 'react'
import { Box, Expand, Minus, Pause, Play, Plus, RotateCcw, Shrink } from 'lucide-react'
import { createScene } from './scene'
import type { Result } from './model'

export default function Viewer({item, variant}: Result) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const scene = useRef<ReturnType<typeof createScene> | null>(null)
  const previous = useRef('')
  const [status, setStatus] = useState('loading')
  const [expanded, setExpanded] = useState(false)
  const [motion, setMotion] = useState(false)
  const [playing, setPlaying] = useState(false)
  const [angle, setAngle] = useState(0)
  const rack = item.id === 'rack-and-pinion'
  const limit = rack ? 60 : 360
  const start = rack ? -60 : 0
  function rewind() {
    setPlaying(false)
    setAngle(0)
  }
  useEffect(() => {
    try { scene.current = createScene(canvas.current!) } catch { setStatus('error') }
    return () => { scene.current?.dispose(); scene.current = null }
  }, [])
  useEffect(() => {
    const control = new AbortController()
    if (scene.current) {
      rewind()
      setMotion(false)
      setStatus('loading')
      const angle = item.family === 'screw' || item.group.endsWith('/pins') || item.group.endsWith('/spacers')
      scene.current.load({item, variant}, control.signal, angle, previous.current !== item.id)
        .then(canMove => {
          if (!control.signal.aborted) {
            previous.current = item.id
            setMotion(!!canMove)
            setStatus('ready')
          }
        })
        .catch(() => { if (!control.signal.aborted) setStatus('error') })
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
      setAngle(a => Math.min(limit, a + seconds * (rack ? 24 : 45)))
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [playing, limit, rack])
  useEffect(() => {
    if (angle >= limit) setPlaying(false)
  }, [angle, limit])
  useEffect(() => {
    if (!expanded) return
    const escape = (e: KeyboardEvent) => { if (e.key === 'Escape') setExpanded(false) }
    window.addEventListener('keydown', escape)
    return () => window.removeEventListener('keydown', escape)
  }, [expanded])
  return <section className={'viewer' + (expanded ? ' expanded' : '')} aria-label="Model preview">
    <canvas ref={canvas} aria-label={item.name + ' ' + variant.id} style={{visibility:status === 'ready' ? 'visible' : 'hidden'}}/>
    {status !== 'ready' && <img src={item.image} alt={item.name + ' reference render'}/>}
    <span className="model-label"><Box/> {status === 'ready' ? '3D view' : status === 'error' ? 'Reference render' : 'Loading 3D…'}</span>
    <button className="icon expand" aria-label={expanded ? 'Exit full screen' : 'Full screen'} onClick={() => setExpanded(!expanded)}>{expanded ? <Shrink/> : <Expand/>}</button>
    {status === 'ready' && <div className="zoom">
      <button className="icon" aria-label="Zoom out" onClick={() => scene.current?.zoom(.8)}><Minus/></button>
      <button className="icon" aria-label="Zoom in" onClick={() => scene.current?.zoom(1.25)}><Plus/></button>
      <button className="icon" aria-label="Reset view" onClick={() => { rewind(); scene.current?.reset() }}><RotateCcw/></button>
    </div>}
    {motion ? <div className="motion">
      <button className="icon" aria-label={playing ? 'Pause motion' : 'Play motion'} title="Preview motion at reduced speed"
        onClick={() => { if (angle >= limit) setAngle(start); setPlaying(!playing) }}>{playing ? <Pause/> : <Play/>}</button>
      <input type="range" aria-label="Input angle" min={start} max={limit} step="0.1" value={angle}
        onChange={e => { setPlaying(false); setAngle(e.target.valueAsNumber) }}/>
      <span>{Math.round(angle)}°</span>
    </div> :
      <div className="viewer-tip">{status === 'error' ? '3D preview unavailable. Open the selected size in SolidCraft.' : 'Drag to rotate · Scroll to zoom'}</div>}
  </section>
}
