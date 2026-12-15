// The hex dimension is across the flats. Two flats face ±X and the vertices
// on ±Y lie at ±AF / sqrt(3). Keep the sketch linked to the named bore size.
function hexagon(bore, diameter) {
  const corners = [[1,1],[0,2],[-1,1],[-1,-1],[0,-2],[1,-1]]
  const points = [{fixed:true,id:'origin',pos:[0,0]}]
  const curves = []
  for (const [i,[x,y]] of corners.entries()) {
    const exprs = {y:(y < 0 ? '-' : '') + bore + ' / sqrt(3)' + (x ? ' / 2' : '')}
    if (x) exprs.x = (x < 0 ? '-' : '') + bore + ' / 2'
    points.push({fixed:true,id:'p' + (i+1),pos:[x*diameter/2,y*diameter/(2*Math.sqrt(3))],exprs})
    curves.push({type:'line',construction:false,id:'l' + (i+1),a:i+1,b:(i+1)%6+1})
  }
  return {points,curves,constraints:[],counters:{l:6,p:6}}
}

// Work in the wheel's local coordinates before placement. Profiles other than
// a parallel keyseat need a pilot hole that fits inside the finished cut.
export function addShaftProfile(doc, {
  profile, diameter, bore, keyWidth, keyDepth, component, body,
  index = doc.features.length, ruleFeature, x = 0, y = 0, angle = 0,
}) {
  if (profile === 'round') return
  const keyed = profile === 'keyed'
  const external = profile === 'external'
  const hex = profile === 'hex'
  const valid = keyed || external ? keyWidth > 0 && keyDepth > 0 : hex || profile === 'd'
  if (!body || !bore || !(diameter > 0) || !valid)
    throw new Error('Invalid shaft profile for ' + doc.name)

  // Alternate gear sizes share their dimensions but must each carry the same
  // suppression conditions as their own source feature.
  const parameter = (name, expr, comment) => {
    if (doc.params.some(p => p.name === name)) return
    doc.params.push({name, unit:'mm', model:false, expr, comment})
    doc.favorites ??= []
    doc.favorites.push(name)
  }
  if (keyed || external) {
    parameter('ShaftKeyWidth', keyWidth + ' mm', external ?
      'Width of the integral key that fits the shaft slot.' : 'Parallel key width across the hub slot.')
    parameter('ShaftKeyDepth', keyDepth + ' mm', external ?
      'Radial projection into the bore. Leave clearance at the shaft slot floor.' :
      'Radial depth from the bore surface to the hub slot floor.')
  } else if (hex) {
    const size = doc.params.find(p => p.name === bore)
    size.comment = 'Hex shaft size measured between opposite flats.'
  } else {
    parameter('ShaftFlatDepth', bore + ' * 0.15', 'Depth from the round surface to the shaft flat.')
  }

  const names = [...doc.params.map(p => p.name), ...doc.features.flatMap(f => f.param_names || [])]
  let dimension = names.reduce((max, name) => /^d\d+$/.test(name) ? Math.max(max, +name.slice(1)) : max, 0)
  const rules = ruleFeature ? doc.configs?.rules?.filter(rule =>
    rule.effect?.type === 'drive_suppression' && rule.effect.feature === ruleFeature.id) : []
  const added = []
  function feature(type, name, count, props) {
    const id = doc.next_id++
    const item = {id, type, name, suppressed: ruleFeature?.suppressed ?? false, ...props}
    if (component != null) item.component = component
    if (count) item.param_names = Array.from({length:count}, () => 'd' + ++dimension)
    added.push(item)
    for (const rule of rules || []) {
      doc.configs.rules.push({...rule, id:rule.id + '-mount-' + id, name:rule.name + ' · ' + name,
        effect:{...rule.effect, feature:id}})
    }
    return id
  }

  // The long cutters pass through every shoulder, even on offset bevel hubs.
  const tool = 'Shaft tool ' + doc.next_id
  const stock = {operation:'new_body', body_names:[tool], requested_body_names:[tool]}
  const move = angle || x || y
  const cut = move ? stock : {operation:'cut', participants:[body]}
  if (keyed) {
    feature('box', 'Parallel keyseat', 3, {
      corner:[0, '-ShaftKeyWidth / 2', -500],
      length:bore + ' / 2 + ShaftKeyDepth', width:'ShaftKeyWidth', height:'1000 mm',
      ...cut,
    })
  } else if (hex) {
    const sketch = feature('sketch', 'Hex shaft section', 1, {
      plane:{type:'offset',base:{type:'origin',name:'XY'},distance:'-500 mm'},
      sketch:hexagon(bore, diameter),
    })
    doc.visibility ??= {hidden_bodies:[], hidden_occurrences:[], hidden_origin:[], hidden_sketches:[], shown_sketches:[]}
    doc.visibility.hidden_sketches.push(sketch)
    feature('extrude', 'Hex bore', 1, {
      sketch, profiles:{type:'all'}, ...cut,
      extent:{direction:'positive',convention:'total_distance',distance:'1000 mm'},
    })
  } else {
    feature('cylinder', 'Shaft envelope', 2, {
      base:[0,0,-500], axis:[0,0,1],
      radius:bore + ' / 2', height:'1000 mm', ...stock,
    })
    // Removing a keyway from the cutter leaves an integral tongue on the hub.
    feature('box', external ? 'External shaft keyway' : 'Shaft flat', 3, {
      corner:external ? [bore + ' / 2 - ShaftKeyDepth', '-ShaftKeyWidth / 2', -501] :
        [bore + ' / 2 - ShaftFlatDepth', '-' + bore, -501],
      length:bore, width:external ? 'ShaftKeyWidth' : bore + ' * 2',
      height:'1002 mm', operation:'cut', participants:[tool],
    })
  }
  if (move) feature('move', 'Position shaft profile', 4, {
    bodies:[tool], rotate_axis:[0,0,1], angle:typeof angle === 'number' ? angle + ' deg' : angle,
    translate:[String(x),String(y),'0'],
  })
  if (move || (!keyed && !hex)) feature('combine', {
    keyed:'Cut parallel keyseat', d:'Cut D bore', hex:'Cut hex bore', external:'Cut bore with integral key',
  }[profile], 0, {
    operation:'cut', target:body, tools:[tool], keep_tools:false,
  })
  doc.features.splice(index, 0, ...added)
}
