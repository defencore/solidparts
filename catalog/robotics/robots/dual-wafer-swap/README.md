# Twin radial wafer exchange

Two independent radial mechanisms share the swivel and elevator. One retracts before the common stage turns to present the opposite blade.

Study a wafer swap at opposed ports. One blade withdraws a processed wafer and the other advances an incoming wafer after a half turn.

Specify the 300 mm elevator and matched wafer blades. Verify the base template and port datums with the supplier. The two radial transmissions use equivalent folded links. Treat the internal pivots as coordinated outputs. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 8
- Moving axes — 8
- Controlled axes — R1 · R2 · θ · Z
- Catalog radial range — −212 to +321 mm per arm
- Nominal lift — 300 mm
- Angular range — 340° · position zero 90° before midpoint
- Blade travel used — 205.54 mm

## Installation

- Mounting — Bottom mount · illustrative foot holes only, transfer the supplied mounting template
- End tooling — Order the wafer blade with the robot. Profile, offsets and vacuum ports are representative.

## Mechanical bill of materials

- 1 × unit-dual-wafer-swap (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Elevator — Drive from 0 to 97 mm. Moves Lift tube.
- Common swivel — Drive from 0 to 180 deg. Moves Rotation bearing, Upper stage shaft.
- A radial input — Drive from -44 to 0 deg. Moves A link 1.
- A elbow follower — Follows A radial input × -2. Moves A link 2, A elbow.
- A blade heading — Follows A radial input × 1. Moves A bearing, A vacuum blade.
- B radial input — Drive from -44 to 0 deg. Moves B link 1.
- B elbow follower — Follows B radial input × -2. Moves B link 2, B elbow.
- B blade heading — Follows B radial input × 1. Moves B bearing, B vacuum blade.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Elevator (mm) — 0 → 0 → 12 → 12 → 97 → 97 → 85 → 85 → 0
- Common swivel (degrees) — 0 → 0 → 0 → 0 → 180 → 180 → 180 → 180 → 0
- A radial input (degrees) — 0 → -44 → -44 → 0 → 0 → 0 → 0 → 0 → 0
- A elbow follower (degrees) — 0 → 88 → 88 → 0 → 0 → 0 → 0 → 0 → 0
- A blade heading (degrees) — 0 → -44 → -44 → 0 → 0 → 0 → 0 → 0 → 0
- B radial input (degrees) — 0 → 0 → 0 → 0 → 0 → -44 → -44 → 0 → 0
- B elbow follower (degrees) — 0 → 0 → 0 → 0 → 0 → 88 → 88 → 0 → 0
- B blade heading (degrees) — 0 → 0 → 0 → 0 → 0 → -44 → -44 → 0 → 0
