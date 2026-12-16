import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { strFromU8, strToU8, unzipSync, zipSync } from 'fflate'
import { available, keyFit, measure, titles } from '../src/shaft-profiles.mjs'
import { shaftTargets } from './shaft-targets.mjs'
import { addShaftProfile } from './shaft-profile.mjs'

// Change one seat at a time. All other shafts and the drive ratio stay at the
// selected configuration. Only the selected hole and its mating profile change.
const positions = {
  InputBore: ['input','Input','Input bore'],
  DriverBore: ['input','Input','Input bore'],
  MiddleBore: ['middle','Intermediate','Intermediate bore'],
  OutputBore: ['output','Output','Output bore'],
  DrivenBore: ['output','Output','Output bore'],
  SideBore: ['both','Both side gears','Side bore'],
  SunBore: ['sun','Sun gear','Sun bore'],
  Bore: ['hub','Hub','Shaft diameter'],
}
const singles = {
  'dial-knob': ['hub','Dial','Bore'],
  'encoder-disc': ['hub','Disk','Bore'],
  'tread-wheel': ['hub','Hub','Bore'],
  'flange-hub-adapter': ['hub','Hub','Bore'],
  'shaft-extension-adapter': ['hub','Socket','Bore'],
  'worm-gear-drive': ['wheel','Worm wheel','Wheel bore'],
  'rack-and-pinion': ['pinion','Pinion','Shaft diameter'],
  'internal-gear-pair': ['pinion','Pinion','Pinion bore'],
  'miter-gear-pair': ['both','Both gears','Shaft diameter'],
}

export function shaftPorts(id, variant, sizes) {
  return Object.keys(positions).filter(bore => variant.edit.names.includes(bore)).map(bore => {
    const [port,label,field] = singles[id] ||
      (bore === 'Bore' && variant.options.Bore && !variant.seat['Shaft diameter'] ?
        ['hub','Hub','Bore'] : positions[bore])
    const nominal = parseFloat(variant.seat[field] || variant.options[field])
    if (!(nominal > 0)) throw new Error('Missing bore for ' + id + '/' + variant.id)
    // Stay within the original bore envelope and keep the static site small.
    const diameters = sizes.filter(d => d <= nominal).slice(-3)
    const profiles = Object.keys(titles).filter(profile => diameters.some(d => available(profile,d)))
    return {port,label,field,bore,nominal,diameters,profiles}
  })
}

// Leave the full hub, web and relief dimensions intact. A small circular
// pilot lies completely inside the finished cut. Existing edge treatments on the
// pilot disappear when the final bore is cut.
function pilot(doc, bore) {
  const inner = [bore+'/2', '('+bore+')/2', bore+'/2+Break', bore+'/2+Chamfer']
  function visit(obj) {
    for (const [key,value] of Object.entries(obj)) {
      if (typeof value === 'string' && inner.includes(value.replaceAll(' ',''))) {
        obj[key] = value.replace(bore, '('+bore+' * 0.5)')
      } else if (value && typeof value === 'object' && !JSON.isRawJSON(value)) visit(value)
    }
  }
  for (const feature of doc.features) {
    if (feature.type === 'cylinder' && feature.operation === 'cut') visit(feature)
    if (feature.type === 'sketch' && feature.name.includes('profile')) visit(feature)
    if (feature.type === 'sketch' && feature.name.endsWith(' section')) visit(feature)
  }
  // Native spur wheels constrain a sketched diameter before the module scale.
  for (const p of doc.params) if (p.model && p.expr.startsWith(bore + ' / (Module /')) {
    p.expr = '(' + bore + ' * 0.5)' + p.expr.slice(bore.length)
  }
}

export function mountDocument(source, id, seat, profile, diameter, key) {
  // Config row identities are unsigned 64-bit integers. Keep the source tokens.
  const doc = JSON.parse(source, (_, v, ctx) => Number.isInteger(v) && !Number.isSafeInteger(v)
    ? JSON.rawJSON(ctx.source) : v)
  const {bore, label} = seat
  const parameter = doc.params.find(p => p.name === bore)
  const expr = diameter + ' mm'
  parameter.expr = expr
  const cfg = doc.configs
  const title = label + ' · ' + titles[profile] + ' ' + measure(profile, diameter)
  if (cfg) {
    const column = cfg.columns.findIndex(c => c.param === bore)
    const active = cfg.rows.find(r => r.name === cfg.active)
    if (column >= 0) active.cells[column] = expr
    cfg.active = active.name = title
  }
  doc.name += ' · ' + title
  if (id === 'spur-gear') {
    doc.features = doc.features.filter(f => f.name !== 'Parallel keyseat')
    doc.params = doc.params.filter(p => p.name !== 'KeyWidth' && p.name !== 'KeyDepth')
  }
  if (profile === 'round') return doc
  if (profile !== 'keyed') pilot(doc, bore)
  const targets = shaftTargets(id,doc,bore)
  if (!targets.length) throw new Error('Missing shaft target ' + id + '/' + bore)
  const {width:keyWidth,depth:keyDepth} = keyFit(profile,key)
  for (const target of targets) {
    // The Cardan set screws enter along +Y. Turn a flat toward the screw
    // while keeping any keyway at +X. The slotted end stays recessed 0.5 mm.
    if (target.lock && (profile === 'd' || profile === 'hex')) {
      target.angle = 90
      if (profile === 'd') {
        target.lock.base[1] = bore + ' / 2 - ShaftFlatDepth'
        target.lock.height = 'Outside / 2 - 0.5 mm - (' + target.lock.base[1] + ')'
      }
    }
    addShaftProfile(doc,{...target, profile, diameter, bore, keyWidth, keyDepth})
  }
  return doc
}

export function* mountChoices(variant) {
  for (const seat of variant.shafts) for (const diameter of seat.diameters) for (const profile of seat.profiles) {
    if (!available(profile,diameter)) continue
    yield {seat,diameter,profile,name:[seat.port,profile,diameter].join('-')}
  }
}

export function addMountJobs(items, output, jobs, root) {
  const shaft = items.find(p => p.id === 'round-shaft')
  if (!shaft) return
  const keys = new Map(items.find(p => p.id === 'keyed-shaft').variants.map(v => [parseFloat(v.options.Diameter),v.specs]))
  // A plain bearing journal may have no matching hex, D or keyed stock.
  // Every diameter in the mounting selector must support its full set of profiles.
  const profiles = items.filter(p => p.family === 'shaft' && p.id !== 'keyed-shaft')
  const sizes = [...new Set(shaft.variants.map(v => parseFloat(v.options.Diameter)))]
    .filter(d => (!available('keyed',d) || keys.has(d)) &&
      profiles.every(p => p.variants.some(v => parseFloat(v.options.Diameter) === d)))
    .sort((a,b)=>a-b)
  for (const {id, group, variants} of items) {
    if (!['motion/gears','motion/gear-drives','motion/belt-drives','motion/chain-drives','motion/differentials',
          'mechanisms/handwheels'].includes(group) &&
        !['flange-hub-adapter','shaft-extension-adapter','oldham-coupling','universal-joint',
          'jaw-coupling','disc-clutch','v-groove-pulley','round-belt-pulley','flat-belt-pulley',
          'roller-chain-sprocket','tread-wheel','dial-knob','encoder-disc'].includes(id)) continue
    for (const variant of variants) {
      const seats = shaftPorts(id,variant,sizes)
      if (!seats.length) continue
      variant.shafts = seats
      jobs.push(async () => {
        const folder = join(output,id,'mounts',variant.id)
        await mkdir(folder,{recursive:true})
        const file = join(root,group,variant.model.slice('data/'.length))
        const archive = unzipSync(await readFile(file))
        const source = strFromU8(archive['document.json'])
        for (const {seat,profile,diameter,name} of mountChoices(variant)) {
          const doc = mountDocument(source,id,seat,profile,diameter,keys.get(diameter))
          archive['document.json'] = strToU8(JSON.stringify(doc))
          const bytes = zipSync(archive,{level:6,mtime:new Date(2000,0,1)})
          await writeFile(join(folder,name + '.sc'),bytes)
        }
      })
    }
  }
}
