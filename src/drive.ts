import type { Variant } from './model'

export type Motion = {
  spin: number
  orbit?: number
  slide?: number
  axis?: 'x'
  origin?: [number, number, number]
}

// Angles are relative to the assembled pose in the native export.
// Spin and orbit are radians per input radian. Slide is mm per radian.
export function driveMotion(id: string, {options, specs, seat}: Variant): Record<string, Motion> {
  const input: Motion = {spin:1, origin:[0,0,0]}
  const teeth = Number(specs['Input teeth']) / Number(specs['Output teeth'])
  const distance = parseFloat(options['Center distance'] || specs['Center distance'] || seat['Center distance'])
  switch (id) {
    case 'helical-gear-pair':
    case 'herringbone-gear-pair':
    case 'spur-gear-pair':
      return {
        'Input pinion': input,
        'Output wheel': {spin:-teeth, origin:[distance,0,0]}
      }
    case 'compound-gear-train': {
      const middle = parseFloat(seat['First center distance'])
      const end = middle + parseFloat(seat['Second center distance'])
      const intermediate: Motion = {spin: -Number(specs['Input teeth']) / Number(specs['Intermediate wheel teeth']),
        origin:[middle,0,0]}
      return {
        'Input pinion': input,
        'Intermediate pinion': intermediate,
        'Intermediate wheel': intermediate,
        'Output wheel': {origin:[end,0,0], spin: -intermediate.spin * Number(specs['Intermediate pinion teeth']) / Number(specs['Output teeth'])}
      }
    }
    case 'internal-gear-pair':
      return {Pinion: {spin:1, origin:[distance,0,0]}, Ring: {spin: Number(specs['Pinion teeth']) / Number(options['Ring teeth'])}}
    case 'miter-gear-pair':
    case 'bevel-gear-pair':
    case 'spiral-bevel-gear-pair':
    case 'hypoid-gear-pair':
      return {
        Driver: {spin:1, origin:[0,parseFloat(specs['Shaft offset'] || '0'),0]},
        Driven: {spin:id === 'miter-gear-pair' ? -1 : -teeth, axis:'x', origin:[0,0,0]}
      }
    case 'worm-gear-drive':
      return {
        Worm: {spin:1, axis:'x', origin:[0,-distance,0]},
        Wheel: {spin:-Number(options['Worm starts'] || specs['Worm starts']) /
          Number(specs['Wheel teeth']), origin:[0,0,0]}
      }
    case 'roller-chain-drive':
    case 'duplex-chain-drive':
      return {
        'Input sprocket': input,
        'Output sprocket': {spin:teeth, origin:[distance,0,0]}
      }
    case 'v-belt-drive':
    case 'flat-belt-drive':
    case 'timing-belt-drive':
      return {
        Driver: input,
        Driven: {spin:id === 'timing-belt-drive' ? teeth :
          parseFloat(options['Input diameter']) / parseFloat(specs['Output diameter']), origin:[distance,0,0]},
        Belt: {spin:0}
      }
    case 'planetary-gear-set': {
      const sun = Number(options['Sun teeth']), ring = Number(specs['Ring teeth'])
      const orbit = sun / (sun + ring)
      // Planet spin is measured in the fixed frame, including the carrier's rotation.
      const planet = {orbit, spin: orbit * (1 - ring / Number(specs['Planet teeth']))}
      return {'Ring gear': {spin: 0}, 'Sun gear': input, 'Planet gear': planet}
    }
    case 'rack-and-pinion':
      return {Pinion: input, Rack: {spin: 0, slide: parseFloat(specs['Pitch diameter']) / 2}}
    default:
      return {}
  }
}
