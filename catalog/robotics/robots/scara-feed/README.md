# SCARA tray loader

A floor-mounted two-link arm swings a vertical ball spline between level fixtures.

Place connector bodies from a feeder into a board nest. The output returns to the original yaw at the second nest.

Bolt the base to the table. Clamp a compact pickup to the lower spline. Check the shaft flat and cable exit against the installed version. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Axis sequence — R · R · P · R
- Arm pitches — 300 + 250 mm
- Quill stroke used — 85 mm
- Feed XY — 300, 250 mm
- Drop XY — 453.6, -131.1 mm
- Change of heading — 0°

## Installation

- Base — 4 × Ø12 on a 130 mm square
- Tool — Ø20 h7 shaft, Ø14 passage

## Mechanical bill of materials

- 1 × unit-scara-feed (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Shoulder — Drive from -44 to 0 deg. Moves Lower link, Pivot lid, Inset, Elbow bearing.
- Elbow — Drive from -28 to 0 deg. Moves Wrist link, Servo cover, Spline guide.
- Spline feed — Drive from -85 to 0 mm. Moves Quill.
- Tool heading — Drive from 0 to 72 deg. Moves Spline shoulder, Tool shank.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Shoulder (degrees) — 0 → 0 → 0 → -44 → -44 → -44 → 0
- Elbow (degrees) — 0 → 0 → 0 → -28 → -28 → -28 → 0
- Spline feed (mm) — 0 → -85 → 0 → 0 → -85 → 0 → 0
- Tool heading (degrees) — 0 → 0 → 0 → 72 → 72 → 72 → 0
