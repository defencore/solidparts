// Version 1 encodes each dimension in thousandths. Keep order and units stable
// across releases so a copied link reconstructs the same native design.
export type Field = {
  label: string
  initial: number
  min: number
  max: number
  step: number
  unit: string
  choices?: [number,string][]
  auto?: boolean
}
const dim = (label:string, initial:number, min:number, max:number, unit='mm', step=.001): Field =>
  ({label, initial, min, max, unit, step})
const count = (label:string, initial:number, min:number, max:number, step=1) => dim(label,initial,min,max,'',step)
const ratio = (initial:number, min:number, max:number) => dim('Target ratio',initial,min,max,':1')
const mod = dim('Module',2,.5,5)
const width = (initial:number, max=60) => dim('Face width',initial,1,max)
const bore = (label:string, value:number) => dim(label,value,1,100)
const input = bore('Input bore',8), output = bore('Output bore',12)
const standard = new Map<string,string[]>([
  ['socket-head-cap',['ISO 4762','DIN 912','DIN 7984']],
  ['button-head',['ISO 7380-1']],
  ['countersunk',['ISO 10642','DIN 7991']],
  ['hex-head',['ISO 4017','ISO 4014','DIN 933','DIN 931']],
  ['slotted-cheese-head',['ISO 1207']],
  ['slotted-pan-head',['ISO 1580']],
  ['slotted-countersunk',['ISO 2009']],
  ['flanged-button-head',['ISO 7380-2']],
  ['hex-bolt',['ISO 4014']],
  ['cross-pan-head',['ISO 7045']],
  ['cross-countersunk',['ISO 7046-1']],
  ['cross-raised-countersunk',['ISO 7047']],
])
// Read legacy hex-head code 1 as ISO 4014, but offer the larger dedicated table for new links.
export const screwStandardName = (item:string,code:number) => standard.get(item)?.[code]
export const screwStandards = [...standard].flatMap(([item,names]) =>
  names.map((name,code) => ({name,item,code}))).filter(s => s.item !== 'hex-head' || s.name !== 'ISO 4014')

export function fields(item:string): Field[] {
  const standards = standard.get(item)
  if (standards) {
    const diameters = item === 'hex-bolt' ? [3,4,5,6,8,10,12,14,16,20] :
      item.startsWith('slotted-') || item.startsWith('cross-') || item === 'flanged-button-head' ? [3,4,5,6] : [3,4,5,6,8,10]
    return [
      {...count('Thread',6,3,diameters.at(-1)!), choices:diameters.map(d=>[d,'M'+d] as [number,string])},
      dim('Length',item === 'hex-bolt' ? 30 : 20,item === 'hex-bolt' ? 16 : 6,125,'mm',.01),
      {...dim('Thread length',0,0,125,'mm',.01),auto:true},
      count('Standard',0,0,standards.length-1),
    ]
  }
  switch (item) {
    case 'cross-pin-pinion':
      return [dim('Module',1,.5,5),width(6,40),bore('Bore',5),dim('Hub length',6,2,40),dim('Cross pin',1.5,.5,12)]
    case 'spur-gear':
      return [mod,count('Teeth',20,18,96),dim('Face width',10,2,40),dim('Bore',10,4,100)]
    case 'helical-gear':
    case 'herringbone-gear': {
      const double = item === 'herringbone-gear'
      return [mod,count('Teeth',20,18,96),dim('Face width',double ? 20 : 16,2,40),bore('Bore',12),
        dim('Helix angle',double ? 30 : 25,5,35,'°'),
        {...count(double ? 'Starting hand' : 'Hand',0,0,1),choices:[[0,'Right'],[1,'Left']]}]
    }
    case 'internal-gear':
      return [{...mod,initial:1},count('Teeth',40,40,96),width(8),dim('Mounting hole',3.4,.5,20)]
    case 'gear-rack':
      return [mod,count('Rack teeth',28,12,100,2),width(10),dim('Mounting hole',4.4,.5,15)]
    case 'sector-gear':
      return [mod,count('Full wheel teeth',32,24,80,4),width(8),bore('Bore',8),
        {...count('Sector angle',90,90,180,90),choices:[[90,'90°'],[180,'180°']]}]
    case 'planetary-gear-set':
      return [mod,ratio(4,2.667,8),width(12,80),bore('Sun bore',12),bore('Planet bore',8),
        {...count('Sun teeth',0,0,54),auto:true}]
    case 'helical-gear-pair':
    case 'herringbone-gear-pair':
    case 'compound-gear-train':
    case 'spur-gear-pair':
      return [mod,item === 'compound-gear-train' ? ratio(4,2,8) : ratio(2,1,5),
        dim('Face width',10,2,40),bore('Input bore',10),output,count('Input teeth',20,18,40),
        item === 'helical-gear-pair' || item === 'herringbone-gear-pair' ?
          dim('Helix angle',25,5,35,'°') : count('Helix angle',0,0,0)]
    case 'bevel-gear-pair':
    case 'spiral-bevel-gear-pair':
    case 'hypoid-gear-pair':
      return [mod,ratio(1.5,1.5,2),width(8),input,output]
    case 'bevel-gear':
    case 'miter-gear-pair':
      return [mod,count('Teeth',20,20,25),width(8),bore('Bore',10)]
    case 'worm-gear-drive':
      return [mod,ratio(20,10,40),bore('Wheel bore',10)]
    case 'internal-gear-pair':
      return [mod,ratio(2,2,4),width(14),bore('Pinion bore',12)]
    case 'rack-and-pinion':
      return [mod,count('Pinion teeth',20,20,32,4),width(10),count('Rack teeth',28,20,80,2)]
    case 'v-belt-drive':
    case 'flat-belt-drive':
      return [dim('Input diameter',60,40,100),ratio(1.75,1,3),
        dim('Belt width',item === 'flat-belt-drive' ? 16 : 13,8,40),dim('Center distance',150,60,600)]
    case 'timing-belt-drive':
      return [dim('Pitch',6,5,12),ratio(1.75,1,3),dim('Belt width',15,8,40),count('Belt teeth',64,40,100,2)]
    case 'roller-chain-drive':
    case 'duplex-chain-drive':
      return [dim('Pitch',12.7,6,25.4),ratio(2,1,3),count('Links',40,36,64,2),
        dim('Input bore',12,1,60),dim('Output bore',15,1,60)]
    default:
      return []
  }
}

export function encodeRecipe(values: number[]) {
  return 'v1_' + values.map(v => Math.round(v * 1000).toString(36)).join('_')
}
export function decodeRecipe(item: string, id: string) {
  if (id.length > 64 || !/^v1(_[0-9a-z]{1,4})+$/.test(id)) return
  const values = id.split('_').slice(1).map(v => parseInt(v,36)/1000)
  const schema = fields(item)
  if (!schema.length || values.length !== schema.length || encodeRecipe(values) !== id) return
  for (const [i,{min,max,step,choices}] of schema.entries()) {
    const v = values[i]
    if (v < min || v > max || (choices && !choices.some(([n]) => n===v))) return
    if (Math.round((v-min)*1000) % Math.round(step*1000)) return
  }
  return values
}
