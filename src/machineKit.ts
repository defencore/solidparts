import {strToU8, zipSync, type Zippable} from 'fflate'
import type {Part} from './model'

function componentRows(item: Part, items: Part[], copies=1) {
  return item.bom!.map(row => {
    const part = items.find(p=>p.id===row.item)!
    const variant = part.variants.find(v=>v.id===row.variant)!
    const size = Object.entries(variant.options).map(([k,v])=>k+' '+v).join(' · ')
    const action = part.machine ? 'Build' : part.quote ? 'Quote' :
      part.source === 'Custom' ? (item.machine ? 'Make' : 'Machine from stock') : 'Buy'
    const {Thread,Length} = variant.options
    const designation = Thread ? [Thread,Length].filter(Boolean).join(' × ') : size
    const reference = row.order || part.order || [part.standard,designation].filter(Boolean).join(' ')
    return {...row,quantity:copies*row.quantity,owner:item.name,part,variant,size,action,reference}
  })
}

function toCsv(fields: (string | number | undefined)[][]) {
  return fields.map(row=>row.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
}

export function buildList(item: Part, items: Part[]) {
  const rows = componentRows(item,items)
  // Keep stage references and include their actual hardware in the two sourcing lists.
  // The catalog validates the component graph before publishing.
  for (const {part,quantity} of rows) {
    if (part.machine) rows.push(...componentRows(part,items,quantity))
  }
  const csv = toCsv([
    ['Assembly','Ref','Qty','Supply','Component','Standard','Size','Part','Variant','Placement',...(item.machine ? ['Order reference'] : [])],
    ...rows.map(({owner,part,variant,quantity,note,code,size,action,reference})=>
      [owner,code,quantity,action,part.name,part.standard,size,part.id,variant.id,note,
        ...(item.machine ? [action==='Buy' ? reference : ''] : [])]),
  ])
  // Different cuts and supplier options can share a catalog model.
  const purchases = new Map<string,{name:string,reference:string,quantity:number,refs:string[],notes:Set<string>}>()
  if (item.machine) for (const r of rows) {
    if (r.action!=='Buy') continue
    const key = JSON.stringify([r.part.id,r.variant.id,r.reference.toLowerCase()])
    const entry = purchases.get(key) || {name:r.part.name,reference:r.reference,quantity:0,refs:[] as string[],notes:new Set<string>()}
    entry.quantity += r.quantity
    entry.refs.push(r.code)
    if (r.note) entry.notes.add(r.note)
    purchases.set(key,entry)
  }
  const buyCsv = toCsv([
    ['Order reference','Qty','Component','Refs','Notes'],
    ...Array.from(purchases.values(),p=>[p.reference,p.quantity,p.name,p.refs.join(', '),[...p.notes].join(' / ')]),
  ])
  return {rows,csv,buyCsv}
}

async function readModel(url:string) {
  const response = await fetch(url)
  if (!response.ok) throw Error(url)
  return new Uint8Array(await response.arrayBuffer())
}

function dimensions(title:string, values: Record<string,string>) {
  return [title,...Object.entries(values).map(([k,v])=>k+' — '+v)].join('\n')
}

// Package only the chosen variants on demand. Native .sc files are already compressed.
export async function machineKit(item: Part, list: ReturnType<typeof buildList>, read=readModel) {
  const {machine,operation,variants:[v]} = item
  if (!machine || !operation) throw Error(item.id)
  const notes = [
    item.name+' · '+item.standard, machine.application+' · '+machine.area, machine.drive,
    item.description, item.application, item.principle,
    'Mechanical layout. Confirm purchased interfaces, clearances, loads, guarding and services before fabrication.',
    'Open '+item.id+'.sc in SolidCraft. Leave Cycle = -1 and drag a moving part or choose Assemble → Drive Joints. Set Cycle between 0 and 100 to replay the study.',
    dimensions('Specifications',v.specs), dimensions('Mounting and fit',v.seat),
    'Manual inputs\n'+operation.axes.filter(a=>!a.driver).map(a=>{
      const range = [Math.min(...a.values),Math.max(...a.values)].map(n=>Number(n.toFixed(4)))
      const followers = operation.axes.filter(b=>b.driver===a.key).map(b=>b.name)
      return a.name+' · '+range.join(' to ')+(a.kind==='slider'?' mm':'°')+
        (followers.length?' → '+followers.join(', '):'')
    }).join('\n'),
    'Assembly sequence\n'+machine.steps.map((s,i)=>(i+1)+'. '+s).join('\n'),
    'Buy.csv groups matching purchases. Request supplier drawings for Quote items before finalizing interfaces.',
    'Parts list\n'+list.rows.map(r=>[
      r.code+' · '+r.action+' × '+r.quantity+' · '+r.part.name+' · '+r.reference,
      r.note,
      ...Object.entries(r.variant.seat).map(([key,value])=>'  '+key+' — '+value),
    ].join('\n')).join('\n\n'),
  ]
  const files: Zippable = {
    'Build.txt':strToU8(notes.join('\n\n')),
    'Parts.csv':strToU8('\uFEFF'+list.csv),
    'Buy.csv':strToU8('\uFEFF'+list.buyCsv),
  }
  const sources = [[item.id+'.sc',v.model]]
  if (v.insideModel) sources.push([item.id+'-inside.sc',v.insideModel])
  for (const {action,code,part,variant} of list.rows) {
    if (part.machine) {
      files['Build/'+part.id+'.txt']=strToU8([part.name,part.principle,
        dimensions('Specifications',variant.specs),dimensions('Mounting and fit',variant.seat),...part.machine.steps].join('\n\n'))
      if (variant.insideModel) sources.push(['Build/'+part.id+'-inside.sc',variant.insideModel])
    }
    sources.push([action+'/'+code+'-'+part.id+'-'+variant.id+'.sc',variant.model])
  }
  // Nested stages can use the same size as the parent machine. Fetch its
  // archive once, keeping a separate ZIP path for every assembly reference.
  const references = new Map<string,string[]>()
  for (const [name,url] of sources) {
    const names = references.get(url)
    if (names) names.push(name)
    else references.set(url,[name])
  }
  const models = [...references]
  for (let i=0;i<models.length;i+=5) {
    await Promise.all(models.slice(i,i+5).map(async ([url,names])=>{
      const bytes = await read(url)
      // Reject a static host's HTML fallback for a missing model.
      if (bytes[0]!==80 || bytes[1]!==75 || bytes[2]!==3 || bytes[3]!==4) throw Error(url)
      for (const name of names) files[name] = bytes
    }))
  }
  return zipSync(files,{level:0})
}
