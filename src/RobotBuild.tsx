import {Check, ChevronRight, Copy, Download, ListChecks} from 'lucide-react'
import {useMemo, useState} from 'react'
import {buildList, machineKit} from './machineKit'
import {href, robotSupply, route, type Part} from './model'

const fold = (s:string)=>s.toLowerCase().replace(/[\s‐‑–-]+/g,'')

export function RobotBuild({item,items}:{item:Part,items:Part[]}) {
  const list = useMemo(()=>buildList(item,items),[item,items])
  const {rows,csv,buyCsv} = list
  const [supply,setSupply] = useState('All')
  const [query,setQuery] = useState('')
  const [copied,setCopied] = useState('')
  async function copyReference(code:string, reference:string) {
    try {
      await navigator.clipboard.writeText(reference)
      setCopied(code)
      setTimeout(()=>setCopied(current=>current===code ? '' : current),1800)
    } catch {
      window.prompt('Copy order reference',reference)
    }
  }
  const [state,setState] = useState<'idle'|'busy'|'error'>('idle')
  async function downloadKit(){
    setState('busy')
    try {
      const zip = await machineKit(item,list)
      const link = document.createElement('a')
      link.href = URL.createObjectURL(new Blob([new Uint8Array(zip)],{type:'application/zip'}))
      link.download = item.id+'-build.zip'
      link.click()
      setTimeout(()=>URL.revokeObjectURL(link.href),30000)
      setState('idle')
    } catch {
      setState('error')
    }
  }
  const terms = query.trim().split(/\s+/).map(fold)
  const visible = rows.filter(r=>{
    if (supply!=='All' && r.action!==supply) return false
    if (!query) return true
    const fields = [r.reference,r.part.name,r.part.standard,r.code,r.size,r.note,
      ...Object.values(r.variant.seat),...Object.values(r.variant.specs)]
    const text = fields.filter(Boolean).map(s=>fold(s!)).join(' ')
    return terms.every(term=>text.includes(term))
  })
  const count = rows.reduce((n,row)=>row.action==='Build' ? n : n+row.quantity,0)
  const single = robotSupply(item) === 'Complete unit'
  const scope = item.machine ? 'Buy CSV combines matching purchases across stages. The ZIP includes both lists, models and build notes. Check interfaces, loads, travel and guarding before fabrication.' :
    item.robotAxes ? 'Mounting kits include their fasteners. Supply a compatible base rail, power, wiring, controller and end tool.' :
    single ? 'Order this unit as an assembly. The model shows mounting interfaces and movable stages. Internal details illustrate the motion. Check the specific revision and options before laying out adjacent equipment.' :
    'Each row opens the matching component. Confirm the supplier drawing and any finishing operations before fabricating mounting parts.'
  return <section className="panel robot-build" id="build-list">
    <div className="row">
      <h2><ListChecks/>{single ? 'Purchased assembly' : 'Parts list · '+count+' pcs'}</h2>
      <div className="row">
        {item.machine && <button className="button primary" disabled={state==='busy'} onClick={downloadKit}>
          <Download/>{state==='busy' ? 'Preparing ZIP…' : 'Download build ZIP'}
        </button>}
        <a className="button subtle" download={item.id+'-bom.csv'} href={'data:text/csv;charset=utf-8,%EF%BB%BF'+encodeURIComponent(csv)}>
          <Download/>{item.machine ? 'Parts CSV' : 'Download CSV'}
        </a>
        {item.machine && <a className="button subtle" download={item.id+'-buy.csv'} href={'data:text/csv;charset=utf-8,%EF%BB%BF'+encodeURIComponent(buyCsv)}>
          <Download/>Buy CSV
        </a>}
      </div>
    </div>
    {state==='error' && <p role="alert">A model could not be loaded. Check your connection and retry the ZIP download.</p>}
    <p className="hint">{scope}</p>
    {item.machine && <>
      <h3>Assembly sequence</h3>
      <ol className="build-steps">{item.machine.steps.map(step=><li key={step}>{step}</li>)}</ol>
      <div className="row build-tools">
      <div className="build-filter" role="group" aria-label="Filter parts list by line count">
        {['All','Buy','Make','Build','Quote'].map(action=>{
          const n = rows.filter(r=>action==='All' || r.action===action).length
          if (!n) return null
          return <button key={action} aria-pressed={action===supply} onClick={()=>setSupply(action)}>{action} · {n}</button>
        })}
      </div>
      <input type="search" value={query} aria-label="Search parts list" placeholder="Find a part or order code" onChange={e=>setQuery(e.target.value)}/>
      </div>
      {rows.some(r=>r.action==='Quote') && <p className="hint">Quote items need a supplier drawing and price. They appear only in the full parts list.</p>}
      {!visible.length && <p role="status">No matches in this filter.</p>}
    </>}
    <div className="robot-rows">{visible.map(({owner,part,variant,quantity,note,code,size,action,reference})=>
      <div key={code} className="part-line">
      <a href={href(route(part,variant))}>
        <img loading="lazy" src={part.image} alt=""/>
        <div><strong>{part.name}</strong>
          {item.machine && action==='Buy' && <small className="order-ref">{reference}</small>}
          {item.machine && (variant.seat['Bearing set'] || variant.seat.Bearing) &&
            <small>{variant.seat['Bearing set'] || variant.seat.Bearing}</small>}
          <small>{[owner!==item.name && owner,item.machine && code,...(item.machine && action==='Buy' ? [] : [part.standard,size])].filter(Boolean).join(' · ')}</small>
        </div>
        <span>{(item.machine || action!=='Buy') && <strong>{action} · </strong>}{note}</span>
        <b>× {quantity}</b><ChevronRight/>
      </a>
      {item.machine && action==='Buy' && <button className="order-copy" title={copied===code ? 'Copied' : 'Copy order reference'}
        aria-label={'Copy '+reference} onClick={()=>copyReference(code,reference)}>{copied===code ? <Check/> : <Copy/>}</button>}
      </div>
    )}</div>
  </section>
}
