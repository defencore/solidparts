# A-axis chuck and live center

A 4 to 1 timing drive indexes an 80 mm three-jaw chuck. A sliding quill carries a live center on two sealed bearings.

Set up small shafts for cross holes or flats on a mill with a 25 mm fixture grid.

One motor revolution gives a 90° index. Drive the quill separately to load stock. The live center follows the supported blank. Jaws hold a fixed diameter. Belt teeth, rolling elements, lock screws and scroll internals are simplified. Check runout, backlash and holding torque before cutting.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Center height — 90 mm
- Drive — 20 and 80 teeth, 300 mm pitch length
- Quill retraction — 18 mm

## Installation

- Chuck — Ø55 × 3.5 mm register, 3 × M6 on Ø66 mm
- Between faces — 160 mm from chuck face to center tip
- Spindle — Ø30 × 55 × 13 mm, two 6006 bearings with matched 6 mm spacers
- Quill — Ø36 H7/g6 slide and two 6001 bearings
- Base — 440 × 184 × 16 mm, M6 at X ±100 and ±200, Y ±75 mm

## Assembly sequence

1. Bore the Ø55 H7 spindle seat from behind and retain a 2 mm front shoulder. Align the Ø36 quill bore at Z90.
2. Install the bearing pair and matched spacers. Fit the rear cover and insert the preassembled chuck and spindle from the front.
3. Finish both pulley bores. Fit the 8.2 mm sleeve, key, wheel and end cap. Check freedom of rotation.
4. Align the pulley midplanes at X−150.9. Set 68.96 mm spacing and adjust belt tension before locking the motor.
5. Fit both quill circlips, indicate a test bar, lock the quill and verify each quarter turn unloaded.

## Mechanical bill of materials

- 1 × StepperOnline 23HS32-4004S (s57p3-82-47p14-38p1-1p6-4p8-5p2-8-21-15-0p5-0) — Match the 8 mm shaft, 38.1 mm register and driver current to the selected stepper.
- 4 × socket-head-cap (m5-10) — Attach the stepper flange to the tapped motor plate.
- 8 × socket-head-cap (m6-25) — Clamp the base to the 25 mm grid with 9 mm thread engagement.
- 10 × socket-head-cap (m6-20) — Fit the upright screws from below before fastening the base.
- 2 × fixture-cnc-6006-rs (default) — Seat two Ø30 × 55 × 13 mm sealed bearings in the common Ø55 H7 bore.
- 1 × fixture-cnc-a-inner (default) — Finish both faces in parallel. Match the two 6 mm spacers to avoid unintended bearing preload.
- 1 × fixture-cnc-a-outer (default) — Finish both faces in parallel. Match the two 6 mm spacers to avoid unintended bearing preload.
- 1 × fixture-cnc-a-hub (default) — Finish both faces in parallel. Match the two 6 mm spacers to avoid unintended bearing preload.
- 1 × fixture-cnc-a-cover (default) — Retain only the outer race. Tap four M4 holes in the housing.
- 1 × fixture-cnc-a-end (default) — Seat on the pulley hub with a 0.4 mm gap to the shaft end.
- 4 × socket-head-cap (m4-10) — Retain the two bearing outer rings with the rear cover.
- 3 × socket-head-cap (m4-12) — Draw the pulley against the ground spacer with the end cap.
- 3 × socket-head-cap (m6-16) — Fasten the chuck through the counterbores in the backplate.
- 1 × fixture-cnc-a-chuck (default) — Fit the Ø55 rear register and set the jaws for Ø24 stock.
- 1 × flat-point-set-screw (m6-12) — Lock the quill from above at X175. Back the screw off before retracting.
- 1 × internal-circlip (d28) — Retain the front outer race in a Ø29.4 × 1.3 mm groove.
- 1 × external-circlip (d12) — Retain the point shaft in the Ø11.5 × 1.1 mm groove.
- 2 × SKF 6001-2RSH (60012rs) — Fit sealed Ø12 × 28 × 8 mm bearings around the 35 mm spacer. Allow the rear outer ring to float.
- 1 × fixture-cnc-a-center (default) — Turn Ø36 g6. Cut opposed Ø28 H7 seats and the front circlip groove.
- 1 × fixture-cnc-a-point (default) — Grind the 60° nose concentric to the two Ø12 seats.
- 1 × fixture-cnc-a-sleeve (default) — Finish the Ø12.1 bore and grind both faces parallel.
- 1 × cup-point-set-screw (m3-4) — Lock the bored input hub on the motor shaft flat before mounting the plate.
- 1 × DIN 6880 · 8 × 7 × 50 mm (s8-7-50) — Cut a 20 mm square-ended key. Mill a 4 mm deep shaft seat and broach the 3.3 mm hub slot.
- 1 × fixture-cnc-a-pinion (default) — Order the 20-tooth HTD 3M blank. Finish Ø6 to Ø8 H7 and tap M3 through the Ø13 hub.
- 1 × fixture-cnc-a-wheel (default) — Bore the 80-tooth HTD 3M blank from Ø8 to Ø30 H7 and broach the keyway.
- 1 × fixture-cnc-a-loop (default) — Fit a 100-tooth loop over both pulleys.
- 1 × fixture-cnc-a-base (default) — Counterbore the upright fasteners from below.
- 1 × fixture-cnc-a-head (default) — Bore Ø55 H7 to 32 mm depth and Ø48 through.
- 1 × fixture-cnc-a-tail (default) — Finish the Ø36 sliding bore and tap the M6 quill lock.
- 1 × fixture-cnc-a-motor (default) — Register the motor on the Ø38.3 pilot bore.
- 1 × fixture-cnc-a-arbor (default) — Turn the Ø30 seats, chuck register and bearing shoulder concentrically. Cut a square-ended 8 mm keyway.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Headstock, Timing belt, Tailstock, Center quill, Driven pulley to see the drive.

- Index motor — Drive from 0 to 720 deg. Moves Stepper shaft, Input pulley.
- Chuck angle — Follows Index motor × 0.25. Moves Rear inner race, Nose inner race, Race spacer, Pulley spacer, Backplate, Spindle end cap, Scroll chuck, Jaw 1, Jaw 2, Jaw 3, Driven pulley, Pulley key.
- Quill retraction — Drive from 0 to 18 mm. Moves Center quill, Quill ring, Point outer race, Point left seal, Point right seal, Quill outer race, Quill left seal, Quill right seal.
- Live center — Follows Index motor × 0.25. Moves Live point, Point ring, Point inner race, Quill inner race, Point spacer.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Index motor (degrees) — 0 → 360 → 720 → 0 → 0
- Chuck angle (degrees) — 0 → 90 → 180 → 0 → 0
- Quill retraction (mm) — 0 → 0 → 0 → 0 → 18
- Live center (degrees) — 0 → 90 → 180 → 0 → 0
