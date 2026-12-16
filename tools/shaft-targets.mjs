// In the native files, shaft features are built on local Z. The occurrence
// transform places the finished component, including its bore, in the assembly.
const parallel = {InputBore: ['Input pinion'], OutputBore: ['Output wheel']}
const belt = {InputBore: ['Driver'], OutputBore: ['Driven']}
const chain = {InputBore: ['Input sprocket'], OutputBore: ['Output sprocket']}
const bevel = {DriverBore: ['Driver'], DrivenBore: ['Driven']}
const hubs = {InputBore: ['Input hub'], OutputBore: ['Output hub']}
const pulley = {Bore: ['Pulley']}
const handwheel = {Bore: ['Handwheel']}
const ports = {
  'spoke-handwheel': handwheel,
  'dish-handwheel': handwheel,
  'perforated-handwheel': handwheel,
  'single-crank': handwheel,
  'dial-knob': {Bore: ['Dial']},
  'encoder-disc': {Bore: ['Disk']},
  'tread-wheel': {Bore: ['Hub']},
  'two-pinion-differential': {SideBore: ['Side']},
  'four-pinion-differential': {SideBore: ['Side']},
  'flange-hub-adapter': {Bore: ['Flange hub']},
  'shaft-extension-adapter': {Bore: ['Shaft extension']},
  'oldham-coupling': hubs,
  'jaw-coupling': hubs,
  'universal-joint': hubs,
  'disc-clutch': hubs,
  'spur-gear': {Bore: ['Pinion']},
  'cross-pin-pinion': {Bore: ['Pinion']},
  'helical-gear': {Bore: ['Wheel']},
  'herringbone-gear': {Bore: ['Wheel']},
  'bevel-gear': {Bore: ['Bevel gear']},
  'sector-gear': {Bore: ['Sector']},
  'timing-pulley': pulley,
  'flat-belt-pulley': pulley,
  'v-groove-pulley': pulley,
  'round-belt-pulley': pulley,
  'roller-chain-sprocket': {Bore: ['Sprocket']},
  'spur-gear-pair': parallel,
  'helical-gear-pair': parallel,
  'herringbone-gear-pair': parallel,
  'compound-gear-train': {...parallel, MiddleBore: ['Intermediate wheel', 'Intermediate pinion']},
  'internal-gear-pair': {Bore: ['Pinion']},
  'rack-and-pinion': {Bore: ['Pinion']},
  'worm-gear-drive': {Bore: ['Wheel']},
  'bevel-gear-pair': bevel,
  'spiral-bevel-gear-pair': bevel,
  'hypoid-gear-pair': bevel,
  'miter-gear-pair': {Bore: ['Driver']},
  'flat-belt-drive': belt,
  'timing-belt-drive': belt,
  'v-belt-drive': belt,
  'roller-chain-drive': chain,
  'duplex-chain-drive': chain,
}

export function shaftTargets(id, doc, port) {
  if (!doc.params.some(p => p.name === port)) return []
  const {features} = doc
  if (id === 'planetary-gear-set' && port === 'SunBore') {
    // Each ratio activates a different sun. Follow that bore's suppression
    // rules and insert from the end to keep earlier indices valid.
    return features.flatMap((f, i) => f.type === 'cylinder' && f.participants?.[0]?.startsWith('Sun gear') ?
      [{component:f.component, body:f.participants[0], index:i + 1, ruleFeature:f}] : []).reverse()
  }
  const bodies = ports[id]?.[port] || []
  return bodies.map(body => {
    const source = features.find(f => f.body_names?.includes(body))
    if (!source) throw new Error(`No shaft body ${body} in ${id}`)
    const target = {body, component:source.component}
    if (id === 'universal-joint') {
      // Each fork is cut on local Z before drilling its +Y lock and moving
      // the fork, screw, cups and retaining rings into the articulated pose.
      const end = port === 'InputBore' ? 'Input' : 'Output'
      target.index = features.findIndex(f => f.type === 'cylinder' && f.operation === 'cut' &&
        f.name === end + ' lock' && f.participants?.includes(body))
      target.lock = features.find(f => f.type === 'cylinder' && f.body_names?.includes(end + ' set screw'))
      if (target.index < 0 || !target.lock) throw new Error('Missing Cardan lock in ' + body)
    } else if (ports[id] === hubs || ['timing-pulley','flange-hub-adapter','shaft-extension-adapter'].includes(id)) {
      // The radial locking screw must end at the finished shaft profile.
      target.index = features.findIndex((f,i) => f.type === 'hole' && i > features.indexOf(source))
      if (target.index < 0) throw new Error('Missing radial locking screw in ' + id)
    } else if (ports[id] === bevel || ports[id] === handwheel || id === 'dial-knob' || id === 'encoder-disc' ||
               id === 'miter-gear-pair' || id.endsWith('-differential')) {
      // Cut before the first offset/rotation. In a miter pair or differential a move
      // copies the driver, so a single cut configures both gears.
      target.index = features.findIndex(f => f.type === 'move' && f.bodies.includes(body))
      if (target.index < 0) throw new Error(`No axis move for ${body} in ${id}`)
    }
    if (port === 'MiddleBore') {
      // The intermediate wheel is indexed by half a tooth relative to its
      // pinion. Align both seats to the same flat/key on the shared shaft.
      const joint = doc.assembly.joints.find(j => j.name === body)
      if (joint.angle) target.angle = -joint.angle * 180 / Math.PI
    }
    return target
  })
}
