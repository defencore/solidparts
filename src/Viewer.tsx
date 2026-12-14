import { useEffect, useRef, useState } from 'react'
import { Box, Expand, Minus, Plus, RotateCcw, Shrink } from 'lucide-react'
import { createScene } from './scene'
import type { Result } from './model'

export default function Viewer({item, variant}: Result) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const scene = useRef<ReturnType<typeof createScene> | null>(null)
  const previous = useRef('')
  const [status, setStatus] = useState('loading')
  const [expanded, setExpanded] = useState(false)
  useEffect(() => {
    try { scene.current = createScene(canvas.current!) } catch { setStatus('error') }
    return () => { scene.current?.dispose(); scene.current = null }
  }, [])
  useEffect(() => {
    const control = new AbortController()
    if (scene.current) {
      setStatus('loading')
      const angle = item.family === 'screw' || item.group.endsWith('/pins') || item.group.endsWith('/spacers')
      scene.current.load(variant.preview, control.signal, angle, previous.current !== item.id)
        .then(() => {
          if (!control.signal.aborted) {
            previous.current = item.id
            setStatus('ready')
          }
        })
        .catch(() => { if (!control.signal.aborted) setStatus('error') })
    }
    return () => control.abort()
  }, [variant, item])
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
      <button className="icon" aria-label="Reset view" onClick={() => scene.current?.reset()}><RotateCcw/></button>
    </div>}
    <div className="viewer-tip">{status === 'error' ? '3D preview unavailable. Open the selected size in SolidCraft.' : 'Drag to rotate · Scroll to zoom'}</div>
  </section>
}
