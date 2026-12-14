import type { Variant } from './model'

// Follow the pitch line counterclockwise from the leftmost point on the driver.
// The two straight spans are common external tangents of the pitch circles.
export function beltPath(r: number, R: number, c: number) {
  if (!(r > 0 && R > 0 && c > r + R)) throw new Error('Invalid pitch geometry')
  const tilt = Math.asin((R - r) / c)
  const half = Math.PI / 2 - tilt
  const run = Math.sqrt(c*c - (R-r)**2)
  const arc = r * half
  const wrap = R * (Math.PI + 2*tilt)
  const length = 2*(arc+run) + wrap
  function point(s: number) {
    const d = ((s % length) + length) % length
    if (d < arc || d >= length - arc) {
      const a = Math.PI + (d < arc ? d : d-length)/r
      return {x:r*Math.cos(a), y:r*Math.sin(a), a}
    }
    if (d >= arc+run && d < arc+run+wrap) {
      const a = Math.PI + half + (d-arc-run)/R
      return {x:c + R*Math.cos(a), y:R*Math.sin(a), a}
    }
    const lower = d < arc+run
    const a = Math.PI + (lower ? half : -half)
    const t = (lower ? d : length-d) - arc
    return {x:r*Math.cos(a) + t*Math.cos(tilt),
      y:r*Math.sin(a) + (lower ? -1 : 1)*t*Math.sin(tilt), a}
  }
  return {length, point}
}

// Transform each rigid tooth from its native location in the assembly.
export function timingMotion(variant: Variant, tooth: number) {
  const {options, specs} = variant
  const pitch = parseFloat(options.Pitch)
  const r = pitch * Number(specs['Input teeth']) / (2*Math.PI)
  const R = pitch * Number(specs['Output teeth']) / (2*Math.PI)
  const {point} = beltPath(r, R, parseFloat(options['Center distance'] || specs['Center distance']))
  const offset = (tooth - 1) * pitch
  const start = point(offset)
  return (angle: number) => {
    const end = point(offset + angle * r)
    const a = end.a - start.a
    const sin = Math.sin(a), cos = Math.cos(a)
    return {a, x:end.x - start.x*cos + start.y*sin, y:end.y - start.x*sin - start.y*cos}
  }
}
