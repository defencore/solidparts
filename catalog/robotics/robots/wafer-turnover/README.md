# Vacuum blade turnover

Equal links rotate in opposition to translate the wrist radially. An independent roll bearing flips the vacuum blade after retraction.

Inspect both faces of a small wafer before returning it to the cassette. Allow the full swept diameter around the flipper.

Specify the single vacuum line, flipper option and blade matched to the wafer. Confirm legacy unit availability. Check the controller map, load-port datum and air services. Couple the elbow at twice the opposite input angle. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 7
- Moving axes — 6
- Controlled axes — R · θ · Z · flip
- Link pitch — 5.25 in · 133.35 mm
- Nominal lift — 13.3 in · 337.82 mm
- Blade travel used — 140.70 mm

## Installation

- Mounting — Bottom mount · illustrative foot holes only, transfer the supplied mounting template
- End tooling — Order the wafer blade with the robot. Profile, offsets and vacuum ports are representative.

## Mechanical bill of materials

- 1 × unit-wafer-turnover (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Elevator — Drive from 0 to 118 mm. Moves Lift tube.
- Common swivel — Drive from 0 to 72 deg. Moves Rotation bearing.
- A radial input — Drive from -49 to 0 deg. Moves A link 1.
- A elbow follower — Follows A radial input × -2. Moves A link 2, A elbow.
- A blade heading — Follows A radial input × 1. Moves A bearing, Flip drive.
- Blade inversion — Drive from 0 to 180 deg. Moves Roll flange, Vacuum blade.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Elevator (mm) — 0 → 0 → 9 → 9 → 118 → 118 → 118 → 0
- Common swivel (degrees) — 0 → 0 → 0 → 0 → 72 → 72 → 72 → 0
- A radial input (degrees) — 0 → -49 → -49 → 0 → 0 → 0 → 0 → 0
- A elbow follower (degrees) — 0 → 98 → 98 → 0 → 0 → 0 → 0 → 0
- A blade heading (degrees) — 0 → -49 → -49 → 0 → 0 → 0 → 0 → 0
- Blade inversion (degrees) — 0 → 0 → 0 → 0 → 0 → 180 → 0 → 0
