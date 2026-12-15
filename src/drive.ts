import type { Variant } from './model'
import type { Euler } from 'three'

export type Motion = {
  spin: number
  orbit?: number
  slide?: number
  axial?: number
  axis?: 'x' | 'y'
  origin?: [number, number, number]
}

export function setDriveRotation(rotation: Euler, motion: Motion, angle: number) {
  const spin = motion.spin * angle
  // A transverse pinion rolls about its own axis before the carrier rotates it
  // around Z. For parallel shafts (planets), spin already includes the orbit.
  if (motion.axis) {
    rotation.set(motion.axis === 'x' ? spin : 0, motion.axis === 'y' ? spin : 0,
      (motion.orbit || 0) * angle, 'ZYX')
  } else rotation.z = spin
}

// Angles are relative to the assembled pose in the native export.
// Spin and orbit are radians per input radian. Slide is mm per radian.
export function driveMotion(id: string, {options, specs, seat}: Variant): Record<string, Motion> {
  const input: Motion = {spin:1, origin:[0,0,0]}
  const teeth = Number(specs['Input teeth']) / Number(specs['Output teeth'])
  const distance = parseFloat(options['Center distance'] || specs['Center distance'] || seat['Center distance'])
  switch (id) {
    case 'inline-speed-reducer':
      return {Frame:{spin:0}, Ring:{spin:0}, Sun:input, Carrier:{...input,spin:.25}, Planet:{orbit:.25,spin:-.5}}
    case 'right-angle-reducer':
      return {Frame:{spin:0}, Driver:{...input,axis:'x'}, Driven:{...input,spin:-.5}}
    case 'friction-wheel-pair': {
      const a = parseFloat(options['Input diameter']), b = parseFloat(options['Output diameter'])
      return {Bridge:{spin:0},Input:input,Tire:input,Output:{spin:-a/b,origin:[(a+b)/2,0,0]}}
    }
    case 'disc-variator': {
      const r = parseFloat(options['Roller diameter'])/2
      const wheel: Motion = {axis:'x',origin:[0,0,r],spin:parseFloat(options['Contact radius'])/r}
      return {Disc:input,Fork:{spin:0},Follower:wheel,Tire:wheel}
    }
    case 't8-two-hole-drive':
    case 't8-screw-drive':
      return {'Lead screw':{...input,spin:-1}, 'Travel nut':{spin:0,axial:parseFloat(specs['Lead per turn'])/(2*Math.PI)}}
    case 'two-pinion-differential':
    case 'four-pinion-differential': {
      // SplitAngle = CarrierAngle holds the -Z output still. The other side
      // turns twice as fast as the flange. Each pinion points radially outward.
      const roll = -Number(specs['Side teeth']) / Number(specs['Pinion teeth'])
      const pin = (axis: 'x' | 'y', spin: number): Motion => ({axis, spin, orbit:1, origin:[0,0,0]})
      const assembly = {Carrier:input, Side:{...input, spin:2}, Opposite:{...input, spin:0}, Pin:pin('x',roll)}
      return Number(specs.Pinions) === 4
        ? {...assembly, Pin2:pin('y',roll), Pin3:pin('x',-roll), Pin4:pin('y',-roll)}
        : {...assembly, Pin2:pin('x',-roll)}
    }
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
