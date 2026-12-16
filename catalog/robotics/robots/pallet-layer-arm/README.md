# Level-wrist palletizing arm

An offset shoulder and two coupled link pairs keep the flange horizontal. Only the final rotary table changes the package heading.

Compare an infeed case pickup with a second-layer pallet position. Add a vacuum beam or clamp below the flange.

Use the eight-position base pattern and locate the interface by its Ø80 pilot. The reference bars represent the leveling constraint. Drive the shoulder or elbow to move its reference links. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Powered axes — 4 · swivel, shoulder, reach, tool yaw
- Arm pitches — 945 + 1025 mm
- Shoulder station — X 260 · Z 742.5 mm
- Tool center at start — X 1505 · Z 1436.0 mm
- Tool center at pickup — X 1585.5 · Z 792.2 mm

## Installation

- Base — 8 × Ø30 at R400, paired 15° across the diagonals
- Output — 6 × M10 on Ø125, Ø80 pilot

## Mechanical bill of materials

- 1 × unit-pallet-layer-arm (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Column — Drive from -69 to 0 deg. Moves Swivel race, Turntable, Drive end.
- Shoulder — Drive from 0 to 19 deg. Moves Upper arm.
- Rear follower — Follows Shoulder × 1. Moves Rear tie, Tie cap 1, Tie cap 2.
- Horizontal datum — Follows Shoulder × -1. Moves Bell crank.
- Elbow — Drive from 0 to 36 deg. Moves Drive arm, Forearm drive.
- Upper follower — Follows Elbow × 1. Moves Top tie, Tie cap 3, Tie cap 4.
- Level carrier — Follows Elbow × -1. Moves Wrist yoke.
- Tool yaw — Drive from 0 to 159 deg. Moves Faceplate.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Column (degrees) — 0 → 0 → 0 → -69 → -69 → -69 → 0
- Shoulder (degrees) — 0 → 17 → 4 → 9 → 19 → 9 → 0
- Rear follower (degrees) — 0 → 17 → 4 → 9 → 19 → 9 → 0
- Horizontal datum (degrees) — 0 → -17 → -4 → -9 → -19 → -9 → 0
- Elbow (degrees) — 0 → 36 → 9 → 6 → 24 → 6 → 0
- Upper follower (degrees) — 0 → 36 → 9 → 6 → 24 → 6 → 0
- Level carrier (degrees) — 0 → -36 → -9 → -6 → -24 → -6 → 0
- Tool yaw (degrees) — 0 → 0 → 0 → 159 → 159 → 159 → 0
