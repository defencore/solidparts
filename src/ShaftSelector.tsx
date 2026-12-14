import { ArrowRight, Check, RotateCcw } from 'lucide-react'
import { Select } from './Browse'
import { getItem, href, route } from './model'
import type { Part, Variant } from './model'
import './shaft.css'

type Mount = NonNullable<Variant['shafts']>[number]
type Profile = Mount['profiles'][number]
const titles = { round: 'Round', d: 'D-flat', keyed: 'Keyed' }
const mm = (n: number) => Number(n.toFixed(3)) + ' mm'

function sizes(mount: Mount, profile: Profile) {
  return mount.diameters.filter(d => profile !== 'keyed' || d >= 6)
}

// Draw the selected hub opening, with the flat or keyway facing up. The
// surrounding ring is schematic. Scale the profile to the nominal bore.
function BoreSection({profile, diameter, shaft}: {profile: Profile, diameter: number, shaft: Variant}) {
  const {specs} = shaft
  const scale = 52 / diameter
  const width = profile === 'keyed' ? parseFloat(specs['Keyway width']) : 0
  const depth = profile === 'keyed' ? width - parseFloat(specs['Keyway depth']) + .2 : 0
  const flat = profile === 'd' ? parseFloat(specs['Flat depth']) : 0
  const half = profile === 'keyed' ? width * scale / 2 : Math.sqrt(26 ** 2 - (26 - flat * scale) ** 2)
  const rim = 42 - Math.sqrt(26 ** 2 - half ** 2)
  const top = profile === 'keyed' ? 16 - depth * scale : rim
  return <div className="shaft-section" aria-live="polite">
    <svg viewBox="0 0 100 108" role="img" aria-label={titles[profile] + ' bore section, Ø' + mm(diameter)}>
      <circle cx="50" cy="42" r="39" fill="var(--line)" stroke="var(--faint)"/>
      <g fill="var(--panel)" stroke="var(--accent)" strokeWidth="1.6">
        {profile === 'round' ? <circle cx="50" cy="42" r="26"/> :
          <path d={`M${50-half} ${rim} V${top} H${50+half} V${rim} A26 26 0 1 1 ${50-half} ${rim}Z`}/>}
      </g>
      <path d="M5 42H95 M50 2V82" stroke="var(--faint)" strokeDasharray="8 3 2 3"/>
      <path d="M24 69V91 M76 69V91 M24 87H76" stroke="currentColor"/>
      <path d="M24 87l6 -2v4Z M76 87l-6 -2v4Z" fill="currentColor"/>
      <text x="50" y="103" textAnchor="middle" fill="currentColor">Ø{mm(diameter)}</text>
    </svg>
    <div>
      <strong>{profile === 'keyed' ? 'Parallel key' : titles[profile] + ' bore'}</strong>
      {profile === 'keyed' ? <>
        <span>Slot width {mm(width)}</span>
        <span>Hub depth {mm(depth)}</span>
        <span>Shaft depth {specs['Keyway depth']}</span>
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
  const shaft = getItem(items, profile + '-shaft')
  const match = shaft?.variants.find(v => v.options.Diameter === mm(diameter))
  function choose(target: Mount, shape: Profile, requested: number) {
    const available = sizes(target, shape)
    const closest = available.reduce((a, b) => Math.abs(a-requested) <= Math.abs(b-requested) ? a : b)
    onChange([target.port, shape, closest].join('-'))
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
      <Select label="Shaft diameter" choices={choices.map(mm)}
        value={choices.includes(diameter) ? mm(diameter) : ''} placeholder={choices.includes(diameter) ? undefined : mm(diameter) + ' · Catalog'}
        onSelect={n => choose(mount, profile === 'keyed' && parseFloat(n) < 6 ? 'round' : profile, parseFloat(n))}/>
    </div>
    <div className="type-picker">
      <div role="group" aria-label="Shaft type" className="type-tiles">
        {mount.profiles.map(p => <button type="button" key={p} aria-pressed={!!value && p === profile}
          onClick={() => choose(mount, p, diameter)}>
          <img src={getItem(items, p + '-shaft')?.image} alt=""/>
          <span>{titles[p]}</span>
        </button>)}
      </div>
    </div>
    {value && shaft && match && <>
      <BoreSection profile={profile} diameter={diameter} shaft={match}/>
      <a className="text-action" href={href(route(shaft, match))}>Matching shaft · Ø{mm(diameter)} <ArrowRight/></a>
    </>}
    <div className="shaft-note">{mounts.length === 1 && <b>{mount.label} · </b>}{value ?
      <>The 3D view shows the catalog model. Download .sc and Open in SolidCraft use the selected bore.</> :
      <>Choose a shaft type to change the bore.</>}
      {mounts.length > 1 && ' Other shafts keep their catalog dimensions.'}
    </div>
  </section>
}
