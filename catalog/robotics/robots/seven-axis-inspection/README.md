# Redundant elbow inspection arm

The extra upper-arm roll moves the elbow out of plane while the distal roll and pitch direct a down-facing sensor.

Plan optical inspection around a tall vise jaw. Compare the two elbow positions and reserve the approach space for the camera.

Fit a camera adapter to the tool pattern. The starting elbow is bent 90°. All angles in this study are increments from the displayed pose. Keep the connector end clear of the base support. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 5
- Moving axes — 7
- Axis sequence — Z · Y · Z · Y · X · Y · Z
- Shoulder — 333 mm above base
- Link offsets — 316 · 82.5 · 82.5 · 384 · 88 · 107 mm
- Flange at home — X 554.5 · Z 624.5 mm

## Installation

- Base — 4 × Ø9 · 160 and 80 mm row spans, 127 mm spacing. Verify dowels separately.
- Tool — ISO 9409-1-A50 · 4 × M6 on Ø50

## Mechanical bill of materials

- 1 × unit-seven-axis-inspection (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Axis 1 — Drive from 0 to 31 deg. Moves Race, Shoulder housing, Shoulder button.
- Axis 2 — Drive from 0 to 21 deg. Moves Shoulder arc.
- Axis 3 — Drive from -38 to 0 deg. Moves Roll seal, Upper housing, Elbow cover.
- Axis 4 — Drive from -12 to 8 deg. Moves Elbow rotor.
- Axis 5 — Drive from 0 to 24 deg. Moves Forearm bearing, Forearm, Wrist cover.
- Axis 6 — Drive from -27 to 17 deg. Moves Wrist, Tool light.
- Axis 7 — Drive from -38 to 0 deg. Moves Flange.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Axis 1 (degrees) — 0 → 8 → 16 → 31 → 15 → 0
- Axis 2 (degrees) — 0 → 18 → 21 → 17 → 6 → 0
- Axis 3 (degrees) — 0 → -5 → -34 → -38 → -14 → 0
- Axis 4 (degrees) — 0 → -8 → -12 → 8 → -7 → 0
- Axis 5 (degrees) — 0 → 6 → 24 → 19 → 10 → 0
- Axis 6 (degrees) — 0 → -10 → -27 → 2 → 17 → 0
- Axis 7 (degrees) — 0 → -3 → -26 → -38 → -24 → 0
