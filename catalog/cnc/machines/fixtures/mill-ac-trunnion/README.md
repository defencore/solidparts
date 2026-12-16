# A/C tilting rotary table

A hollow servo tilts a cradle supported at both ends. The second servo turns the fixture plate about its own tilted axis.

Locate small parts for multi-face milling or evaluate the clearance of a compact five-axis machine.

Drive each rotor independently. Each output turns in the opposite direction by one hundredth of the input angle. C moves with A, so the work normal follows the cradle. The example models rigid drive ratios and installation envelopes. The selected servos have no brake. Provide independent support for the tilt load and protect both servos from chips and coolant. Check stiffness, cable sweep, work offsets and tool clearance on the actual setup.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- A travel — −45° to +45°
- C example — 0° to 180°
- A pivot — Z138 mm
- Table face — Z150 mm at home

## Installation

- Workholding — M6 on a 40 mm square, Ø18 mm center passage
- Output pattern — 6 × M5, 8 mm deep on Ø60 mm
- Output pilot — Ø25 H7, 3 mm projection on the mating face
- Actuator support — 6 × Ø5.6 mm on Ø118 mm
- Outboard support — Ø30 × 55 × 13 mm, sliding outer ring
- Base — 440 × 184 × 16 mm, M6 at X ±100 and ±200, Y ±75 mm

## Assembly sequence

1. Align the two uprights on a common datum. Set the A centerline 138 mm above the machine table.
2. Bore the cradle for the C servo. Route its harness with slack for both tilt limits.
3. Fit the right bearing against the journal shoulder and install its Ø30 circlip. Let the outer race float in the Ø55 H7 bore.
4. Center the left cheek on the Ø25 A pilot. Fit the six output screws before installing the C plate.
5. Indicate the C axis, calibrate both pivot offsets and test the angular limits with the tool clear.

## Mechanical bill of materials

- 8 × socket-head-cap (m6-25) — Clamp the base to the 25 mm grid with 9 mm thread engagement.
- 7 × socket-head-cap (m6-20) — Fit the upright screws from below before fastening the base.
- 2 × Harmonic Drive FHA-17C-100-US250 (default) — Fit the US250 version and specify a matching HA-800 series 3C-200 drive separately for each axis.
- 1 × fixture-cnc-6006-rs (default) — Seat the sealed bearing on the Ø30 trunnion journal with the seal clear of the shoulder.
- 1 × external-circlip (d30) — Locate the inner race in the Ø28.6 × 1.6 mm shaft groove.
- 12 × socket-head-cap (m5-16) — Attach the two output faces with 7 mm engagement.
- 12 × socket-head-cap (m5-20) — Fasten each support flange on a 118 mm bolt circle.
- 4 × socket-head-cap (m6-16) — Bolt the journal to the right cheek on a 52 mm pitch circle.
- 1 × fixture-cnc-ac-base (default) — Drill the grid and recess the upright screws from below.
- 1 × fixture-cnc-ac-support (default) — Bore Ø55 H7 to 15 mm and Ø48 through at 122 mm from the lower edge.
- 1 × fixture-cnc-ac-drive (default) — Bore Ø108.4 for the actuator body and tap six M5 holes.
- 1 × fixture-cnc-ac-cradle (default) — Mill the two cheeks and 13 mm floor from one blank. Leave a 3 mm projection for the left pilot.
- 1 × fixture-cnc-ac-face (default) — Turn the locating pilot, counterbore the servo screws to 23 mm and tap four M6 fixture holes 16 mm deep.
- 1 × fixture-cnc-ac-journal (default) — Turn the Ø30 bearing journal concentric to its flange.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide A servo, C servo, Trunnion plate, Support upright to see the drive.

- A servo rotor — Drive from -4500 to 4500 deg. Moves A rotor.
- Cradle tilt — Follows A servo rotor × -0.01. Moves Cradle, A output, C servo, C rim, Outboard inner race, Cradle journal, Journal ring.
- C servo rotor — Drive from -18000 to 0 deg. Moves C rotor.
- Work rotation — Follows C servo rotor × -0.01. Moves Trunnion plate, C output.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- A servo rotor (degrees) — 0 → -4500 → -4500 → 4500 → 0
- Cradle tilt (degrees) — 0 → 45 → 45 → -45 → 0
- C servo rotor (degrees) — 0 → 0 → -9000 → -18000 → 0
- Work rotation (degrees) — 0 → 0 → 90 → 180 → 0
