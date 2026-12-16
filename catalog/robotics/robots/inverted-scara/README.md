# Ceiling SCARA orienting head

An overhead SCARA keeps the fixture bed free. Two rotary axes carry the downstroke, followed by a quarter turn at the fixture.

Present molded caps to a rotary indexing table with the tabs turned 90° relative to the feed nest.

Suspend the base from a rigid plate using the ceiling pattern. Fit a cap collet to the quill and route utilities outside the arm sweep. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Axis sequence — R · R · P · R
- Arm pitches — 275 + 275 mm
- Quill stroke used — 117 mm
- Feed XY — 275, 275 mm
- Drop XY — 345.1, 397.0 mm
- Change of heading — 90°

## Installation

- Ceiling plate — 6 × Ø6.6 on two rows 180 mm apart, columns at −123, −35 and 53 mm
- Tool — Ø20 h7 shaft

## Mechanical bill of materials

- 1 × unit-inverted-scara (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Shoulder — Drive from 0 to 32 deg. Moves Lower link, Pivot lid, Inset, Elbow bearing.
- Elbow — Drive from -56 to 0 deg. Moves Wrist link, Servo cover, Spline guide.
- Spline feed — Drive from -117 to 0 mm. Moves Quill.
- Tool heading — Drive from 0 to 114 deg. Moves Spline shoulder, Tool shank.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Shoulder (degrees) — 0 → 0 → 0 → 32 → 32 → 32 → 0
- Elbow (degrees) — 0 → 0 → 0 → -56 → -56 → -56 → 0
- Spline feed (mm) — 0 → -117 → 0 → 0 → -117 → 0 → 0
- Tool heading (degrees) — 0 → 0 → 0 → 114 → 114 → 114 → 0
