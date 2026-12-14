import type { Variant } from './model'

export type Motion = {
  spin: number
  orbit?: number
  slide?: number
  axis?: 'x'
}

// All angles are relative to the assembled pose in the native export.
// Spin and orbit are radians per input radian. Slide is mm per radian.
export function driveMotion(id: string, {options, specs}: Variant): Record<string, Motion> {
  const input = {spin: 1}
  switch (id) {
    case 'spur-gear-pair':
      return {
        'Input pinion': input,
        'Output wheel': {spin: -Number(specs['Input teeth']) / Number(specs['Output teeth'])}
      }
    case 'compound-gear-train': {
      const intermediate = {spin: -Number(specs['Input teeth']) / Number(specs['Intermediate wheel teeth'])}
      return {
        'Input pinion': input,
        'Intermediate pinion': intermediate,
        'Intermediate wheel': intermediate,
        'Output wheel': {spin: -intermediate.spin * Number(specs['Intermediate pinion teeth']) / Number(specs['Output teeth'])}
      }
    }
    case 'internal-gear-pair':
      return {Pinion: input, Ring: {spin: Number(specs['Pinion teeth']) / Number(options['Ring teeth'])}}
    case 'miter-gear-pair':
      return {Driver: input, Driven: {spin: -1, axis: 'x'}}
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
