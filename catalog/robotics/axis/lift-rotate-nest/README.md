# Lift-and-turn pallet locator

A short guided elevator raises the work above the locating stops before a rotary faceplate indexes it.

Inspect opposite faces of a small housing without handing it to a second gripper. Bolt its nest to the rotating rim.

Mount the worm table directly on the lift with the motor pointing away from the lift controller. Set the raised position high enough to clear the surrounding stops. Index only after the platform rises. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Programmed path — 32 mm clearance and 180° reorientation
- Lift per input turn — 1.2192 mm
- Table per input turn — 3 degrees

## Installation

- Base fixing — Lift base · 50 mm square
- Output interface — 4 × M4 on 25 mm square, Ø60 mm rotary table

## Mechanical bill of materials

- 1 × stage-x-vsr40a (default) — Mount the complete lift by its lower plate. Include the supplied mounting set. Leave the rear motor and adjuster clear.
- 1 × stage-x-rsw60a (default) — Install the indexer using the factory fixing set. Keep its motor transverse to the supporting slide. Route cables off the fixed housing.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Lift housing, Guided riser, Worm base to see the drive.

- Elevator — Follows Lift screw input × 0.0033866667. Moves Guided riser, Lift Nut, Lift deck, Worm base, Worm motor, Angle knob.
- Lift screw input — Drive from 0 to 9448.819 deg. Moves Lift Leadscrew, Lift Rotation mark.
- Part rotation — Follows Table worm input × 0.0083333333. Moves Worm wheel, Index rim.
- Table worm input — Drive from 0 to 21600 deg. Moves Table Worm shaft, Table Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Elevator (mm) — 0 → 32 → 32 → 0 → 32 → 32 → 0
- Lift screw input (degrees) — 0 → 9448.82 → 9448.82 → 0 → 9448.82 → 9448.82 → 0
- Part rotation (degrees) — 0 → 0 → 180 → 180 → 180 → 0 → 0
- Table worm input (degrees) — 0 → 0 → 21600 → 21600 → 21600 → 0 → 0
