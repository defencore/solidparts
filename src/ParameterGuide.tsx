import type { EditControls, Part, Variant } from './model'

function Dimensions({names}: Pick<EditControls, 'names'>) {
  return <>{names.map((name,i) => <span key={name}>{i > 0 && ', '}<code>{name}</code></span>)}</>
}

export default function ParameterGuide({item, variant, edit}: {item:Part, variant:Variant, edit:EditControls}) {
  const {names, rows, thread} = edit
  if (!names.length) return null
  const plastic = item.family === 'plastic-screw'
  const flat = item.id === 'countersunk' || item.id === 'slotted-countersunk'
  const drive = names.includes('Module') || names.includes('Ratio')
  const example = Math.floor(parseFloat(variant.options.Length) / 2)
  return <section className="parameter-guide">
    <h3>How to edit parameters</h3>
    <p>{rows > 1 && <>Choose a size in <b>Config Table</b> first. Switching rows resets the listed dimensions. </>}
      In SolidCraft, open <b>Parameters → Named{thread && ' → Key Parameters'}</b> and edit the <b>Expression</b> column.</p>
    {thread ? <>
      <p>This file starts at <code>Length = {variant.options.Length}</code>, measured from the {flat ? 'top of the countersunk head' : 'underside of the head'} to the tip, with {thread.full ? 'a full thread' : <strong>{thread.length} of thread</strong>}.</p>
      <dl>
        <div><dt><code>FullThread = 1</code></dt><dd>Thread the entire straight shank up to the head or neck radius. The thread follows changes to <code>Length</code>.</dd></div>
        <div><dt><code>FullThread = 0</code></dt><dd>Enter a fixed length from the tip, for example <code>ThreadLength = {example} mm</code>. The model limits it to the available shank{plastic && ' and requires at least two pitches'}.</dd></div>
      </dl>
      <p><code>ThreadExtent</code> shows the calculated length. Switching to full thread keeps your previous <code>ThreadLength</code> for later.</p>
      {plastic && <p><code>Pitch</code> sets the distance between turns. {names.includes('Grip') ?
        <>Set <code>Grip</code> to the cover thickness and <code>PilotDiameter</code> to your tested hole size. <code>PilotDepth</code> leaves one pitch below the tip by default.</> :
        <>Select <b>Include pilot tool</b> to adjust the hole diameter and depth in the same file.</>}</p>}
    </> : <>
      <p>Adjust <Dimensions names={names}/>. {edit.example && <>This size starts with <code>{edit.example}</code>. Keep the units shown in the field.</>}</p>
      {item.family === 'nut' && <p>Choose the matching thread size first. <code>Width</code> sets the distance across the flats and <code>Height</code> sets the overall height.{names.includes('HexHeight') && <> <code>HexHeight</code> sets the height of the wrench flats.</>}</p>}
      {item.id === 'pilot-test-strip' && <p>Set <code>Nominal</code> to the screw diameter. <code>HoleOffset</code> adds the same amount to all three diameters. Adjust <code>Depth</code> and <code>Floor</code>, then export a new STL for your print.</p>}
      {drive && <p>
        {names.includes('Ratio') && <>Use a supported <code>Ratio</code> as a number{edit.ratios?.length ? <>, for example <code>{edit.ratios[0]}</code> for {edit.ratios[0]}:1</> : null}. </>}
        {names.includes('Module') && <><code>Module</code> changes tooth size and pitch diameters. </>}
        {names.includes('FaceWidth') && <><code>FaceWidth</code> sets the width of the tooth face. </>}
        {names.includes('Pitch') && <><code>Pitch</code> sets the distance between successive teeth or pins. </>}
        Check the fit with the mating parts after resizing.
      </p>}
    </>}
    <p>Confirm with <b>OK</b> and save a copy. The catalog link keeps the starting dimensions.</p>
  </section>
}
