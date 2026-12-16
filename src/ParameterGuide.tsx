import type { EditControls, Part, Variant } from './model'

function Dimensions({names}: Pick<EditControls, 'names'>) {
  return <>{names.map((name,i) => <span key={name}>{i > 0 && ', '}<code>{name}</code></span>)}</>
}

function MotionGuide({item,variant}: {item:Part,variant:Variant}) {
  if (item.id === 'axial-fan' || item.id === 'radial-blower') return <p>Set <code>ShaftAngle</code> to <code>45 deg</code> to inspect blade clearance or play <b>One impeller turn</b>. Measure <code>Pitch</code> between adjacent mounting holes.</p>
  if (item.id === 'encoder-disc') return <p>Set <code>ShaftAngle</code> to <code>360 deg / Slots</code> to advance one window. At {variant.options.Slots} slots this is {360/Number(variant.options.Slots)}°.</p>
  if (item.group === 'mechanisms/handwheels' || item.id === 'dial-knob') return <p>Change <code>ShaftAngle</code> to <code>90 deg</code> for a quarter turn.{item.id === 'single-crank' && <> The grip center moves on a circle with radius <code>Radius</code>.</>}</p>
  if (item.family === 'stepper') return <p>Play <b>One shaft turn</b> or enter <code>ShaftAngle = 1.8 deg</code> for one step. Measure <code>ShaftLength</code> from the mounting face, including the pilot.</p>
  if (item.id === 'kp-pillow-block' || item.id === 'kfl-flange-unit') return <p>Set <code>ShaftAngle</code> to <code>90 deg</code> to rotate the inner ring. Hide the seals to see the balls move along the race. The initial angle is 5°.</p>
  if (item.id === 'panel-push-button') return <p>Set <code>Press</code> between zero and <code>{variant.specs.Travel}</code>. Hide the case to inspect the spring and contact bridge. At full travel, the bridge touches both terminals.</p>
  if (item.group === 'motion/chain-drives' && variant.edit?.names.includes('LinkAdvance')) return <p>In SolidCraft, set <code>LinkAdvance</code> to <code>1</code> to advance one pitch or <code>-1</code> to reverse one pitch. Each step turns the input sprocket 30° and the output {360/Number(variant.specs['Output teeth'])}°. Values round to whole pitches. Use <code>0</code> to restore the starting position.</p>
  if (item.group === 'motion/reducers') return <p>Play <b>One input turn</b> in SolidCraft, or edit <code>InputAngle</code> to inspect a position. A full turn gives {item.id === 'inline-speed-reducer' ? '90° at the carrier' : '−180° at the output bevel gear'}.</p>
  if (item.family === 'kinematic' || item.family === 'friction-drive') return <p>Set <code>DriveAngle</code> to <code>0 deg</code>, then try <code>45 deg</code> and <code>90 deg</code>. The driven parts follow the input. {item.id === 'disc-variator' && <>Move <code>ContactRadius</code> to change the speed ratio.</>}</p>
  if (item.id === 'tool-balancer') return <p>Vary <code>Extension</code> from zero to {variant.seat['Maximum extension']}. The line, hook, drum and spring follow together. Set <code>HookSwivel</code> independently.</p>
  if (item.id === 'link-chain') return <p>Set <code>FirstSwing</code> and <code>LastSwing</code> independently between −60° and 60°. Try <code>30 deg</code> and <code>-30 deg</code> to fold both ends toward one side.</p>
  if (item.id === 'floor-lock') return <p>Set <code>PedalAngle</code> to <code>0 deg</code> to retract the foot or <code>40 deg</code> to engage the locking pin. Reapply the size row to return to the initial extension.</p>
  if (item.id === 'hydraulic-door-closer') return <p>Change <code>DoorAngle</code> between <code>0 deg</code> and <code>90 deg</code>. Inspect the piston through the open side of the housing.</p>
  if (item.id === 'v-slot-carriage') return <p>Set <code>Position</code> between zero and {variant.specs.Travel}. The wheels rotate as the tool plate travels along the profile.</p>
  if (item.id.endsWith('air-cylinder')) return <p>Set <code>Extension</code> between zero and {variant.options.Stroke}. Hide the barrel to inspect the piston and seals.</p>
  if (['jaw-coupling','universal-joint','disc-clutch'].includes(item.id)) return <p>Rotate the input with <code>InputAngle</code>. {item.id === 'disc-clutch' && <>Set <code>Gap = 0 mm</code> for the driven plate to follow.</>}</p>
  return null
}

export default function ParameterGuide({item, variant, edit}: {item:Part, variant:Variant, edit:EditControls}) {
  const {names, rows, thread} = edit
  if (!names.length) return null
  if (item.operation) {
    const {axes,covers} = item.operation
    const inputs = axes.filter(a=>!a.driver)
    const show = (n:number) => Number(n.toFixed(4))
    const unit = (a:typeof axes[number]) => a.kind==='slider' ? ' mm' : '°'
    return <section className="parameter-guide drive-map">
      <h3>Drive map in SolidCraft</h3>
      <p>With <code>Cycle = -1</code>, drag a moving part near its edge or select an input under <b>Assemble → Drive Joints</b>. Each input carries its attached stages. Linked parts follow automatically.</p>
      {!!covers?.length && <p>Use <b>Inside</b> before opening the file to see through the housing. You can show the hidden parts again in the SolidCraft browser.</p>}
      {inputs.map(a=>{
        const followers = axes.filter(b=>b.driver===a.key)
        const stages = axes.filter(b=>b.parent===a.key && !b.driver)
        const low = Math.min(...a.values), high = Math.max(...a.values)
        const end = Math.abs(low)>high ? low : high
        const trial = a.kind==='revolute' && Math.abs(end)>=360 ? Math.sign(end)*360 : end/2
        return <details key={a.key} open={inputs.length===1}>
          <summary>{a.name} <span>{show(low)} to {show(high)}{unit(a)}</span></summary>
          <p><b>Try {show(trial)}{unit(a)}</b> from home. {a.bodies.join(', ')}.</p>
          {followers.map(b=><p key={b.key}><b>{b.name} · {show(trial*b.ratio!)}{unit(b)}</b><br/>{b.bodies.join(', ')}</p>)}
          {stages.length>0 && <p>Also carries {stages.map(b=>b.name).join(', ')}.</p>}
        </details>
      })}
      <p>In <b>Parameters → Named</b>, set <code>Cycle</code> to 0–100 to lock a pose. Set it to <code>-1</code> to resume dragging. For home, enter <code>0</code> then <code>-1</code>.</p>
      <p>Limits cover the example motion. Check clearance when moving inputs independently. Internal drives are simplified.</p>
    </section>
  }
  if (item.robotAxes && item.source==='Assembly') return <section className="parameter-guide">
    <h3>Drive map in SolidCraft</h3>
    <p>Drag the flange near its rim or use <b>Assemble → Drive Joints</b>. An upstream motor carries all stages mounted on it.</p>
    <dl>{item.robotAxes.map((axis,i)=><div key={i}><dt>{axis.name}</dt><dd>{axis.drives}</dd></div>)}</dl>
    <p>Manual changes add to the position set by <code>DriveAngle</code>. Reopen the starting model to restore the original coordinated cycle.</p>
  </section>
  const plastic = item.family === 'plastic-screw'
  const point = item.family === 'set-screw'
  const datum = point ? 'socket face' : item.id === 'cross-raised-countersunk' ? 'head rim below the crown' :
    item.id.endsWith('countersunk') ? 'top of the countersunk head' : 'underside of the head'
  const drive = names.includes('Module') || names.includes('Ratio')
  const example = point ? thread?.length : Math.floor(parseFloat(variant.options.Length) / 2) + ' mm'
  return <section className="parameter-guide">
    <h3>How to edit parameters</h3>
    <p>{rows > 1 && <>Choose a size in <b>Config Table</b> first. Switching rows restores the preset values. </>}
      In SolidCraft, open <b>Parameters → Named{thread && ' → Key Parameters'}</b> and edit the <b>Expression</b> column.</p>
    <MotionGuide item={item} variant={variant}/>
    {thread ? <>
      <p>This file starts at <code>Length = {variant.options.Length}</code>, measured from the {datum} to the tip, with {thread.full ? 'a full thread' : <strong>{thread.length} of thread</strong>}.</p>
      <dl>
        <div><dt><code>FullThread = 1</code></dt><dd>Thread the entire straight shank {point ? 'between the point shoulder and the socket bevel' : 'up to the head or neck radius'}. The thread follows changes to <code>Length</code>.</dd></div>
        <div><dt><code>FullThread = 0</code></dt><dd>Enter a fixed length from the {point ? 'point shoulder toward the socket' : 'tip'}, for example <code>ThreadLength = {example}</code>. The model limits it to the available shank{plastic && ' and requires at least two pitches'}.</dd></div>
      </dl>
      <p><code>ThreadExtent</code> shows the calculated length. Switching to full thread keeps your previous <code>ThreadLength</code> for later.</p>
      {point && <p><code>PointDiameter</code> sets the diameter of the contact end.{names.includes('DogLength') && <> <code>DogLength</code> sets the length of the locating pin.</>}</p>}
      {item.id === 'cross-raised-countersunk' && <p>Change <code>CrownRise</code> to adjust how far the head projects above the panel. This leaves <code>Length</code> unchanged.</p>}
      {item.id === 'hex-bolt' && <p>The ISO 4014 preset leaves a smooth grip under the head. To change the grip while keeping the threaded end fixed, leave <code>FullThread = 0</code> and adjust <code>Length</code>.</p>}
      {plastic && <p><code>Pitch</code> sets the distance between turns. {names.includes('Grip') ?
        <>Set <code>Grip</code> to the cover thickness and <code>PilotDiameter</code> to your tested hole size. <code>PilotDepth</code> leaves one pitch below the tip by default.</> :
        <>Select <b>Include pilot tool</b> to adjust the hole diameter and depth in the same file.</>}</p>}
    </> : <>
      <p>Adjust <Dimensions names={names}/>. {edit.example && <>This size starts with <code>{edit.example}</code>. Keep the units shown in the field.</>}</p>
      {item.group === 'enclosures/sections' && <p>Set <code>Length</code> to the required cut length.
        {item.id === 'din-rail' ? <> The slots stay centered. Keep <code>SlotLength</code> below <code>Pitch</code> and allow at least two pitches.</> :
          names.includes('Wall') && <> The outside dimensions stay fixed when you change <code>Wall</code>.</>}
      </p>}
      {item.group === 'enclosures/panel-parts' && names.includes('PanelHole') && <p>Use <code>PanelHole</code> for the opening diameter and <code>PanelThickness</code> for the sheet. Check the space behind the panel before placing adjacent parts.</p>}
      {variant.mount && <p><b>{variant.mountLabel}</b> is already applied to the selected hub. Change <code>{variant.shafts?.find(s => s.port === variant.mount?.split('-')[0])?.bore}</code> for the {variant.mount.includes('-hex-') ? 'distance across opposite flats' : 'shaft diameter'}.
        {names.includes('ShaftFlatDepth') && <> <code>ShaftFlatDepth</code> sets the flat depth from the round surface. Match it to the shaft flat.</>}
        {names.includes('ShaftKeyDepth') && <> Use <code>ShaftKeyWidth</code> and <code>ShaftKeyDepth</code> for the {variant.mount.includes('-external-') ? 'width and projection of the built-in key. Keep the projection shallower than the shaft slot.' : 'hub slot. The separate shaft has its own groove depth.'}</>}
        {rows > 1 && <> Check the bore again after switching table rows.</>}
      </p>}
      {item.family === 'shaft' && <p>Set <code>Diameter</code> and <code>Length</code> for the shaft stock.
        {item.id === 'hex-shaft' && <> <code>Diameter</code> is the width across two opposite flats. Match it to the Hex-hole size.</>}
        {names.includes('FlatDepth') && <> Match <code>FlatDepth</code> to the hub. This dimension is measured from the original round surface.</>}
        {names.includes('KeyWidth') && <> <code>KeyWidth</code> is the slot width. <code>KeyDepth</code> measures the cut into the shaft.</>}
      </p>}
      {item.family === 'retaining-ring' && <p>
        {names.includes('RingSize') ? <>
          <code>RingSize</code> is the E-clip designation. For this preset use a groove of Ø{variant.seat['Groove diameter']} and a width of {variant.seat['Groove width']}. Recheck the groove after changing standards.
          <span> Edit <code>Opening</code> for the entry gap and <code>WebWidth</code> for the material behind the reliefs.</span>
        </> : item.id === 'crescent-ring' ? <>
          Match <code>GrooveDiameter</code> and <code>GrooveWidth</code> to the pin. Keep <code>Opening</code> smaller than the groove diameter and allow axial clearance for <code>Thickness</code>.
        </> : names.includes('Installed') ? <>
          Set <code>Installed = 0</code> for the free ring or <code>Installed = 1</code> for the seated shape. Use <code>WireDiameter</code> for the section and <code>FreeGap</code> for the opening before installation. The displayed groove width is the opening of the rounded groove.
        </> : <>
          <code>GrooveDiameter</code> sets the seated diameter and <code>GrooveWidth</code> leaves axial clearance around the ring. Change <code>PlierHole</code> for both lug holes. Check the new lug and band sizes after editing.
        </>}
      </p>}
      {item.family === 'spring' && <>
        {names.includes('WireDiameter') && <p>
          Set <code>WireDiameter</code> for the wire section and <code>Turns</code> for the winding count.
          {names.includes('MeanDiameter') && <> Measure <code>MeanDiameter</code> through the wire centerline.</>}
          {names.includes('EndDiameter') && <> Set <code>EndDiameter</code> for both ends and <code>MeanDiameter</code> at the middle turn.</>}
          {names.includes('LargeDiameter') && <> <code>LargeDiameter</code> and <code>SmallDiameter</code> control the two ends of the taper.</>}
          {names.includes('FreeLength') && <> Change <code>FreeLength</code> for the overall unloaded length. Leave space between turns.</>}
          {names.includes('Pitch') && <> <code>Pitch</code> is the axial distance per turn.</>}
          {names.includes('EyeDiameter') && <> <code>EyeDiameter</code> sets both end loops along the wire centerline.</>}
          {names.includes('BridgeLength') && <> Set <code>BridgeLength</code> for the U-shaped bridge and <code>LegLength</code> for both free arms. <code>Turns</code> applies to each winding.</>}
          {names.includes('BendRadius') && <> <code>BendRadius</code> measures the bend along the wire centerline.</>}
          {names.includes('TipLength') && <> <code>TipLength</code> controls the straight ends after the bends.</>}
          {names.includes('LegAngle') && <> Set <code>LegAngle</code> between the arms. Change <code>FirstLeg</code> and <code>SecondLeg</code> separately.</>}
        </p>}
        {names.includes('StripThickness') && <p>Set <code>InnerDiameter</code> and <code>OuterDiameter</code> for the winding. Keep enough space between turns for <code>StripThickness</code>. <code>StripWidth</code> sets the axial width.</p>}
        {names.includes('InnerTabLength') && <p><code>InnerTabLength</code> measures from the horizontal centerline to the tab tip. Set the gap between the parallel ends with <code>HookGap</code> and the return length with <code>HookLength</code>. The outer diameter excludes the hook.</p>}
        {names.includes('FreeHeight') && <p>Set <code>Bore</code> and <code>OuterDiameter</code> for the mounting envelope. Keep the unloaded <code>FreeHeight</code> greater than <code>Thickness</code>.</p>}
        {names.includes('Camber') && <p>Set <code>Length</code> between the tips, <code>Camber</code> for the rise at the center and <code>MountBore</code> for the center hole.</p>}
        <p>The model shows the unloaded geometry. Spring force, working travel and fatigue life require separate calculations.</p>
      </>}
      {item.family === 'differential' && <p>Use <code>SideBore</code> for both outputs. Choose <code>CarrierAngle = 30 deg</code> and <code>SplitAngle = 0 deg</code> for equal rotation. Increase <code>SplitAngle</code> to 30° to hold the opposite output still.</p>}
      {item.group === 'motion/linear-guides' && <p>Start at <code>Position = 0 mm</code> to center the carriage. Adjust <code>Length</code> before setting the offset. This preset has {variant.specs.Travel} of total travel.</p>}
      {item.group === 'motion/couplings' && names.includes('InputBore') && <p>Set <code>InputBore</code> and <code>OutputBore</code> independently. Check the remaining wall thickness and insertion depth at each end.</p>}
      {item.id === 'universal-joint' && <p>Set <code>JointAngle = 0 deg</code> to align the shafts. Try <code>15 deg</code> to tilt the output fork.</p>}
      {item.id === 'cross-pin-pinion' && <p><code>HubLength</code> sets the axial projection. Keep <code>PinDiameter</code> below both <code>Bore</code> and <code>HubLength</code>.</p>}
      {item.group === 'motion/lead-screws' && <p>Use the same <code>Major</code> and <code>Pitch</code> on the screw and its nut. {item.id.startsWith('t8-') ?
        <>Match <code>Starts</code> as well. The {variant.specs['Axial pitch']} pitch and {variant.specs.Starts} {variant.specs.Starts === '1' ? 'start give' : 'starts give'} {variant.specs['Lead per turn']} per revolution.
          {item.source === 'Assembly' && <> Play <b>One turn and return</b>, or change <code>DriveAngle</code> with <code>Position = 0 mm</code> to start from the middle.</>}</> :
        <>Enter both in millimeters, even for Acme sizes. These single-start profiles advance one pitch per turn.</>}</p>}
      {item.group === 'motion/lead-screws' && names.includes('HoleSpacing') && <p>Set <code>HoleSpacing</code> to the center distance between the two mounting holes and <code>Hole</code> to their diameter. <code>FlangeOffset</code> measures from the long end of the hub to the near flange face. The opposite end projects by <code>NutLength - FlangeOffset - Thickness</code>.</p>}
      {item.group === 'fastening/inserts' && <p>Choose the thread before editing the insert envelope. Check the actual mounting hole and depth against the selected insert and base material.</p>}
      {names.includes('Stroke') && names.includes('Extension') && <p>Set <code>Stroke</code> first. Use <code>Extension = 0 mm</code> for the retracted position and <code>Extension = Stroke</code> for full travel.</p>}
      {item.group === 'motion/adapters' && <p>Set <code>Bore</code> for the shaft seat and <code>Outside</code> for the main body.{names.includes('Journal') && <> Use <code>Journal</code> and <code>JournalLength</code> for the projecting end.</>}</p>}
      {item.family === 'bearing' && <p>Start with <code>{variant.options['Bearing number']}</code> in the table. <code>Bore</code> sets the shaft diameter, <code>OuterDiameter</code> the {names.includes('BoltSpacing') ? 'insert' : 'outside'} diameter and <code>Width</code> the full axial size.
        {names.includes('CupWidth') && <> Set <code>CupWidth</code> and <code>ConeWidth</code> for the outer and inner rings separately.</>}
        {names.includes('RingWidth') && <> <code>RingWidth</code> controls the narrower outer ring.</>}
        {names.includes('GrooveSpacing') && <> <code>GrooveSpacing</code> spans the outer flanks of the two retaining grooves.</>}
        {names.includes('FlangeDiameter') && <> The flange is Ø{variant.specs['Flange diameter']} × {variant.specs['Flange thickness']}. Edit <code>FlangeDiameter</code> and <code>FlangeThickness</code> separately. The sleeve fits the housing up to the flange, so the seat depth starts at <code>Width − FlangeThickness</code>.</>}
        {names.includes('BoltCircle') && <> <code>BoltCircle</code> is the diameter through the four hole centers. <code>HoleDiameter</code> sets the clearance. The seat tool cuts the sleeve pocket only.</>}
        {variant.seatModel && <> Choose the same number in the seat tool. {names.includes('BoltSpacing') ?
          <>Set <code>SeatDepth</code> to the plate thickness and <code>SeatDiameter</code> to the shaft passage. Match <code>BoltSpacing</code> and <code>HoleDiameter</code> to the two mounting holes.</> :
          <>Set <code>SeatDepth</code> for the shoulder and add <code>DiameterAllowance</code> once across the diameter.</>}</>}
      </p>}
      {item.family === 'shoulder-screw' && <p>Use <code>ShoulderLength</code> for the distance from the head to the stop, and <code>ShoulderDiameter</code> for the pivot diameter. <code>ThreadLength</code> sets the reduced end including its relief. The shoulder stays smooth.</p>}
      {item.family === 'washer' && names.includes('Outer') && <p>Set <code>Bore</code> to the clearance diameter and <code>Outer</code> to the contact envelope. <code>Height</code> is the washer thickness.{names.includes('Chamfer') && <> <code>Chamfer</code> changes the bevel on the outer rim.</>}</p>}
      {item.family === 'pin' && <p>
        Set <code>Diameter</code> to the locating diameter. <code>{names.includes('Length') ? 'Length' : 'Height'}</code> sets the {item.id === 'clevis-pin' ? 'length below the head' : 'end-to-end length'}.
        {item.id === 'headless-clevis-pin' && <> <code>HoleDiameter</code> changes both holes. <code>EndDistance</code> measures from each end to the nearest hole center. The center spacing is <code>Length - 2 * EndDistance</code>.</>}
        {item.id === 'clevis-pin' && <> <code>HoleDiameter</code> sets the split pin hole size. <code>EndDistance</code> measures from the tip to the center of the cross hole.</>}
        {names.includes('Slot') && <> <code>Slot</code> sets the installed split width. Check the actual fit separately.</>}
      </p>}
      {item.family === 'nut' && <p>Choose the matching thread size first. <code>Width</code> sets the {item.id === 't-slot-nut' ? 'width of the square foot' : 'distance across the flats'} and <code>Height</code> sets the overall height.{names.includes('HexHeight') && <> <code>HexHeight</code> sets the height of the wrench flats.</>}</p>}
      {item.id === 'pilot-test-strip' && <p>Set <code>Nominal</code> to the screw diameter. <code>HoleOffset</code> adds the same amount to all three diameters. Adjust <code>Depth</code> and <code>Floor</code>, then save your changes as a new <code>.sc</code> file.</p>}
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
