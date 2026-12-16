# Wire brake and take-up fixture

A slotted alignment jig holds the lower friction brake and upper powered take-up head at the machine spacing.

Bench setup for threading, contact alignment and measuring the drag of a matched pad pair.

The upper reel draws wire upwards. A spring lever presses two wet friction pads against the incoming wire below the cut. A grooved wheel turns the inlet through 90°.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Take-up ratio — 24:28 external gearing, 15.43 rpm nominal at 18 rpm motor speed
- Wire — Ø0.30 mm, upwards from the lower cartridge
- Brake — M5 × 0.8, five turns of adjustment, 2:1 lever
- Die spacing — 72 mm, Ø0.33 mm lands
- Wire advance — 150.8 mm per revolution at the illustrated radius

## Installation

- Waste reel — Ø0.30 wire at 24 mm centre radius in this pose. Trim drive speed against measured line travel as the reel fills. Remove the front M5 screw for reel changes.
- Supply — The short-run spool travels with the lower guide. Verify spindle drag and pad tension at both ends of the fill range. Change the take-up before it reaches the flanges.
- Threading — Stop the feed. Set Threading to 1 to lift the pad and 0 to close it. Never run with the lever open.
- Preload — BrakeTurns 0–5. Each turn compresses the spring 0.8 mm. Measure wet drag with a tension gauge. Turns are not a force calibration.
- Interface — The process generator and feedback electronics are external. The two reel ratios represent the illustrated fill radii. Check line speed and tension as the packs change.

## Assembly sequence

1. Align both guide lands with a straight gauge wire. Fit the inlet tube tangent to the wheel. Confirm both pads seat parallel.
2. Isolate power, open the brake and feed wire from the supply reel through the liner, around the wheel, between the pads and up through both guides. Secure it to the reel and close the brake.
3. Start at minimum preload. Pull at working speed with a gauge in the span. Adjust the screw, then check for marking, stick-slip and drift through the reel fill range.
4. Qualify the wire supply, motor current limit and loss-of-tension stop on a separate test rig before using process power.

## Mechanical bill of materials

- 1 × edm-tool-jig (default) — Tap eight M4 seats from one datum. Check the die centres with the plate vertical.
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

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Alignment spine, Lower tool plate, Upper tool plate, Take-up 24T pinion, Take-up geared spool, Take-up wire pack to see the drive.

- Take-up drive — Drive from 0 to 270 deg. Moves Take-up front sealed race, Take-up rear sealed race, Take-up geared spool, Take-up wire pack.
- Take-up motor — Follows Take-up drive × -1.1666667. Moves Take-up D shaft, Take-up 24T pinion, Take-up shaft screw.
- Supply reel — Follows Take-up drive × 0.96. Moves Supply bobbin, Supply wire pack, Supply front sealed race, Supply rear sealed race.
- Wire turn — Follows Take-up drive × 2.4. Moves Entry sheave, Entry outer race, Entry seal front, Entry seal rear.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Take-up drive (degrees) — 0 → 45 → 90 → 135 → 180 → 225 → 270
- Take-up motor (degrees) — 0 → -52.5 → -105 → -157.5 → -210 → -262.5 → -315
- Supply reel (degrees) — 0 → 43.2 → 86.4 → 129.6 → 172.8 → 216 → 259.2
- Wire turn (degrees) — 0 → 108 → 216 → 324 → 432 → 540 → 648
