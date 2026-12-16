import { available, hasKey, measure, titles } from './shaft-profiles.mjs'

export type Values = Record<string, string>
export interface EditControls {
  names: string[]
  rows: number
  ratios?: number[]
  example?: string
  thread?: {full:boolean, length:string}
}
export interface Variant {
  edit?: EditControls
  kitEdit?: EditControls
  id: string
  options: Values
  specs: Values
  seat: Values
  model: string
  insideModel?: string
  preview: string
  geometry?: string[] // Main preview revision followed by shared geometry pack IDs.
  seatModel?: string
  kitModel?: string
  published?: boolean
  mountsPublished?: boolean
  shafts?: {port:string, label:string, field:string, bore:string, nominal:number, diameters:number[],
    profiles:(keyof typeof titles)[]}[]
  mount?: string
  mountLabel?: string
}
export interface Group {
  id: string
  name: string
  description: string
  parent: string
}
export interface Part {
  id: string
  group: string
  name: string
  standard: string
  order?: string
  quote?: boolean
  description: string
  source: 'Custom' | 'Purchased' | 'Assembly'
  image: string
  cardWidth?: number
  card?: {sizes:number, labels:string[], supply?:string}
  keywords: string[]
  family?: string
  head?: string
  principle?: string
  application?: string
  variants: Variant[]
  bom?: {item: string, code: string, quantity: number, variant?: string, note?: string, order?: string}[]
  machine?: {area:string, drive:string, application:string, steps:string[], views?:Record<string,string[]>}
  operation?: import('./robotCycle').Operation
  robotAxes?: import('./robotModules').RobotAxis[]
}
export interface Catalog {
  cards?: true
  items: Part[]
  groups: Group[]
  featured: string[]
}
export interface Result {
  item: Part
  variant: Variant
  kit?: boolean
  inside?: boolean
}
export type Params = Record<string, string>
export const byNumber = new Intl.Collator('en', { numeric: true, sensitivity: 'base' }).compare
export const sizes = (values: string[]) => Array.from(new Set(values))
  .sort((a,b) => parseFloat(a) - parseFloat(b) || byNumber(a,b))
export const bearingKeys = ['Bore', 'Outside diameter', 'Width']
export const bearingEnvelope = (v: Variant) => bearingKeys.map(k => parseFloat(v.specs[k])).join(' × ') + ' mm'
export function mountedField(v: Variant) {
  const port = v.mount?.split('-')[0]
  const seat = v.shafts?.find(s => s.port === port)
  return seat?.field === 'Shaft diameter' ? 'Bore' : seat?.field
}
export function describe(v: Variant) {
  if (v.options['Bearing number']) return v.options['Bearing number'] + ' · ' + bearingEnvelope(v)
  const o = v.options
  if (o.Model && o.Bore) return o.Model + ' · Ø' + o.Bore + ' bore'
  if (o.Motor && o['Body length']) return o['Body length'] + ' body · Ø' + o['Shaft diameter'] + ' shaft'
  if (o['Ring size']) return 'E' + parseFloat(o['Ring size']) + ' · Groove Ø' + v.seat['Groove diameter']
  if (o['Wire diameter'] && o.Turns) {
    const diameter = o['Mean diameter'] || [o['Large diameter'],o['Small diameter']].join(' → ')
    return ['Wire Ø' + o['Wire diameter'], 'Coil Ø' + diameter, o.Turns + ' turns', o['Free length'] || o['Leg angle']].filter(Boolean).join(' · ')
  }
  if (o['Strip thickness']) return 'Strip ' + o['Strip thickness'] + ' × ' + o['Strip width'] + ' · ' + o.Turns + ' turns'
  const field = mountedField(v)
  const size = Object.entries(v.options).filter(([k]) => k !== field).map(([,value]) => value).join(' × ')
  return [size,v.mountLabel].filter(Boolean).join(' · ')
}
export const driveGroups = ['motion/gear-drives', 'motion/belt-drives', 'motion/chain-drives']
export const isDrive = (item: Part) => item.source === 'Assembly' && driveGroups.includes(item.group)

// Thumbnail buttons and the type menu must offer the same parts. Keep tools
// and standalone components out of the assembly and fastener selectors.
export function typeChoices(items: Part[], item: Part) {
  if (isDrive(item)) return driveGroups.flatMap(group => items.filter(p => p.group === group && isDrive(p)))
  if (item.id === 'timing-pulley' || item.group === 'motion/pulleys')
    return items.filter(p => p.id === 'timing-pulley' || p.group === 'motion/pulleys')
  if (item.group === 'fastening/screws') return items.filter(p => p.group === item.group)
  return items.filter(p => p.group === item.group && p.family === item.family && !isDrive(p))
}

// Both the configurator and related cards use these mating dimensions.
// A field can be a configuration choice on one part and a seat dimension on the other.
type Interface = [string, string, ...(string | [string,string])[]]
const pairings: Interface[] = [
  ['linear-shaft','linear-bearing-block',['Diameter','Bore']],
  ['sk-shaft-support','linear-shaft',['Bore','Diameter']],
  ['shf-shaft-support','linear-shaft',['Bore','Diameter']],
  ['kp-pillow-block','round-shaft',['Bore','Diameter']],
  ['kfl-flange-unit','round-shaft',['Bore','Diameter']],
  ['t8-two-hole-nut','t8-two-hole-drive','Thread'],
  ['t8-flange-nut','t8-screw-drive','Thread'],
  ['grooved-pin','crescent-ring',['Diameter','Shaft diameter']],
  ['flat-belt','flat-belt-pulley','Pitch diameter'],
  ['v-belt','v-groove-pulley','Pitch diameter'],
  ['round-belt','round-belt-pulley','Pitch diameter'],
  ['metric-cable-gland','gland-locknut','Nominal'],
  ['slotted-wiring-duct','duct-cover','Width'],
  ['slotted-wiring-duct','duct-end-cap','Width','Height'],
  ['inductive-sensor','sensor-angle-bracket','Panel hole'],
  ['rectangular-reservoir','reservoir-lid','Length','Width','Length pitch','Width pitch','Mounting hole'],
  ['pin-header','socket-header','Pitch'],
  ['angled-pin-header','socket-header','Pitch'],
  ['round-tube','round-tube-plug',['Diameter','Tube diameter'],['Wall','Tube wall']],
  ['square-tube','square-tube-plug',['Width','Tube width'],['Wall','Tube wall']],
  ['rectangular-tube','rectangular-tube-plug',['Width','Tube width'],['Height','Tube height'],['Wall','Tube wall']],
  ['round-tube','round-sleeve-cap',['Diameter','Tube diameter']],
  ['square-tube','square-sleeve-cap',['Width','Tube width']],
  ...['fan-ring-grille','fan-angle-mount','fan-gasket','fan-spacer','fan-duct-flange','fan-slat-grille',
      'fan-duct-reducer','fan-adapter-plate'].map((accessory): Interface =>
    ['axial-fan',accessory,'Fan size','Hole pitch','Hole diameter']),
]
const dimension = (v:Variant,key:string) => v.options[key] || v.seat[key]
function clipFits(led: Variant, clip: Variant) {
  // The cathode is 1 mm shorter than the nominal lead length.
  return led.options.Diameter === clip.options.Diameter &&
    led.seat['Flange diameter'] === clip.seat['LED flange'] &&
    parseFloat(led.options['Lead length']) - 1 > parseFloat(clip.specs['Overall length'])
}

export function matingParts(items: Part[], item: Part, variant: Variant): Result[] {
  const matches: Result[] = []
  if (item.id === 'through-hole-led' || item.id === 'led-panel-clip') {
    const led = item.id === 'through-hole-led'
    const other = getItem(items,led ? 'led-panel-clip' : 'through-hole-led')
    const match = other?.variants.find(v => led ? clipFits(variant,v) : clipFits(v,variant))
    if (other && match) matches.push({item:other,variant:match})
  }
  if (item.family === 'stepper' || item.id === 'stepper-bracket') {
    const mate = items.find(p => (item.family === 'stepper' ? p.id === 'stepper-bracket' : p.family === 'stepper') &&
      p.variants.some(v => v.options.Motor === variant.options.Motor))
    if (mate) matches.push({item:mate, variant:matchingVariant(mate,{Motor:variant.options.Motor})})
  }
  if (variant.seat['Tie width']) {
    const tie = getItem(items,'cable-tie')
    const fit = tie?.variants.find(v => v.options.Width === variant.seat['Tie width'] &&
      parseFloat(v.options.Width) < parseFloat(variant.options['Slot width']) &&
      parseFloat(v.options.Thickness) < parseFloat(variant.seat['Slot height']))
    if (tie && fit) matches.push({item:tie,variant:fit})
  }
  for (const [a,b,...fields] of pairings) {
    if (item.id !== a && item.id !== b) continue
    const other = getItem(items,item.id === a ? b : a)
    const match = other?.variants.find(v => fields.every(field => {
      const [left,right] = typeof field === 'string' ? [field,field] : field
      const size = dimension(variant,item.id === a ? left : right)
      return size && dimension(v,item.id === a ? right : left) === size
    }))
    if (other && match) matches.push({item:other,variant:match})
  }
  return matches
}

// Resolve only choices emitted by the static catalog. Never use raw URL
// fragments as file paths, including when opening a saved configuration.
export function mountedVariant(variant: Variant, value?: string): Variant {
  if (!value || !variant.shafts) return variant
  const [port,type,size] = value.split('-')
  const seat = variant.shafts.find(s => s.port === port)
  const profile = seat?.profiles.find(p => p === type)
  const diameter = seat?.diameters.find(d => String(d) === size)
  if (!seat || !profile || !diameter || !available(profile,diameter) ||
      [port,type,size].join('-') !== value) return variant
  const title = titles[profile]
  const dimension = profile === 'hex' ? measure(profile,size) : size + ' mm'
  const mountLabel = seat.label + ' · ' + title + ' ' + measure(profile,size)
  const model = variant.model.split('/').slice(0,2).join('/') + '/mounts/' + variant.id + '/' + value + '.sc'
  const fit: Values = {...variant.seat, [seat.field]:dimension, 'Bore type':title}
  for (const key of ['Keyseat width','Keyseat depth','Keyseat direction']) delete fit[key]
  const specs = {...variant.specs}
  const field = mountedField({...variant, mount:value})
  if (field && variant.options[field]) specs[field] = dimension
  // Gear hubs retain their wall thickness. Adapter blanks have a fixed OD.
  for (const group of [fit,specs]) if (group['Hub diameter'] && seat.field !== 'Bore') {
    group['Hub diameter'] = Number((parseFloat(group['Hub diameter']) + diameter - seat.nominal).toFixed(3)) + ' mm'
  }
  const extra = hasKey(profile) ? ['ShaftKeyWidth','ShaftKeyDepth'] : profile === 'd' ? ['ShaftFlatDepth'] : []
  const edit = variant.edit && {...variant.edit, names:[...variant.edit.names,...extra], example:seat.bore + ' = ' + size + ' mm'}
  return {...variant, model, mount:value, mountLabel, seat:fit, specs, edit, published:variant.mountsPublished}
}

// Some assemblies use a tooth count to select their ratio. Both controls
// point to the same native design so the other selection always follows.
export function driveChoices(item: Part, variant: Variant): Values {
  const {options, specs} = variant
  if (!isDrive(item) || options.Ratio || !specs.Ratio) return options
  if (item.variants.every(v => v.specs.Ratio === specs.Ratio)) return options
  return {Module: options.Module, Ratio: specs.Ratio, ...options}
}

export function driveSizes(item: Part, variant: Variant, key: string) {
  // Show only widths that leave the selected module unchanged.
  const variants = key === 'Face width'
    ? item.variants.filter(v => v.options.Module === variant.options.Module)
    : item.variants
  return sizes(variants.map(v => driveChoices(item, v)[key]))
}
export const inGroup = (p: Part, group: string) => !group || p.group === group || p.group.startsWith(group + '/')
// The two-segment form also covers bookmarks saved before kits were tracked.
export const ref = (p: Part, v: Variant, kit = false, inside = false) => p.id + '/' + v.id +
  (inside && v.insideModel ? '/inside' : v.mount ? '/' + v.mount : kit && v.kitModel ? '/kit' : '')
export const getItem = (items: Part[], key: string) => items.find(p => p.id === key)
export function resolve(items: Part[], key: string): Result | undefined {
  const [part, size, extra] = key.split('/')
  const item = getItem(items, part)
  const variant = item?.variants.find(v => v.id === size)
  if (item && variant) return {item, variant:mountedVariant(variant,extra),
    kit: extra === 'kit' && !!variant.kitModel, inside: extra === 'inside' && !!variant.insideModel}
}
export const href = (params: Params) => '#' + new URLSearchParams(
  Object.entries(params).filter(([, value]) => value)
).toString()
export const route = (p: Part, v: Variant = p.variants[0], kit = false, inside = false) =>
  ({part: p.id, size: v.id, kit: kit && v.kitModel ? 'yes' : '', mount:v.mount || '',
    inside: inside && v.insideModel ? 'yes' : ''})
export function solidcraft(path:string, localEditor=false, base=window.location.href) {
  const url = new URL(path, base)
  if (localEditor && url.origin === new URL(base).origin) {
    return url.origin + '/solidcraft/?open=' + encodeURIComponent(url.pathname)
  }
  return url.protocol === 'https:' ? 'https://app.solidcraft.io/?open=' + encodeURIComponent(url.href) : undefined
}

// Drive ratios are specified as input revolutions : output revolutions.
// Use the pitch circumference before rounding to get linear speed in mm/s.
export function driveSpeed(variant: Variant, rpm: number) {
  const {options, specs} = variant
  const ratio = options.Ratio || specs.Ratio
  const [input, output] = ratio ? ratio.split(':').map(Number) : []
  const speed = ratio ? rpm * output / input :
    Math.PI * parseFloat(options.Module) * Number(options['Pinion teeth']) * rpm / 60
  return Number.isFinite(speed) && speed >= 0 ? speed : null
}

export function lineSpeed({options, specs}: Variant, rpm: number) {
  const step = parseFloat(options.Pitch)
  // A chain moves by one pitch per tooth, not the pitch-circle arc length.
  const travel = step ? step * Number(specs['Input teeth']) : Math.PI * parseFloat(options['Input diameter'])
  const metresPerSecond = rpm * travel / 60000
  return Number.isFinite(metresPerSecond) && metresPerSecond >= 0 ? metresPerSecond : null
}

export function matchingVariant(item: Part, preferred: Values, changed?: string) {
  // Preserve earlier dimensions when later choices are constrained by them.
  let possible = item.variants
  const drive = isDrive(item)
  const priority = drive ? ['Module', 'Pitch', 'Ratio'] : []
  for (const key of [changed, ...priority, ...Object.keys(preferred)]) {
    if (!key || !preferred[key]) continue
    const matches = possible.filter(v => (drive ? driveChoices(item, v)[key] :
      item.family === 'bearing' && bearingKeys.includes(key) ? v.specs[key] : v.options[key]) === preferred[key])
    if (matches.length) possible = matches
  }
  return possible[0]
}

export const bearingFilters = ['bore','outside','width']
export function robotSupply(p: Part) {
  if (p.card) return p.card.supply
  if (!(p.operation || p.robotAxes) || !p.bom?.length) return
  return p.bom.length === 1 && p.bom[0].quantity === 1 ? 'Complete unit' : 'Build from parts'
}

// Both the compact index and the full catalog use these exact card labels.
export function cardLabels(part: Part) {
  if (part.card) return part.card.labels
  if (part.machine) return [part.machine.application, part.machine.area]
  const supply = robotSupply(part)
  const inputs = part.operation?.axes.filter(a=>!a.driver).length || part.robotAxes?.length
  if (supply && inputs) return [supply, inputs + (inputs === 1 ? ' input' : ' inputs')]
  const bores = part.family === 'bearing' ? part.variants.map(v => parseFloat(v.specs.Bore)) :
    part.group === 'motion/shaft-supports' ? part.variants.map(v => parseFloat(v.options.Bore)) :
    part.family === 'retaining-ring' ? part.variants.map(v => parseFloat(Object.values(v.options)[0])) : []
  const labels = [part.standard || part.source]
  if (bores.length) {
    const prefix = part.variants[0].options['Ring size'] ? 'E' : 'Ø'
    labels.push(prefix + Math.min(...bores) + '–' + Math.max(...bores) + ' mm')
  }
  labels.push(part.variants.length + (part.variants.length === 1 ? ' size' : ' sizes'))
  return labels
}

export const filterNames = ['source', 'supply', 'inputs', 'standard', 'thread', 'diameter', 'length', ...bearingFilters, 'groove', 'wire', 'material', 'module', 'ratio', 'pitch', 'motor', 'cutout', 'wall', 'fan', 'hose', 'tube', 'package']
export const filterValue = (p: Part, v: Variant, key: string) => {
  if (key === 'source') return p.source
  if (key === 'supply') return robotSupply(p)
  if (key === 'inputs') return (p.operation?.axes.filter(a=>!a.driver) || p.robotAxes)?.length.toString()
  if (key === 'standard') return p.standard
  if (key === 'motor') return v.options.Motor
  if (key === 'cutout') return v.options['Panel hole'] || v.seat['Panel hole']
  if (key === 'fan') return v.options['Fan size'] || (p.id === 'radial-blower' ? v.options.Width : undefined)
  if (key === 'hose') return v.options['Hose ID']
  if (key === 'tube') return v.options['Tube OD']
  if (key === 'package') return v.options.Package
  if (key === 'wall') return v.options.Wall || v.options['Tube wall']
  if (key === 'bore' && v.options.Bore) return v.options.Bore
  if (key === 'thread') return v.options.Thread || v.options['Screw size']
  if (key === 'diameter' && p.family === 'stepper') return v.options['Shaft diameter']
  if (key === 'diameter') return v.options.Diameter || v.specs['Shoulder diameter'] ||
    (p.family === 'retaining-ring' ? v.options['Shaft diameter'] || v.options['Bore diameter'] : undefined)
  if (key === 'groove') return p.family === 'retaining-ring' ? v.seat['Groove diameter'] : undefined
  if (key === 'wire') return p.family === 'spring' ? v.options['Wire diameter'] : undefined
  if (key === 'length') return v.options.Length || v.options['Shoulder length'] || v.options['Free length'] || v.options['Body length']
  if (bearingFilters.includes(key)) return p.family === 'bearing' ? v.specs[bearingKeys[bearingFilters.indexOf(key)]] : undefined
  if (key === 'module') return v.options.Module
  if (key === 'pitch') return v.options.Pitch || v.specs['Lead per turn']
  if (key === 'ratio') return v.options.Ratio || v.specs.Ratio
  return v.specs.Material
}

const foldUnits = (s: string) => s.normalize('NFC').toLowerCase().replace(/['’ʼ]/g, '')
  .replace(/(?<!\p{L})(?:nema|нема)[\s-]*(?=\d)/gu,'nema')
  .replace(/\bdin\s*35(?=\s*[×xх]\s*7[.,]5)/g,'din rail 35')
  .replace(/\b(sk|shf|kp|kfl|bk|bf|hgr|hgh|mgnr?|sfnu|sfu)[\s-]+(?=\d)/g,'$1')
  .replace(/(?<![\p{L}\d])[тt]\s*8\s*(?:lead|хід|x|х|×)\s*([248])\b(?:\s*(?:ø|⌀|d)\s*8\b)?(?:\s*l\s*(?=\d))?/gu,'t8 $1 ')
  .replace(/(?<![\p{L}\d])[тt]\s*8\b/gu,'t8')
  .replace(/\b(nu|hk|axk|lmf?|ge|ucfl|f)\s*[-‐‑–]?\s*(\d+)\s*(uu|es|e|zz|2z|2rs)?\b/g, '$1$2$3 ')
  .replace(/(\d)\s*[-‐‑–]?\s*(zz|2z|2rs)\b/g, (_, n, suffix) => n + (suffix === '2z' ? 'zz' : suffix))
  .replace(/(?<!\p{L})[eе][ -]?(?:clips?|rings?|type|типу|кліпс[аи]?)(?!\p{L})/gu, 'eclip')
  .replace(/\bjis\s*b\s*(?=2804\b)/g, 'jisb')
  .replace(/\bdin\s*7993\s*([ab])\b/g, 'din7993$1')
  .replace(/\btr\s+(?=\d)/g,'tr')
  .replace(/\bu[\s-]*bolts?\b/g,'ubolt')
  .replace(/(?<!\p{L})[тt][\s-]+(?:паз|slot)s?(?!\p{L})/gu, 'tslot')
  .replace(/\bv[\s-]+belt/g, 'vbelt')
  .replace(/(?<!\p{L})[мm]\s*(?=\d)/gu, 'm').replace(/ø\s*(?=\d)/g, '')
  .replace(/(\d),(?=\d)/g, '$1.').replace(/(iso|din)\s+(?=\d)/g, '$1')
  // Keep a standard's part number in the same token so it cannot match a thickness.
  .replace(/\b((?:iso|din)\d+)\s*[-‐‑–]\s*(\d+)/g, '$1.$2')
  .replace(/(\d)\s*(mm|мм)(?!\p{L})/gu, '$1')
const normalize = (s: string) => foldUnits(s).replace(/(\d)\s*[xх×]\s*(?=\d)/g, '$1 ')
  .replace(/(\d)\s*:\s*(?=\d)/g, '$1:').replace(/[^\p{L}\d.:]+/gu, ' ').trim()

// The two numbers in a fastener size are ordered. Neither a standard suffix
// nor a head or shoulder diameter can satisfy the requested length.
function fastenerSize(query: string) {
  const pair = foldUnits(query).match(/(?<![\p{L}\d.])(m?)(\d+(?:\.\d+)?)\s*[xх×]\s*(\d+(?:\.\d+)?)(?![\p{L}\d.])/u)
  if (!pair) return
  const metric = pair[1], diameter = Number(pair[2]), length = Number(pair[3])
  return ({options, specs}: Variant) => {
    const nominal = metric ? (options.Thread || options['Screw size'])?.slice(1)
      : options.Diameter || specs['Shoulder diameter']
    return parseFloat(nominal) === diameter &&
      parseFloat(options.Length || options['Shoulder length']) === length
  }
}

function gearTerms(v: Variant) {
  const module = parseFloat(v.options.Module)
  const pitch = parseFloat(v.options.Pitch || v.specs['Lead per turn'])
  const teeth = Object.entries({...v.options, ...v.specs})
    .filter(([key]) => /(^| )teeth$/i.test(key)).map(([,count]) => 'z' + count)
  const size = module ? ['module', 'модуль', 'm' + module, 'м' + module] :
    pitch ? ['pitch', 'крок', 'p' + pitch] : [v.id]
  return [...size, ...teeth, v.specs.Ratio].join(' ')
}

const fanSide = (v: Variant) => parseFloat(v.options['Fan size'] || v.options.Width)
const fanModel = (id: string) => id === 'axial-fan' || id === 'radial-blower'

const groupTerms: Record<string,string> = {
  'cnc/machines/lasers':'лазерний гравер гравіювання різак лазер різання laser engraver graver cutter',
  'cnc/machines/mills':'фрезер фрезерний верстат фрезерування milling machine',
  'cnc/machines/fixtures':'поворотний стіл ділильна головка лінійна вісь вузол фрезер',
  'cnc/machines/edm':'дротяний електроерозійний електроерозійна різка натяг подача дроту проволки',
  'cnc/machines/openprinters':'відкритий 3д принтер 3d printer друк',
  'cnc/machines/closedprinters':'закритий 3д принтер 3d printer друк',
  'robotics/grippers':'robot gripper fingers захват затискач захоплювач пальці пневматичний',
  'robotics/robots':'industrial robot arm manipulator маніпулятор промисловий робот',
  'robotics/mobile':'mobile robot agv amr шасі мобільний робот колесо',
  'robotics/axis':'cartesian linear axis gantry лінійна вісь портал декартовий',
  'robotics/tools':'robot end effector робочий орган оснастка інструмент',
  'robotics/modules':'robot arm manipulator маніпулятор робототехніка',
  'robotics/robot-drives/rotary':'robot positioner wrist позиціонер поворотний привід зап’ястя',
  'robotics/robot-drives/joint-motors':'robot gearbox передача робототехніка редуктор',
  'cnc/sensors':'датчики чпу чпк автоматизація',
  'cnc/locating':'базування фіксатори верстат оснащення',
  'cnc/tooling':'оснастка оснащення верстата чпу чпк',
  'cnc/drill-jigs':'кондуктори свердління втулки',
  'cnc/workholding':'притиски затискачі заготовок',
  'fastening/rivets':'заклепки заклепок клепання',
  'fastening/board-hardware':'стійки кріплення плат',
  'enclosures/ventilation':'вентиляція решітки охолодження',
  'enclosures/fan-mounts':'вентилятори кулери обдув охолодження',
  'enclosures/frame-brackets':'кронштейни профіль каркас',
  'enclosures/joining-plates':'пластини для профілю каркас',
  'enclosures/end-caps':'заглушки труби профілі',
  'mechanisms/controls':'ручки руків’я фіксація',
  'mechanisms/handwheels':'маховики обертання ручний привід',
  'electronics/boards':'друковані плати електроніка макетування',
  'electronics/packages':'компоненти електроніка радіодеталі',
  'electronics/connectors':'роз’єми для плат гребінки конектори',
  'electronics/cooling':'радіатори охолодження електроніки',
  'wiring/terminals':'кабельні наконечники клеми обтиск',
  'wiring/cable-entry':'кабельні вводи гермовводи',
  'wiring/wire-routing':'кабельні канали укладання проводів',
  'wiring/distribution':'розподіл живлення електромонтаж',
  'fluid/hose-barbs':'штуцери фітинги для шлангів',
  'fluid/socket-fittings':'фітинги для труб трубопровід',
  'fluid/flanges':'фланці трубопровід',
  'fluid/tanks':'ємності баки рідина',
  'cnc/steppers':'крокові двигуни кроковики 3d принтер чпу чпк',
  'motion/shaft-supports':'опори валів кріплення вала',
  'enclosures/sections':'профілі для рами профіль конструкційний',
  'enclosures/panel-parts':'панельні компоненти електроніка корпус приладу',
  'enclosures/feet':'ніжки опори для корпусу віброізоляція',
  'cnc/rails':'cnc чпу чпк напрямна 3d printer верстатні профілі',
  'cnc/fittings':'cnc чпу чпк фрезер кріплення профілю',
  'cnc/printing':'3d printer 3д принтер принтери хотенд',
  'cnc/pneumatics':'пневматика автоматизація чпу pneumatic',
  'motion/friction-drives':'фрикційні передачі friction drive',
  'mechanisms/kinematic':'механізм механізми кінематика кінематичні механізми',
  'fastening/inserts':'вставка вставки різьбові різьбова втулки',
  'fastening/magnets':'магніт магніти магнітів неодимові магніти',
  'fastening/shims':'регулювальні прокладки шайби',
  'fastening/threaded-rods':'різьбові шпильки шпилька стрижні',
  'motion/pulleys':'шків шківи шківів',
  'motion/lead-screws':'ходові гвинти ходових гвинтів трапецеїдальна різьба',
  'motion/rollers':'ролик ролики роликів',
  'motion/reducers':'редуктор редуктори редукторів',
  'motion/clutches':'зчеплення фрикційне',
  'motion/chain-components':'ланцюг ланцюги роликовий ланцюг',
  'enclosures/framing':'рама каркас',
  'enclosures/handles':'ручка ручки',
  'sealing/profiles':'ущільнювачі ущільнення',
  'sealing/static':'ущільнення ущільнювачі прокладки',
}

// Browsing uses catalog order and the first configuration of each part. Only
// normalize every size and designation when a search or filter needs them.
export function createCatalogQuery(catalog: Catalog) {
  let index: ReturnType<typeof createIndex> | undefined
  return (params: Params): Result[] => {
    if (params.q || filterNames.some(key => params[key])) {
      index ??= createIndex(catalog)
      return search(index, params)
    }
    return catalog.items.filter(item => inGroup(item, params.group))
      .map(item => ({item, variant:item.variants[0]}))
  }
}

export function createIndex({items, groups}: Catalog) {
  return items.map(item => {
    const names = groups.filter(g => inGroup(item, g.id)).map(g => g.name)
    const title = normalize([item.name, item.standard, item.order, ...item.keywords, item.head, item.id].join(' '))
    const stock = item.family === 'machine-stock'
    const reference = stock ? normalize([item.standard,item.order].join(' ')) : ''
    const aliases = item.family === 'bearing' ? 'підшипник підшипники підшипників вальниця вальниці' :
      item.family === 'retaining-ring' ? 'retaining ring circlip snap rings стопорне кільце стопорні кільця стопорних кілець стопорное кольцо' +
        (item.id.endsWith('e-clip') ? ' eclip е подібні е кільця е образное' : '') :
      item.family === 'spring' ? 'spring springs пружина пружини пружин пружины' :
      item.family === 'shaft' ? 'вал вали валів shaft shafts' :
      item.family === 'nut' ? 'гайка гайки гайок' + (item.group !== 'fastening/nuts' || item.id === 't-slot-nut' ? '' : ' шестигранна') :
      item.family === 'washer' ? 'шайба шайби шайб' :
      item.family === 'pin' ? 'штифт штифти штифтів' :
      item.family === 'set-screw' ? 'установний гвинт установчий гвинт установчі гвинти стопорні гвинти гужон без головки' :
      item.group === 'fastening/screws' ? 'гвинт гвинти гвинтів болт болти' :
      item.family === 'plastic-screw' ? 'самонаріз саморізи шурупи для пластику для 3д друку 3d друкованих деталей self tapping' :
      item.group === 'motion/differentials' ? 'диференціал диференціали диференціалів диференціала' :
      item.group === 'motion/couplings' ? 'муфта муфти муфт муфты з’єднання валів' :
      item.group === 'motion/adapters' ? 'адаптер адаптери адаптерів перехідник перехідники перехідників переідники переідників' :
      item.group === 'motion/linear-guides' ? 'направляюча направляючі направляючих напрямна напрямні напрямних' :
      item.group === 'motion/gears' ? 'шестерні шестерня зубчасті колеса' :
      item.group === 'motion/gear-drives' ? 'зубчасті передачі зубчаста передача' :
      item.group === 'motion/belt-drives' ? 'пасова передача пасові передачі ремінна передача пас ремінь' :
      item.group === 'motion/chain-drives' ? 'ланцюгова передача ланцюгові передачі ланцюг зірочки' : ''
    const common = normalize([title, item.source, ...names, aliases, groupTerms[item.group.replace('cnc/machine-parts/', 'cnc/machines/')],
      item.machine && item.id.endsWith('-mini') ? 'малий маленький компактний small' : '',
      item.machine && item.id.endsWith('-large') ? 'великий великоформатний large' : '',
      item.id === 'linear-bearing-block' ? 'лінійні підшипники підшипників' : '',
      item.id === 'kfl-flange-unit' ? 'flanged bearings фланцеві підшипники фланцевих підшипників' : ''].join(' '))
    const variants = item.variants.map(variant => ({
      variant,
      dimensions: normalize([gearTerms(variant), ...Object.values(variant.options),
        fanModel(item.id) ? String(fanSide(variant)) + parseFloat(variant.options.Depth) : '',
        item.id === 'inductive-sensor' ? 'm' + parseFloat(variant.options.Diameter) : '',
        item.group === 'wiring/cable-entry' && variant.options.Nominal ? 'm' + parseFloat(variant.options.Nominal) : '',
        item.family === 'bearing' ? bearingEnvelope(variant) : '', variant.specs['Shoulder diameter'],
        variant.options['Ring size'] && 'E' + variant.options['Ring size'],
        variant.specs.Drive, variant.specs.Material].join(' ')),
      specs: normalize([...Object.values(variant.specs),...(stock ? Object.values(variant.seat) : [])].join(' ')),
    }))
    return {item, name:normalize(item.name), title, common, variants, reference}
  })
}

export function search(index: ReturnType<typeof createIndex>, params: Params): Result[] {
  const query = normalize(params.q || '')
  const tokens = query.split(/\s+/).filter(Boolean)
  const size = fastenerSize(params.q || '')
  const envelope = foldUnits(params.q || '').match(/(?<![\p{L}\d.])(\d+(?:\.\d+)?)\s*[xх×]\s*(\d+(?:\.\d+)?)(?:\s*[xх×]\s*(\d+(?:\.\d+)?))?/u)
  const screwLead = foldUnits(params.q || '').match(/\b(tr\d+|t8)\s*(?:[xх×]\s*)?(\d+)\b/u)
  const filters = filterNames.filter(key => params[key])
  const flangeBearing = tokens.some(t => t === 'flange' || t === 'flanged') &&
    tokens.some(t => t === 'bearing' || t === 'bearings') && !tokens.includes('plain')
  const hits = (where: string, token: string) => token === 'led' || token === 'dc' || /^([mмzp]?\d+(\.\d+)?(:\d+(\.\d+)?)?)$/.test(token) ?
    where.split(' ').includes(token) : where.includes(token)
  const list = []
  for (const {item, name, title, common, variants, reference} of index) {
    if (!inGroup(item, params.group)) continue
    // A printer can list several unrelated lengths and step counts. Match
    // a lead-screw designation as one unit, and a work envelope in XYZ order.
    if ((item.machine || item.family==='machine-stock') && screwLead &&
        (!(' '+title+' ').includes(' '+screwLead[1]+' '+screwLead[2]+' ') ||
          tokens.some(t=>/^\d+(?:\.\d+)?$/.test(t) && !hits(title,t)))) continue
    if (flangeBearing && item.family !== 'bearing' && item.id !== 'kfl-flange-unit') continue
    const terms = tokens.filter(term => !hits(common, term))
    // An ordered three-dimensional query must not match a two-dimensional
    // part just because the first and last numbers happen to be identical.
    const indicator = item.id === 'through-hole-led' || item.id === 'led-panel-clip'
    const ledSize = indicator && terms.length === 1 && item.variants.some(v => normalize(v.options.Diameter) === terms[0])
    const checkSize = item.machine && envelope ? () => {
      const dims = item.machine!.area.match(/\d+(?:\.\d+)?/g) || []
      return envelope.slice(1).every((n,i)=>!n || Number(dims[i])===Number(n))
    } : ledSize ? (v: Variant) => normalize(v.options.Diameter) === terms[0] :
      fanModel(item.id) && envelope ? (v: Variant) =>
        Number(envelope[1]) === fanSide(v) &&
        (envelope[3] ? fanSide(v) === Number(envelope[2]) && Number(envelope[3]) === parseFloat(v.options.Depth)
          : fanSide(v) === Number(envelope[2]) || Number(envelope[2]) === parseFloat(v.options.Depth)) :
      item.id === 'square-tube' && envelope && envelope[3] ?
      (v: Variant) => Number(envelope[1]) === Number(envelope[2]) &&
        parseFloat(v.options.Width) === Number(envelope[1]) && parseFloat(v.options.Wall) === Number(envelope[3]) :
      item.family === 'bearing' && envelope ?
      (v: Variant) => bearingKeys.every((key,i) => !envelope[i+1] || parseFloat(v.specs[key]) === Number(envelope[i+1])) :
      envelope && (envelope[3] || item.group === 'fastening/magnets' || item.group === 'fastening/shims' || item.id === 'panel-dc-jack') ?
        (v: Variant) => envelope.slice(1).every((n,i) => !n || parseFloat(Object.values(v.options)[i]) === Number(n)) :
      inGroup(item, 'fastening') ? size : undefined
    const candidates = filters.length || checkSize ? variants.filter(({variant}) =>
      (!checkSize || checkSize(variant)) && filters.every(key => filterValue(item, variant, key) === params[key])) : variants
    const exact = candidates.find(({dimensions}) => terms.every(term => hits(dimensions, term)))
    // Keep a nominal M6 × 20 query tied to a screw length, never a head dimension.
    const match = exact || candidates.find(({variant, dimensions, specs}) =>
      !variant.options.Thread && item.family !== 'plastic-screw' && terms.every(term => hits(dimensions, term) ||
        (!term.includes(':') && hits(specs, term))))
    if (match) {
      // A shielded 608ZZ and a flanged F608ZZ share a suffix, not a designation.
      const number = match.variant.options['Bearing number']
      const designation = number && (' '+query+' ').includes(' '+normalize(number)+' ')
      // Prefer the exact catalog size over a fixed machine component that
      // happens to use it. An order code can still select the supplier part.
      const standardSize = inGroup(item,'fastening') && tokens.some(t=>/^(?:iso|din)\d/.test(t) && hits(title,t))
      const direct = designation || standardSize && exact
      const order = query && reference && tokens.every(t=>hits(reference,t))
      list.push({item, variant: match.variant, score: tokens.filter(t => hits(title, t)).length * 2 +
        Number(!!exact) + (name === query ? 2 : 0) + (direct ? tokens.length*2+3 : order ? 3 : 0)})
    }
  }
  return list.sort((a, b) => b.score - a.score)
}
