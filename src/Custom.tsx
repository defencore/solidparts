import { useEffect, useState } from 'react'
import { ChevronDown, LoaderCircle, RefreshCw } from 'lucide-react'
import { decodeRecipe, encodeRecipe, fields, screwStandardName, screwStandards } from './recipes'
import { getItem, type Part, type Result, type Variant } from './model'

// Only a local Vite preview has a CAD CLI. Published links always open static files.
const api = ['localhost','127.0.0.1','[::1]'].includes(location.hostname) ? '/api/designs' : ''

export const supportsCustom = (item:Part) => !!api && fields(item.id).length > 0
const paths = (item:string,id:string,kit:boolean,seat:boolean) => {
  const base = api + '/' + item + '/' + id + '/'
  return {id, model:base+'model.sc',preview:base+'preview.bin',
    kitModel:kit ? base+'kit.sc' : undefined, seatModel:seat ? base+'seat.sc' : undefined}
}

// Saved and recent cards can be reconstructed from the link alone, without
// generating every saved model on page load.
export function customCard(items:Part[], key:string): Result | undefined {
  const [slug,id,extra] = key.split('/')
  const item = getItem(items,slug)
  if (!item || !id) return
  const values = decodeRecipe(slug,id)
  if (!values) return
  const screw = item.family === 'screw'
  const options:Record<string,string> = {}
  for (const [i,f] of fields(slug).entries()) {
    const value = values[i]
    if (f.label === 'Standard') options.Standard = screwStandardName(slug,value)!
    else if (f.choices) options[f.label] = f.choices.find(([n])=>n===value)![1]
    else if (value) options[f.label] = value+(f.unit === 'mm' ? ' mm' : f.unit)
  }
  return {item, variant:{...paths(slug,id,screw,screw),options,specs:{},seat:{}},kit:screw && extra==='kit'}
}

export function useDesign(item:Part | undefined, size:string | undefined) {
  const code = api && size?.startsWith('v1_') ? size : ''
  const slug = item?.id || ''
  const key = slug + '/' + code
  const [attempt,retry] = useState(0)
  const [state,setState] = useState<{key:string, variant?:Variant,error?:string}>()
  useEffect(() => {
    if (!code) return
    const controller = new AbortController()
    setState(undefined)
    async function load() {
      if (!decodeRecipe(slug,code)) throw new Error('Invalid configuration link. Check the dimensions and build again.')
      const response = await fetch(api+'/'+key+'/config.json',{signal:controller.signal})
      if (!response.headers.get('content-type')?.includes('application/json')) throw new Error('The CAD generator is unavailable.')
      const data = await response.json()
      if (!response.ok) throw new Error(data.error || 'Model unavailable.')
      const variant = {...paths(slug,code,data.kit,data.seatTool),options:data.options,specs:data.specs,seat:data.seat,
        edit:data.edit,kitEdit:data.kitEdit}
      if (!controller.signal.aborted) setState({key,variant})
    }
    load().catch(e => {
      if (!controller.signal.aborted) setState({key,error:e.message || 'Unable to reach the CAD generator.'})
    })
    return () => controller.abort()
  }, [key,code,slug,attempt])
  const result = state?.key === key && code ? state : undefined
  return {code,variant:result?.variant,error:result?.error,busy:!!code && !result,retry:()=>retry(n=>n+1)}
}
export type Design = ReturnType<typeof useDesign>

function initial(item:Part, v:Variant, code:string) {
  const saved = decodeRecipe(item.id,code)
  if (saved) return saved
  const info = {...v.seat,...v.specs,...v.options}
  return fields(item.id).map(f => {
    if (f.auto || f.min === f.max) return f.initial
    const label = f.label === 'Target ratio' ? 'Ratio' : f.label
    if (f.choices) return f.choices.find(([,text])=>text===info[label])?.[0] ?? f.initial
    const source = label === 'Bore' ? info.Bore || info['Shaft diameter'] :
      label === 'Mounting hole' ? info['Mounting holes']?.split('Ø')[1] : info[label]
    const value = parseFloat(source)
    return value >= f.min && value <= f.max && !(Math.round((value-f.min)*1000) % Math.round(f.step*1000))
      ? value : f.initial
  })
}

export function CustomForm({item,base,design,build,edit}:{
  item:Part,base:Variant,design:Design,build:(slug:string,id:string)=>void,edit:(dirty:boolean)=>void
}) {
  const screw = item.family === 'screw'
  const [slug,setSlug] = useState(item.id)
  const [values,setValues] = useState(()=>initial(item,base,design.code).map(String))
  const schema = fields(slug)
  const code = encodeRecipe(values.map(Number))
  const ready = slug === item.id && code === design.code && values.every(Boolean) && !!decodeRecipe(slug,code)
  const set = (index:number,value:string,next=slug) => {
    const changed = values.map((v,i)=>i===index ? value : v)
    if (screw && next !== slug) {
      const diameter = fields(next)[0]
      if (!diameter.choices?.some(([d]) => d === Number(changed[0]))) changed[0] = String(diameter.initial)
    }
    setValues(changed)
    setSlug(next)
    edit(next !== item.id || encodeRecipe(changed.map(Number)) !== design.code || !changed.every(Boolean))
  }
  const selected = screwStandardName(slug,Number(values[3]))
  const planetary = slug === 'planetary-gear-set'
  return <form className="custom-fields" onSubmit={event=>{
    event.preventDefault()
    if (ready && design.error) design.retry()
    else if (!ready) build(slug,code)
  }}>
    {screw && <label className="field">Standard<span className="select-box">
      <select value={selected} onChange={e=>{
        const s = screwStandards.find(entry=>entry.name===e.target.value)!
        set(3,String(s.code),s.item)
      }}>
        {screwStandards.map(s=><option key={s.name} value={s.name}>{s.name} · {{
          'socket-head-cap':s.name==='DIN 7984'?'Low head':'Socket cap',
          'button-head':'Button head',countersunk:'Countersunk','hex-head':'Hex head',
          'slotted-cheese-head':'Slotted cheese head','slotted-pan-head':'Slotted pan head',
          'slotted-countersunk':'Slotted countersunk','flanged-button-head':'Button head with collar',
          'hex-bolt':'Partially threaded hex bolt','cross-pan-head':'Cross recessed pan',
          'cross-countersunk':'Cross recessed flat','cross-raised-countersunk':'Cross recessed oval'
        }[s.item]}</option>)}
      </select><ChevronDown/>
    </span></label>}
    <div className="dimension-fields">
      {schema.map((f,i) => f.label === 'Standard' || f.max===f.min ? null :
        <label className="field" key={f.label}>{f.label}
          {f.choices ? <span className="select-box"><select value={values[i]} onChange={e=>set(i,e.target.value)}>
            {f.choices.map(([v,label])=><option key={v} value={v}>{label}</option>)}
          </select><ChevronDown/></span> :
          <span className="number-box">
            <input type="number" inputMode="decimal" aria-label={f.label} min={f.min} max={f.max} step={f.step}
              required={!f.auto} value={f.auto && values[i]==='0' ? '' : values[i]}
              placeholder={f.auto?'Auto':f.min+'–'+f.max}
              onChange={e=>set(i,e.target.value || (f.auto?'0':''))}/>
            {f.unit && <span>{f.unit}</span>}
          </span>}
        </label>)}
    </div>
    <div className="custom-note">{screw ?
      (slug === 'cross-raised-countersunk' ? 'Length includes the cone and excludes the crown. ' :
        slug.endsWith('countersunk') ? 'Length includes the head. ' : 'Length is measured under the head. ') +
      'Leave thread length blank for automatic sizing.' :
      planetary ? 'Leave sun teeth blank to find the closest ratio for three equally spaced planets.' :
      schema.some(f=>f.label==='Target ratio') && !['flat-belt-drive','v-belt-drive'].includes(slug) ?
        'Tooth counts determine the closest available ratio.' : 'Enter dimensions in millimetres.'}</div>
    {design.error && (ready || !decodeRecipe(item.id,design.code)) && <div role="alert" className="custom-error">{design.error}</div>}
    {(!ready || !design.variant) && <button className="button primary" type="submit" disabled={design.busy}>
      {design.busy ? <><LoaderCircle className="spinning"/>Building model…</> : <><RefreshCw/>Generate model</>}
    </button>}
  </form>
}
