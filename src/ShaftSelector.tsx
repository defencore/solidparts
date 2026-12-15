import { ArrowRight, Check, RotateCcw } from 'lucide-react'
import { Select } from './Browse'
import { getItem, href, route } from './model'
import type { Part, Variant } from './model'
import { available, hasKey, keyFit, measure, titles } from './shaft-profiles.mjs'
import './shaft.css'

type Mount = NonNullable<Variant['shafts']>[number]
type Profile = keyof typeof titles
const mm = (n: number) => Number(n.toFixed(3)) + ' mm'

function sizes(mount: Mount, profile: Profile) {
  return mount.diameters.filter(d => available(profile, d))
}

function shaftOption(items: Part[], mount: Mount, profile: Profile, requested: number) {
  const diameters = sizes(mount, profile)
  if (!diameters.length) return
  const diameter = diameters.reduce((a, b) => Math.abs(a-requested) <= Math.abs(b-requested) ? a : b)
  const shaft = getItem(items, (hasKey(profile) ? 'keyed' : profile) + '-shaft')
  const match = shaft?.variants.find(v => v.options.Diameter === mm(diameter))
  if (!shaft || !match) return
  const {width,depth} = keyFit(profile,match.specs)
  return {profile, diameter, shaft, match, width, depth, code:[mount.port, profile, diameter].join('-')}
}

type ShaftOption = NonNullable<ReturnType<typeof shaftOption>>

// The hub is schematic. Each opening is scaled to its shaft dimension.
// The keyway extends outwards, the integral tongue projects into the bore.
function Opening({profile, diameter, match, width, depth}: ShaftOption) {
  if (profile === 'round') return <circle cx="50" cy="42" r="26"/>
  if (profile === 'hex') {
    const r = 52 / Math.sqrt(3)
    return <path d={`M50 ${42-r} L76 ${42-r/2} V${42+r/2} L50 ${42+r} L24 ${42+r/2} V${42-r/2}Z`}/>
  }
  const scale = 52 / diameter
  const half = profile === 'd' ? Math.sqrt(26 ** 2 - (26 - parseFloat(match.specs['Flat depth']) * scale) ** 2)
    : width * scale / 2
  const rim = 42 - Math.sqrt(26 ** 2 - half ** 2)
  const tip = profile === 'd' ? rim : 16 + (profile === 'external' ? depth : -depth) * scale
  return <path d={`M${50-half} ${rim} V${tip} H${50+half} V${rim} A26 26 0 1 1 ${50-half} ${rim}Z`}/>
}

function SectionDiagram({option, small}: {option: ShaftOption, small?: boolean}) {
  const {profile, diameter} = option
  return <svg viewBox={small ? '0 0 100 84' : '0 0 100 108'} aria-hidden={small}
    role={small ? undefined : 'img'} aria-label={small ? undefined : titles[profile] + ' section, ' + measure(profile, diameter)}>
    <circle cx="50" cy="42" r="39" fill="var(--line)" stroke="var(--faint)"/>
    <g fill="var(--panel)" stroke={small ? 'currentColor' : 'var(--accent)'} strokeWidth={small ? 3 : 1.6}>
      <Opening {...option}/>
    </g>
    {!small && <>
      <path d="M5 42H95 M50 2V82" stroke="var(--faint)" strokeDasharray="8 3 2 3"/>
      <path d="M24 69V91 M76 69V91 M24 87H76" stroke="currentColor"/>
      <path d="M24 87l6 -2v4Z M76 87l-6 -2v4Z" fill="currentColor"/>
      <text x="50" y="103" textAnchor="middle" fill="currentColor">{profile !== 'hex' && 'Ø'}{mm(diameter)}</text>
    </>}
  </svg>
}

function BoreSection({option}: {option: ShaftOption}) {
  const {profile, diameter, match:{specs}, width, depth} = option
  return <div className="shaft-section" aria-live="polite">
    <SectionDiagram option={option}/>
    <div>
      <strong>{profile === 'round' ? 'Round bore' : titles[profile]}</strong>
      {hasKey(profile) ? <>
        {profile === 'keyed' ? <>
          <span>A separate key bridges the slots in the hub and shaft.</span>
          <span>Hub slot {mm(width)} × {mm(depth)}</span>
        </> : <>
          <span>The built-in key projects from the hub into the shaft slot.</span>
          <span>Hub key {mm(width)} × {mm(depth)}</span>
        </>}
        <span>Shaft slot {mm(width)} × {specs['Keyway depth']}</span>
      </> : profile === 'hex' ? <>
        <span>Across flats {mm(diameter)}</span>
        <span>Across corners {specs['Across corners']}</span>
      </> : profile === 'd' ? <>
        <span>Flat depth {specs['Flat depth']}</span>
        <span>Across flat {specs['Across flat']}</span>
      </> : <span>Specify the fit and axial stop separately.</span>}
    </div>
  </div>
}

export default function ShaftSelector({item, variant, items, value, onChange}: {
  item: Part, variant: Variant, items: Part[], value: string, onChange: (value: string) => void
}) {
  const mounts = variant.shafts
  if (!mounts?.length) return null
  const [port, type, size] = value.split('-')
  const mount = mounts.find(m => m.port === port) || mounts[0]
  const profile = mount.profiles.find(p => p === type) ||
    (item.id === 'spur-gear' && mount.profiles.includes('keyed') ? 'keyed' : mount.profiles[0])
  const diameter = Number(size) || mount.nominal
  const choices = value ? sizes(mount, profile) : mount.diameters
  const options = mount.profiles.map(p => shaftOption(items, mount, p, diameter))
  const selected = options.find(option => option?.code === value)
  function choose(target: Mount, shape: Profile, requested: number) {
    const option = shaftOption(items, target, shape, requested)
    if (option) onChange(option.code)
  }
  return <section className="shaft-mount" aria-label="Shaft mounting">
    <div className="row">
      <strong>Shaft mounting</strong>
      <button className="text-action" type="button" disabled={!value} onClick={() => onChange('')}>
        {value ? <RotateCcw/> : <Check/>}Catalog bore
      </button>
    </div>
    <div className="dimension-fields">
      {mounts.length > 1 && <Select label="Shaft position" choices={mounts.map(m => m.label)}
        value={mount.label} onSelect={label => {
          const next = mounts.find(m => m.label === label)!
          choose(next, next.profiles.includes(profile) ? profile : next.profiles[0], next.nominal)
        }}/>}
      <Select label={selected?.profile === 'hex' ? 'Across flats' : 'Shaft diameter'} choices={choices.map(mm)}
        value={choices.includes(diameter) ? mm(diameter) : ''} placeholder={choices.includes(diameter) ? undefined : mm(diameter) + ' · Catalog'}
        onSelect={n => choose(mount, !available(profile,parseFloat(n)) ? 'round' : profile, parseFloat(n))}/>
    </div>
    <div className="type-picker">
      <div role="group" aria-label="Shaft type" className="type-tiles">
        {options.map(option => option && <button type="button" key={option.profile} aria-pressed={selected === option}
          className={hasKey(option.profile) ? 'shaft-key' : undefined} onClick={() => onChange(option.code)}>
          <SectionDiagram option={option} small/>
          <span>{titles[option.profile]}</span>
        </button>)}
      </div>
    </div>
    {selected && <>
      <BoreSection option={selected}/>
      <a className="text-action" href={href(route(selected.shaft, selected.match))}>
        <img src={selected.shaft.image} alt=""/>Matching shaft · {measure(profile, diameter)} <ArrowRight/>
      </a>
    </>}
    <div className="shaft-note">{mounts.length === 1 && <b>{mount.label} · </b>}{value ?
      <>The 3D view shows the catalog model. Download .sc and Open in SolidCraft use the selected bore.</> :
      <>Choose a shaft type to change the bore.</>}
      {mounts.length > 1 && ' Other shafts keep their catalog dimensions.'}
    </div>
  </section>
}
