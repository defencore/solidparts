# Four-axis immersion wire EDM

Two stacked CoreXY stages steer the lower and upper wire guides around a stationary workpiece in a recirculating bath.

Straight and tapered wire paths through conductive stock. Check generator, gap control and flushing separately.

The upper reel draws wire upwards. A spring lever presses two wet friction pads against the incoming wire below the cut. A grooved wheel turns the inlet through 90°.

## Mechanical data

- Cycle steps — 6
- Moving axes — 42
- Portal stroke — 200 × 100 mm XY and UV mechanical envelope
- Motion conversion — Two open 2 mm pitch belts per level. Each 16-tooth drive advances 32 mm per revolution.
- Motor angles — Degrees positive about Z. A = 11.25(U+V), B = 11.25(U−V), C = 11.25(Y−X), D = −11.25(X+Y), coordinates in mm.
- Working plane — Z165 mm, fixed vise on a 224 × 122 mm through window
- Bath — 550 × 350 mm clear, spillway at Z197. About 38 L before displacement
- Flushing — Two banks of nine Ø1.5 jets feed above and below the work
- Return — Open overflow → Ø20 gravity line → settling weir → screened pump
- Water circuit — 1 µm nominal full-flow filter, metered mixed-bed side loop with conductivity probe
- Take-up ratio — 24:28 external gearing, 15.43 rpm nominal at 18 rpm motor speed
- Wire — Ø0.30 mm, upwards from the lower cartridge
- Brake — M5 × 0.8, five turns of adjustment, 2:1 lever
- Die spacing — 72 mm, Ø0.33 mm lands
- Wire advance — 150.8 mm per revolution at the illustrated radius

## Installation

- Portal datum — Head back at Y22. M4 rectangle 50 × 32 mm on Z70 and Z260. Limit taper to the guide aperture.
- Belt preview — Use Cycle 0 to 100 for variable spans. Use Inside for free drag in SolidCraft to hide spans that depend on the cycle.
- Wet stage — Have the supplier approve immersed bearings, pulley materials and belt compound. Isolate motors from splash.
- Vise — 240 mm nominal span. Check clamp overlap and wire approach before starting the cycle.
- Level — The operating water line rises above the spillway lip with flow. Qualify pump flow, head, overflow and freeboard together.
- Process checks — Provide a guarded cell, isolated process supply, gap control and independent trips for high level, dry run and loss of wire tension.
- Waste reel — Ø0.30 wire at 24 mm centre radius in this pose. Trim drive speed against measured line travel as the reel fills. Remove the front M5 screw for reel changes.
- Supply — The short-run spool travels with the lower guide. Verify spindle drag and pad tension at both ends of the fill range. Change the take-up before it reaches the flanges.
- Threading — Stop the feed. Set Threading to 1 to lift the pad and 0 to close it. Never run with the lever open.
- Preload — BrakeTurns 0–5. Each turn compresses the spring 0.8 mm. Measure wet drag with a tension gauge. Turns are not a force calibration.
- Interface — The process generator and feedback electronics are external. The two reel ratios represent the illustrated fill radii. Check line speed and tension as the packs change.
- Motion — Use Cycle 0–100 to update the wire and belt lengths. Cycle = −1 allows independent rigid joint tests. The example uses ±32 mm X, ±20 mm Y and up to 2.24 mm relative offset.

## Assembly sequence

1. Level and anchor the cabinet. Seat the immersion tank, then indicate the fixed work plane and align both jaw faces.
2. Connect the screened pump through the sediment filter. Feed the wash bars from the tee and return the metered resin branch to the clean chamber.
3. With process power isolated, verify drainage, water rise at maximum flow, pressure drop, conductivity and level switch operation. Check submerged parts for leaks.
4. Recheck head travel above and below the work with clamps installed. Confirm wire straightness and wash balance at both travel limits.
5. Align both guide lands with a straight gauge wire. Fit the inlet tube tangent to the wheel. Confirm both pads seat parallel.
6. Isolate power, open the brake and feed wire from the supply reel through the liner, around the wheel, between the pads and up through both guides. Secure it to the reel and close the brake.
7. Start at minimum preload. Pull at working speed with a gauge in the span. Adjust the screw, then check for marking, stick-slip and drift through the reel fill range.
8. Qualify the wire supply, motor current limit and loss-of-tension stop on a separate test rig before using process power.

## Mechanical bill of materials

- 1 × edm-xy-post-a (default) — Drill the two seat pairs before drilling the motor plate holes. Isolate the ground foot from glass with a full-width pad.
- 1 × edm-xy-post-c (default) — Drill the two seat pairs before drilling the motor plate holes. Isolate the ground foot from glass with a full-width pad.
- 1 × edm-xy-post-b (default) — Drill the two seat pairs before drilling the motor plate holes. Isolate the ground foot from glass with a full-width pad.
- 1 × edm-xy-post-d (default) — Drill the two seat pairs before drilling the motor plate holes. Isolate the ground foot from glass with a full-width pad.
- 4 × edm-xy-stretcher (default) — Face all four to match. Tap M4 × 12 on the ends and dowel after squaring.
- 16 × socket-head-cap (m5-35) — Lock the corner plates to the uprights through the transverse bolt pairs. Recess heads from outside.
- 8 × socket-head-cap (m4-20) — Attach each motor plate to its upright with two M4 screws.
- 16 × socket-head-cap (m4-25) — Fasten the crossbars to the ends of the corner plates.
- 4 × edm-xy-608 (default) — Specify a corrosion-resistant sealed unit approved for the dielectric. Float the dry upper outer race.
- 4 × edm-xy-rail-270 (default) — Match the ground stainless shafts to the wet bushings. Clamp at both ends.
- 16 × edm-xy-bush (default) — Press into the finished H7 seat and gauge after fitting. Allow for wet running clearance.
- 4 × edm-xy-rail-400 (default) — Insert through the end blocks and both saddle liners. Set axes parallel before locking.
- 8 × edm-xy-shoe (default) — Deburr all four edges. Slip a shoe in front of each belt end to spread the M3 clamping load.
- 2 × edm-xy-saddle (default) — Mirror the saddle vertically for the lower tool. Mill four end slots and tap the M3 belt clamps. Fit pressure shoes under the screws.
- 4 × edm-xy-motor (default) — Mount all four motors on the dry side. Use an isolated driver channel per motor and verify current and torque under load.
- 1 × edm-xy-mount-c (default) — Clamp to the upright and align the shaft before locking. Register the NEMA pilot on the motor side.
- 1 × edm-xy-quill-c (default) — Turn the pulley journal concentric with both bearing seats. Grind the Ø8 shoulder and secure the coupling.
- 2 × edm-xy-coupler (default) — Locate the compliant coupler above the upper bearing. Allow a 2 mm gap between the shaft ends.
- 4 × edm-xy-pulley (default) — Lock on the 5 mm journal. Fit the boss on the exposed end on the lower stage. Use a stainless wet-duty part for the submerged pair.
- 8 × edm-xy-pin-8 (default) — Secure the M3 end in the carrier. Support the inner race on the integral spacer. Confirm clearance under the head.
- 4 × edm-xy-back-idler (default) — Select corrosion-resistant hardware with sealed bearings. Match the effective pitch radius of both idlers after measuring the belt.
- 12 × edm-xy-return-idler (default) — Select corrosion-resistant hardware with sealed bearings. Match the effective pitch radius of both idlers after measuring the belt.
- 2 × edm-xy-belt-x (default) — Route the smooth back around the first truck pulley. Set matching preload at the saddle slots and trim excess. Verify dielectric compatibility of the wet belts.
- 1 × edm-xy-mount-d (default) — Clamp to the upright and align the shaft before locking. Register the NEMA pilot on the motor side.
- 1 × edm-xy-quill-d (default) — Turn the pulley journal concentric with both bearing seats. Grind the Ø8 shoulder and secure the coupling.
- 8 × edm-xy-pin-22 (default) — Secure the M3 end in the carrier. Support the inner race on the integral spacer. Confirm clearance under the head.
- 1 × edm-xy-bracket-xy00 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-bracket-xy02 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-truck-xy0 (default) — Press the two H bushings into the through bore. Set the paired idler pin seats normal to the belt planes.
- 1 × edm-xy-bracket-xy20 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-bracket-xy22 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-truck-xy2 (default) — Press the two H bushings into the through bore. Set the paired idler pin seats normal to the belt planes.
- 1 × edm-xy-mount-a (default) — Clamp to the upright and align the shaft before locking. Register the NEMA pilot on the motor side.
- 2 × edm-xy-belt-u (default) — Route the smooth back around the first truck pulley. Set matching preload at the saddle slots and trim excess. Verify dielectric compatibility of the wet belts.
- 1 × edm-xy-mount-b (default) — Clamp to the upright and align the shaft before locking. Register the NEMA pilot on the motor side.
- 1 × edm-xy-bracket-uv00 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-bracket-uv02 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-truck-uv0 (default) — Press the two H bushings into the through bore. Set the paired idler pin seats normal to the belt planes.
- 1 × edm-xy-bracket-uv20 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-bracket-uv22 (default) — Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.
- 1 × edm-xy-truck-uv2 (default) — Press the two H bushings into the through bore. Set the paired idler pin seats normal to the belt planes.
- 16 × socket-head-cap (m3-10) — Secure the four dry stepper motors to their seats.
- 8 × flat-point-set-screw (m4-12) — Recess into the corner blocks to lock each end of the longitudinal rails.
- 8 × flat-point-set-screw (m4-6) — Secure the transverse rails in the trucks. Fit from the outer face.
- 12 × flat-point-set-screw (m3-4) — Clamp the belt ends against individual shoes and lock each pulley boss.
- 1 × edm-bath-bed (default) — Surface the tank pad. Bore for the two vertical risers and tap M6 from underneath for the filter bridges.
- 1 × edm-bath-floor (default) — Anchor the full base on a rigid, diagonally braced service cabinet. Clear both pump foot seals below the reservoir.
- 4 × edm-bath-post (default) — Machine all four supports together. Tap M8 at both ends.
- 4 × socket-head-cap (m8-25) — Secure the bath bed plate to the four columns.
- 4 × socket-head-cap (m8-30) — Fix the columns through the plinth.
- 1 × edm-bath-tank (default) — Weld the work supports before machining their seating faces together. Passivate the welds and leak-test before mounting the motion system. Fit retaining stops at the bed.
- 1 × edm-bath-drain (default) — Seal the skimming box and leave the receiver vented. Support the elbows and fit a break union for cleaning.
- 1 × edm-bath-distributor (default) — Pass both outlets through sealed wall glands to the spray bars. Confirm balanced flow with the workpiece in place.
- 1 × edm-bath-lower-bar (default) — Drill nine Ø1.5 jets on 25 mm centers and close the ends after deburring. Restrain the inlet in its wall gland.
- 1 × edm-bath-upper-bar (default) — Drill nine Ø1.5 jets on 25 mm centers and close the ends after deburring. Restrain the inlet in its wall gland.
- 1 × edm-bath-fixture (default) — Face the underside and bolt to the tank ledges. Indicate the top from both wire guides and provide a dedicated work connection.
- 1 × edm-bath-fixed-jaw (default) — Set the inner face as the X datum before locking the bolts.
- 1 × edm-bath-sliding-jaw (default) — Snug the jaw against the blank with the horizontal screw, then lock both slot bolts.
- 1 × edm-bath-thrust-jaw (default) — Tap the transverse M6 hole through the centreline for the jacking screw.
- 10 × socket-head-cap (m6-25) — Attach the bridge and lock all three jaw blocks. Use stainless hardware in the bath.
- 1 × socket-head-cap (m6-40) — Advance the sliding jaw through the threaded thrust block. Use a stainless screw.
- 1 × edm-settler (default) — Weld the partition liquid-tight. Return to the left chamber, skim across the weir to the suction side. Clean out trapped fines separately.
- 1 × edm-tank-cover (default) — Keep the vent clear. Provide split grommets around the removable pipes and probes.
- 1 × edm-float (default) — Specify a compatible level switch and independent low suction protection. Verify trip and reset heights in both chambers.
- 1 × edm-conductivity (default) — Use the supplied sensor with a mating adapter on the clean side. Include the panel meter and cable. Check calibration in the working range.
- 1 × edm-flush-pump (default) — Select a water-compatible sealed drive by the measured head at both jets with a loaded cartridge. Specify relief, low-level trip and an inlet screen. Check inlet submergence.
- 2 × socket-head-cap (m5-30) — Fit the pump foot with sealed washers and captive nuts beneath the tank. Provide access through the bench.
- 2 × ISO 4032 M5 (m5) — Retain both pump feet from below through the service holes.
- 2 × edm-filter-body (default) — Use two complete housings with their seals, caps and support brackets. Allow front access for bowl withdrawal. Confirm cap tapping and matching adapters.
- 1 × edm-sediment (default) — Full flow after the strainer. Monitor differential pressure. Check the rating against actual particulate loading.
- 1 × edm-polisher (default) — Fit on the metered side stream only. Check end seal compression and track conductivity in the clean compartment.
- 2 × edm-filter-bracket (default) — Match drill the supplier bracket to the blank. Drill the deck pattern from below without breaking into the slide mounts.
- 8 × socket-head-cap (m6-35) — Attach the filter bridges to the underside of the base before installing the caps.
- 1 × edm-metering-orifice (default) — Start with a pilot bore and qualify the final restrictor against measured flow through the resin. A bore alone does not regulate pressure.
- 1 × edm-pressure (default) — Use compatible impulse lines across the particle housing. Confirm port, gauge range and change limit against pump and filter data.
- 1 × edm-pump-tube (default) — Connect to the left filter inlet. Retain the high-side tap and fit a service union at the cap.
- 1 × edm-splitter (default) — Feed the jets from the branch. Use a metering valve at the second cap inlet. Keep the low-side tap upstream of the restriction.
- 1 × edm-di-return (default) — Join the resin outlet to the vented clean compartment. Confirm actual flow with a low-flow meter and avoid siphoning.
- 1 × edm-tool-lower-plate (default) — Face the rear datum, drill and counterbore the four saddle holes, then fit the locating hardware.
- 1 × edm-tool-upper-plate (default) — Face the rear datum, drill and counterbore the four saddle holes, then fit the locating hardware.
- 8 × socket-head-cap (m4-12) — Seat both tools flush on the carriages before fitting the reel drive.
- 1 × edm-tool-block (default) — Tap M5 × 0.8 through the nose and two rear M3 seats. Mount from the back of the plate.
- 13 × socket-head-cap (m3-12) — Secure the brake block in the rear counterbores before attaching the plate. Locate the wire anvil from the rear of the lower tool plate. Mount the insulated blocks from behind before fitting the plates. Attach the take-up gearmotor from the rear. Recess all four heads below the mounting plane. Secure the inlet guide from behind the lower plate.
- 1 × edm-tool-pin (default) — Polish the journal and cut an M4 end. Seat the shoulder on the plate without clamping the lever.
- 1 × edm-tool-lever (default) — Ream the pivot. Press the exposed tab away from the wire to thread the brake. Keep the pad face parallel to the wire.
- 1 × edm-tool-pivot-spacer (default) — Place between the lever and plate. Verify the lever swings freely after seating the shoulder.
- 1 × edm-tool-anvil (default) — Grind the pad land parallel to the through wire. Align with the inlet wheel at neutral.
- 2 × edm-tool-pads (default) — Bond one pad per jaw. Condition the pair in the working fluid, then measure pulling force and inspect the wire for scoring.
- 1 × edm-tool-adjuster (default) — Knurl the rim and mark one reference dot. Turn inward to compress the spring. The stop collar is fitted after threading the screw through the block.
- 1 × edm-tool-follower (default) — Polish the spherical nose and assemble the pilot into the spring. Check central contact throughout lever travel.
- 1 × edm-tool-spring (default) — Request a spring with matched end seats and a measured rate. Measure solid height and verify reserve at full release.
- 1 × edm-tool-guide (default) — Machine upper and lower pockets as a mirrored pair. Bond the die on the outer shoulder. Keep adhesive away from its bore.
- 2 × edm-tool-diamond (default) — Match the guide pair to the measured wire diameter and runout. Check both entry radii and the short bearing lands.
- 2 × edm-tool-contact (default) — Lap the contact face. Fit an insulated lead with a tag under the front screw, then check sliding contact through the entire stroke.
- 2 × socket-head-cap (m3-16) — Secure the contact shoes and lead tags.
- 1 × edm-take-motor (default) — Confirm the output flat, axial M3 thread, rear tapped pattern, duty and torque with the supplier before drilling. Mount the motor from behind the removable plate.
- 5 × socket-head-cap (m3-8) — Retain the motor pinion against its D flat with a locking patch on the axial screw. Fix the shoulder stud to the upper plate before fitting the reel.
- 1 × edm-take-pinion (default) — Broach the D seat and hob the tooth form. Verify engagement by hand through one complete mesh cycle.
- 1 × edm-take-stud (default) — Turn the journal and rear shoulder in one setup. Tap M5 × 11 axially and recess the four M3 mounting screws.
- 2 × edm-take-bearing (default) — Seat the two sealed bearings from opposite ends of the reel. Apply the clamping force to the inner rings.
- 1 × edm-take-spacer (default) — Face both ends square. Check bearing end float with the retainer installed.
- 1 × edm-take-washer (default) — Face both ends square. Check bearing end float with the retainer installed.
- 1 × socket-head-cap (m5-10) — The front M5 screw and washer retain only the inner race stack. Remove them and slide the reel and bearings off together.
- 1 × edm-take-reel (default) — Turn both bearing seats, cut a module 2 gear on the front face and deburr the Ø1.2 leader eye. Start the wire at the eye before winding the first layer.
- 1 × edm-tool-bobbin (default) — Machine the 625 seats from the two faces. Deburr the threading eye. Install after tightening the lower saddle screws.
- 1 × edm-tool-wire (default) — Transfer a short, evenly wound length to the lower bobbin. Confirm residual curl, wet sliding drag and usable take-up capacity before cutting.
- 1 × edm-tool-reel-centre (default) — Face square and check that the clamp acts on the inner races only.
- 1 × edm-tool-reel-rear (default) — Face square and check that the clamp acts on the inner races only.
- 1 × edm-tool-spindle (default) — Turn the journal, thread the end M4 and broach the 3 mm hex. Confirm the spool coasts without binding.
- 1 × edm-tool-tube (default) — Polish both entry tapers. Check wire travel at both edges of the supply pack.
- 1 × edm-tool-inlet (default) — Locate the liner on the lower tangent before tightening the rear screw.
- 1 × edm-tool-sheave (default) — Polish edges of the 0.50 mm groove. Indicate the root concentric to the bearing seat.
- 3 × sealed-ball-bearing (6252rs) — Select a corrosion-resistant 5 × 16 × 5 bearing qualified for the working fluid. Verify starting torque when wet. Two support the spool, one carries the inlet sheave.
- 1 × edm-tool-sheave-pin (default) — Tap the plate M4 and seat the journal on the plate.
- 1 × edm-tool-sheave-spacer (default) — Clamp only the inner ring with the turned spacer.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cutting strand, C belt out, C belt front, C belt return, C belt in, D belt out, D belt front, D belt return, D belt in, A belt out, A belt front, A belt return, A belt in, B belt out, B belt front, B belt return, B belt in, Base plate, Immersion tank, Settling tank, Reservoir cover, Pump casing, Intake screen, Particle head, Particle sump, Resin head, Resin sump, Lower tool plate, Upper tool plate, Take-up 24T pinion, Take-up geared spool, Take-up wire pack to see the drive.

- Lower Y — Drive from -20 to 20 mm. Moves XY left rail truck, XY left rail truck bush -1, XY left rail truck bush 1, XY right rail truck, XY right rail truck bush -1, XY right rail truck bush 1, XY cross shaft -1, XY cross shaft 1, C out truck shoulder stud, C in truck shoulder stud, C wrap out, C wrap in, C belt out, C belt in, D out truck shoulder stud, D in truck shoulder stud, D wrap out, D wrap in, D belt out, D belt in.
- Lower X — Drive from -32 to 32 mm. Moves XY tool saddle, XY cross shaft -1 sleeve -1, XY cross shaft -1 sleeve 1, XY cross shaft 1 sleeve -1, XY cross shaft 1 sleeve 1, XY belt shoe left 34, XY belt shoe left 48, XY belt shoe right 34, XY belt shoe right 48, Lower tool plate, Lower saddle screw 1, Lower saddle screw 2, Lower saddle screw 3, Lower saddle screw 4, Brake threaded block, Brake pivot, Brake lever, Brake pivot spacer, Brake fixed anvil, Brake fixed pad, Brake pressure pad, Brake screw, Brake follower, Brake spring, Lower guide block, Lower wire die, Lower guide fixing -5, Lower guide fixing 12, Lower carbide pickup, Lower contact screw, Supply front inner race, Supply rear inner race, Supply centre spacer, Supply rear spacer, Supply spindle, Inlet wire, Entry wire bend, Rising strand, Entry liner, Entry clamp, Entry fixing, Entry inner race, Entry shoulder pin, Entry thrust spacer.
- Upper V — Drive from -21 to 21 mm. Moves UV left rail truck, UV left rail truck bush -1, UV left rail truck bush 1, UV right rail truck, UV right rail truck bush -1, UV right rail truck bush 1, UV cross shaft -1, UV cross shaft 1, A out truck shoulder stud, A in truck shoulder stud, A wrap out, A wrap in, A belt out, A belt in, B out truck shoulder stud, B in truck shoulder stud, B wrap out, B wrap in, B belt out, B belt in.
- Upper U — Drive from -34 to 34 mm. Moves UV tool saddle, UV cross shaft -1 sleeve -1, UV cross shaft -1 sleeve 1, UV cross shaft 1 sleeve -1, UV cross shaft 1 sleeve 1, UV belt shoe left 34, UV belt shoe left 48, UV belt shoe right 34, UV belt shoe right 48, Upper tool plate, Upper saddle screw 1, Upper saddle screw 2, Upper saddle screw 3, Upper saddle screw 4, Upper guide block, Upper wire die, Upper guide fixing -5, Upper guide fixing 12, Upper carbide pickup, Upper contact screw, Take-up worm case, Take-up motor can, Take-up mount screw 1, Take-up mount screw 2, Take-up mount screw 3, Take-up mount screw 4, Take-up shoulder stud, Take-up stud bolt 1, Take-up stud bolt 2, Take-up stud bolt 3, Take-up stud bolt 4, Take-up front inner race, Take-up rear inner race, Take-up spacer, Take-up washer, Take-up release screw, Winding strand.
- C CoreXY reference — Follows Lower X × -11.25. Carries C CoreXY turn.
- C CoreXY turn — Follows Lower Y × 11.25. Moves C motor shaft, C downshaft, C shaft coupler, C 16T drive.
- C out truck turn — Follows Lower X × 9. Moves C out truck pulley, C out truck races.
- C in truck turn — Follows Lower X × -9. Moves C in truck pulley, C in truck races.
- C return elbow reference — Follows Lower X × -9. Carries C return elbow turn.
- C return elbow turn — Follows Lower Y × 9. Moves C return elbow pulley, C return elbow races.
- C cross elbow reference — Follows Lower X × -9. Carries C cross elbow turn.
- C cross elbow turn — Follows Lower Y × 9. Moves C cross elbow pulley, C cross elbow races.
- D CoreXY reference — Follows Lower X × -11.25. Carries D CoreXY turn.
- D CoreXY turn — Follows Lower Y × -11.25. Moves D motor shaft, D downshaft, D shaft coupler, D 16T drive.
- D out truck turn — Follows Lower X × 9. Moves D out truck pulley, D out truck races.
- D in truck turn — Follows Lower X × -9. Moves D in truck pulley, D in truck races.
- D return elbow reference — Follows Lower X × -9. Carries D return elbow turn.
- D return elbow turn — Follows Lower Y × -9. Moves D return elbow pulley, D return elbow races.
- D cross elbow reference — Follows Lower X × -9. Carries D cross elbow turn.
- D cross elbow turn — Follows Lower Y × -9. Moves D cross elbow pulley, D cross elbow races.
- A CoreXY reference — Follows Upper U × 11.25. Carries A CoreXY turn.
- A CoreXY turn — Follows Upper V × 11.25. Moves A motor shaft, A 16T drive.
- A out truck turn — Follows Upper U × -9. Moves A out truck pulley, A out truck races.
- A in truck turn — Follows Upper U × 9. Moves A in truck pulley, A in truck races.
- A return elbow reference — Follows Upper U × 9. Carries A return elbow turn.
- A return elbow turn — Follows Upper V × 9. Moves A return elbow pulley, A return elbow races.
- A cross elbow reference — Follows Upper U × 9. Carries A cross elbow turn.
- A cross elbow turn — Follows Upper V × 9. Moves A cross elbow pulley, A cross elbow races.
- B CoreXY reference — Follows Upper U × 11.25. Carries B CoreXY turn.
- B CoreXY turn — Follows Upper V × -11.25. Moves B motor shaft, B 16T drive.
- B out truck turn — Follows Upper U × -9. Moves B out truck pulley, B out truck races.
- B in truck turn — Follows Upper U × 9. Moves B in truck pulley, B in truck races.
- B return elbow reference — Follows Upper U × 9. Carries B return elbow turn.
- B return elbow turn — Follows Upper V × -9. Moves B return elbow pulley, B return elbow races.
- B cross elbow reference — Follows Upper U × 9. Carries B cross elbow turn.
- B cross elbow turn — Follows Upper V × -9. Moves B cross elbow pulley, B cross elbow races.
- Suction chamber float — Drive from -20 to 10 mm. Moves Level float.
- Dielectric pump rotor — Drive from 0 to 720 deg. Moves Flush impeller.
- Take-up drive — Drive from 0 to 270 deg. Moves Take-up front sealed race, Take-up rear sealed race, Take-up geared spool, Take-up wire pack.
- Take-up motor — Follows Take-up drive × -1.1666667. Moves Take-up D shaft, Take-up 24T pinion, Take-up shaft screw.
- Supply reel — Follows Take-up drive × 0.96. Moves Supply bobbin, Supply wire pack, Supply front sealed race, Supply rear sealed race.
- Wire turn — Follows Take-up drive × 2.4. Moves Entry sheave, Entry outer race, Entry seal front, Entry seal rear.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Lower Y (mm) — 0 → 20 → -20 → -20 → 20 → 20 → 0
- Lower X (mm) — 0 → 32 → 32 → -32 → -32 → 32 → 0
- Upper V (mm) — 0 → 21 → -21 → -19 → 19 → 21 → 0
- Upper U (mm) — 0 → 34 → 30 → -34 → -30 → 34 → 0
- C CoreXY reference (degrees) — -0 → -360 → -360 → 360 → 360 → -360 → -0
- C CoreXY turn (degrees) — 0 → 225 → -225 → -225 → 225 → 225 → 0
- C out truck turn (degrees) — 0 → 288 → 288 → -288 → -288 → 288 → 0
- C in truck turn (degrees) — 0 → -288 → -288 → 288 → 288 → -288 → 0
- C return elbow reference (degrees) — -0 → -288 → -288 → 288 → 288 → -288 → -0
- C return elbow turn (degrees) — 0 → 180 → -180 → -180 → 180 → 180 → 0
- C cross elbow reference (degrees) — -0 → -288 → -288 → 288 → 288 → -288 → -0
- C cross elbow turn (degrees) — 0 → 180 → -180 → -180 → 180 → 180 → 0
- D CoreXY reference (degrees) — -0 → -360 → -360 → 360 → 360 → -360 → -0
- D CoreXY turn (degrees) — -0 → -225 → 225 → 225 → -225 → -225 → -0
- D out truck turn (degrees) — 0 → 288 → 288 → -288 → -288 → 288 → 0
- D in truck turn (degrees) — 0 → -288 → -288 → 288 → 288 → -288 → 0
- D return elbow reference (degrees) — -0 → -288 → -288 → 288 → 288 → -288 → -0
- D return elbow turn (degrees) — -0 → -180 → 180 → 180 → -180 → -180 → -0
- D cross elbow reference (degrees) — -0 → -288 → -288 → 288 → 288 → -288 → -0
- D cross elbow turn (degrees) — -0 → -180 → 180 → 180 → -180 → -180 → -0
- A CoreXY reference (degrees) — 0 → 382.5 → 337.5 → -382.5 → -337.5 → 382.5 → 0
- A CoreXY turn (degrees) — 0 → 236.25 → -236.25 → -213.75 → 213.75 → 236.25 → 0
- A out truck turn (degrees) — 0 → -306 → -270 → 306 → 270 → -306 → 0
- A in truck turn (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- A return elbow reference (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- A return elbow turn (degrees) — 0 → 189 → -189 → -171 → 171 → 189 → 0
- A cross elbow reference (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- A cross elbow turn (degrees) — 0 → 189 → -189 → -171 → 171 → 189 → 0
- B CoreXY reference (degrees) — 0 → 382.5 → 337.5 → -382.5 → -337.5 → 382.5 → 0
- B CoreXY turn (degrees) — -0 → -236.25 → 236.25 → 213.75 → -213.75 → -236.25 → -0
- B out truck turn (degrees) — 0 → -306 → -270 → 306 → 270 → -306 → 0
- B in truck turn (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- B return elbow reference (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- B return elbow turn (degrees) — -0 → -189 → 189 → 171 → -171 → -189 → -0
- B cross elbow reference (degrees) — 0 → 306 → 270 → -306 → -270 → 306 → 0
- B cross elbow turn (degrees) — -0 → -189 → 189 → 171 → -171 → -189 → -0
- Suction chamber float (mm) — 0 → 10 → 6 → -8 → -20 → -8 → 0
- Dielectric pump rotor (degrees) — 0 → 120 → 240 → 360 → 480 → 600 → 720
- Take-up drive (degrees) — 0 → 45 → 90 → 135 → 180 → 225 → 270
- Take-up motor (degrees) — 0 → -52.5 → -105 → -157.5 → -210 → -262.5 → -315
- Supply reel (degrees) — 0 → 43.2 → 86.4 → 129.6 → 172.8 → 216 → 259.2
- Wire turn (degrees) — 0 → 108 → 216 → 324 → 432 → 540 → 648
