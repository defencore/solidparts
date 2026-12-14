// Work in the wheel's local coordinates before placement. For a D bore the
// source wheel needs a smaller pilot hole that fits inside the finished cut.
export function addShaftProfile(doc, {
  profile, diameter, bore, keyWidth, keyDepth, component, body,
  index = doc.features.length, ruleFeature, x = 0, y = 0, angle = 0,
}) {
  if (profile === 'round') return
  const keyed = profile === 'keyed'
  const valid = keyed ? keyWidth > 0 && keyDepth > 0 : profile === 'd'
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
  if (keyed) {
    parameter('ShaftKeyWidth', keyWidth + ' mm', 'Parallel key width across the hub slot.')
    parameter('ShaftKeyDepth', keyDepth + ' mm', 'Radial depth from the bore surface to the hub slot floor.')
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
  }

  // The long cutters pass through every shoulder, even on offset bevel hubs.
  const tool = 'Shaft tool ' + doc.next_id
  const stock = {operation:'new_body', body_names:[tool], requested_body_names:[tool]}
  const move = angle || x || y
  if (keyed) {
    feature('box', 'Parallel keyseat', 3, {
      corner:[0, '-ShaftKeyWidth / 2', -500],
      length:bore + ' / 2 + ShaftKeyDepth', width:'ShaftKeyWidth', height:'1000 mm',
      ...(move ? stock : {operation:'cut', participants:[body]}),
    })
  } else {
    feature('cylinder', 'Shaft envelope', 2, {
      base:[0,0,-500], axis:[0,0,1],
      radius:bore + ' / 2', height:'1000 mm', ...stock,
    })
    feature('box', 'Shaft flat', 3, {
      corner:[bore + ' / 2 - ShaftFlatDepth', '-' + bore, -501],
      length:bore, width:bore + ' * 2', height:'1002 mm', operation:'cut', participants:[tool],
    })
  }
  if (move) feature('move', 'Position shaft profile', 4, {
    bodies:[tool], rotate_axis:[0,0,1], angle:typeof angle === 'number' ? angle + ' deg' : angle,
    translate:[String(x),String(y),'0'],
  })
  if (move || !keyed) feature('combine', keyed ? 'Cut parallel keyseat' : 'Cut D bore', 0, {
    operation:'cut', target:body, tools:[tool], keep_tools:false,
  })
  doc.features.splice(index, 0, ...added)
}
