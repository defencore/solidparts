// The static file generator and the configurator share the same profiles and fits.
export const titles = {
  round: 'Round', d: 'D-hole', hex: 'Hex-hole',
  keyed: 'Internal key hole', external: 'External key hole',
}
export const hasKey = profile => profile === 'keyed' || profile === 'external'
export const available = (profile, diameter) => !hasKey(profile) || diameter >= 6
export const measure = (profile, size) => profile === 'hex' ? size + ' mm across flats' : 'Ø' + size + ' mm'
export function keyFit(profile, shaft) {
  if (!hasKey(profile)) return {width:0, depth:0}
  const width = parseFloat(shaft['Keyway width'])
  const groove = parseFloat(shaft['Keyway depth'])
  // Allow 0.2 mm radial clearance for the separate key or integral tongue.
  const depth = profile === 'external' ? groove - 0.2 : width - groove + 0.2
  return {width, depth:Number(depth.toFixed(3))}
}
