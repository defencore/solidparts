# Two-station pallet exchange

A servo swings two opposed work plates through half a turn. Both nests remain level throughout the exchange.

Alternate two 1,200 × 800 mm fixtures between robotic seal dispensing and a separate pallet transfer station.

Clear the table before each transfer. Move through −180° and reverse to unwind the energy supply. The twin decks represent the recommended work plates. Include them with the station order. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Inspect the underside. In this illustrative final stage a 15-tooth pinion drives the 45-tooth hollow output in reverse. The upstream servo gearhead is simplified. Hide Servo, Reduction case, Bearing rim, Pedestal, Foundation. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 2
- Change — 180° out and back
- Station pitch in layout — 900 mm

## Installation

- Work plate — 2 × 1,200 × 800 mm
- Deck elevation — 719 mm
- Deck sweep in layout — Ø2,081 mm before tooling

## Mechanical bill of materials

- 1 × kp1-v2t500 (default) — Order the electrical station changer with two matching work plates or specify the equivalent decks separately.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Servo, Reduction case, Bearing rim, Pedestal, Foundation to see the drive.

- Station exchange — Follows Indexer pinion × -0.33333333. Moves Table wheel, Table spindle, Exchange hub, Runner A, Runner B, Bridge, Work plate A, Work plate B.
- Indexer pinion — Drive from 0 to 540 deg. Moves Motor rotor, Gearhead spindle, Servo pinion.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Station exchange (degrees) — 0 → 0 → -90 → -180 → -180 → -90 → 0
- Indexer pinion (degrees) — 0 → 0 → 270 → 540 → 540 → 270 → 0
