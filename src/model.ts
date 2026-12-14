export type Values = Record<string, string>
export interface Variant {
  id: string
  options: Values
  specs: Values
  seat: Values
  model: string
  preview: string
  seatModel?: string
  kitModel?: string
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
  description: string
  source: 'Custom' | 'Purchased' | 'Assembly'
  image: string
  keywords: string[]
  family?: string
  head?: string
  principle?: string
  application?: string
  variants: Variant[]
  bom?: {item: string, code: string, quantity: number}[]
}
export interface Catalog {
  items: Part[]
  groups: Group[]
  featured: string[]
}
export interface Result {
  item: Part
  variant: Variant
  kit?: boolean
}
export type Params = Record<string, string>
export const byNumber = new Intl.Collator('en', { numeric: true, sensitivity: 'base' }).compare
export const sizes = (values: string[]) => Array.from(new Set(values)).sort(byNumber)
export const describe = (v: Variant) => Object.values(v.options).join(' × ')
export const inGroup = (p: Part, group: string) => !group || p.group === group || p.group.startsWith(group + '/')
// The two-segment form also covers bookmarks saved before kits were tracked.
export const ref = (p: Part, v: Variant, kit = false) => p.id + '/' + v.id + (kit && v.kitModel ? '/kit' : '')
export const getItem = (items: Part[], key: string) => items.find(p => p.id === key)
export function resolve(items: Part[], key: string): Result | undefined {
  const [part, size, extra] = key.split('/')
  const item = getItem(items, part)
  const variant = item?.variants.find(v => v.id === size)
  if (item && variant) return {item, variant, kit: extra === 'kit' && !!variant.kitModel}
}
export const href = (params: Params) => '#' + new URLSearchParams(
  Object.entries(params).filter(([, value]) => value)
).toString()
export const route = (p: Part, v: Variant = p.variants[0], kit = false) =>
  ({part: p.id, size: v.id, kit: kit && v.kitModel ? 'yes' : ''})
export const solidcraft = (path: string) =>
  'https://app.solidcraft.io/?open=' + encodeURIComponent(new URL(path, window.location.href).href)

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

export function matchingVariant(item: Part, preferred: Values, changed?: string) {
  // Preserve earlier dimensions when later choices are constrained by them.
  let possible = item.variants
  for (const key of [changed, ...Object.keys(preferred)]) {
    if (!key || !preferred[key]) continue
    const matches = possible.filter(v => v.options[key] === preferred[key])
    if (matches.length) possible = matches
  }
  return possible[0]
}

export const filterNames = ['source', 'standard', 'thread', 'material', 'module', 'ratio']
export const filterValue = (p: Part, v: Variant, key: string) => {
  if (key === 'source') return p.source
  if (key === 'standard') return p.standard
  if (key === 'thread') return v.options.Thread || v.options['Screw size']
  if (key === 'module') return v.options.Module
  if (key === 'ratio') return v.options.Ratio || v.specs.Ratio
  return v.specs.Material
}

const normalize = (s: string) => s.normalize('NFC').toLowerCase().replace(/['’ʼ]/g, '')
  .replace(/(\d),(?=\d)/g, '$1.').replace(/(iso|din)\s+(?=\d)/g, '$1')
  .replace(/(\d)\s*[xх×]\s*(?=\d)/g, '$1 ').replace(/(\d)\s*(mm|мм)(?!\p{L})/gu, '$1')
  .replace(/(\d)\s*:\s*(?=\d)/g, '$1:').replace(/[^\p{L}\d.:]+/gu, ' ').trim()

function gearTerms(v: Variant) {
  if (!v.options.Module) return ''
  const module = parseFloat(v.options.Module)
  const teeth = Object.entries({...v.options, ...v.specs})
    .filter(([key]) => /(^| )teeth$/i.test(key)).map(([,count]) => 'z' + count)
  return ['module', 'модуль', 'm' + module, 'м' + module, ...teeth, v.specs.Ratio].join(' ')
}

export function createIndex({items, groups}: Catalog) {
  return items.map(item => {
    const names = groups.filter(g => inGroup(item, g.id)).map(g => g.name)
    const title = normalize([item.name, item.standard, ...item.keywords, item.head, item.id].join(' '))
    const aliases = item.group === 'motion/gears' ? 'шестерні шестерня зубчасті колеса' :
      item.group === 'motion/gear-drives' ? 'зубчасті передачі зубчаста передача' : ''
    const common = normalize([title, item.source, ...names, aliases].join(' '))
    const variants = item.variants.map(variant => ({
      variant,
      dimensions: normalize([variant.options.Module ? gearTerms(variant) : variant.id,
        ...Object.values(variant.options), variant.specs.Material].join(' ')),
      specs: normalize(Object.values(variant.specs).join(' ')),
    }))
    return {item, title, common, variants}
  })
}

export function search(index: ReturnType<typeof createIndex>, params: Params): Result[] {
  const tokens = normalize(params.q || '').split(/\s+/).filter(Boolean)
  const filters = filterNames.filter(key => params[key])
  const hits = (where: string, token: string) => /^([mмz]?\d+(\.\d+)?(:\d+(\.\d+)?)?)$/.test(token) ?
    where.split(' ').includes(token) : where.includes(token)
  const list = []
  for (const {item, title, common, variants} of index) {
    if (!inGroup(item, params.group)) continue
    const terms = tokens.filter(term => !hits(common, term))
    const candidates = filters.length ? variants.filter(({variant}) =>
      filters.every(key => filterValue(item, variant, key) === params[key])) : variants
    const exact = candidates.find(({dimensions}) => terms.every(term => hits(dimensions, term)))
    // Keep a nominal M6 × 20 query tied to a screw length, never a head dimension.
    const match = exact || candidates.find(({variant, dimensions, specs}) =>
      !variant.options.Thread && terms.every(term => hits(dimensions, term) ||
        (!term.includes(':') && hits(specs, term))))
    if (match) list.push({item, variant: match.variant, score: tokens.filter(t => hits(title, t)).length * 2 + Number(!!exact)})
  }
  return list.sort((a, b) => b.score - a.score)
}
