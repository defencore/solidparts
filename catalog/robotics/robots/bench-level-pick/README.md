# Desktop suction pick arm

The first servo swings the base. A pair of linked arms keeps the suction head vertical during reach and withdrawal.

Move a flat plastic coupon from a raised fixture onto a neighboring platform. The horn turns the coupon through 90°.

Provide a rigid bench and the suction kit with its air pump. Use the pickup and set-down pauses as valve triggers. The feet, tool offset and link profiles are approximate. The reference links follow the shoulder and elbow. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Powered axes — 4 · swivel, shoulder, reach, tool yaw
- Arm pitches — 135 + 147 mm
- Shoulder station — X 0 · Z 138 mm
- Tool center at start — X 198 · Z 178 mm
- Tool center at pickup — X 197.1 · Z 64.9 mm

## Installation

- Base — 158 mm wide bench base, locate by fixture stops
- Output — Vacuum cup on a rotary horn

## Mechanical bill of materials

- 1 × unit-bench-level-pick (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Column — Drive from 0 to 53 deg. Moves Swivel race, Turntable, Drive end.
- Shoulder — Drive from 0 to 21 deg. Moves Upper arm.
- Rear follower — Follows Shoulder × 1. Moves Rear tie, Tie cap 1, Tie cap 2.
- Horizontal datum — Follows Shoulder × -1. Moves Bell crank.
- Elbow — Drive from 0 to 48 deg. Moves Drive arm, Forearm drive.
- Upper follower — Follows Elbow × 1. Moves Top tie, Tie cap 3, Tie cap 4.
- Level carrier — Follows Elbow × -1. Moves Wrist yoke.
- Tool yaw — Drive from 0 to 37 deg. Moves Yaw rotor, Cup stem, Vacuum cup.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Column (degrees) — 0 → 0 → 0 → 53 → 53 → 53 → 0
- Shoulder (degrees) — 0 → 19 → 7 → 10 → 21 → 7 → 0
- Rear follower (degrees) — 0 → 19 → 7 → 10 → 21 → 7 → 0
- Horizontal datum (degrees) — 0 → -19 → -7 → -10 → -21 → -7 → 0
- Elbow (degrees) — 0 → 46 → 15 → 21 → 48 → 20 → 0
- Upper follower (degrees) — 0 → 46 → 15 → 21 → 48 → 20 → 0
- Level carrier (degrees) — 0 → -46 → -15 → -21 → -48 → -20 → 0
- Tool yaw (degrees) — 0 → 0 → 0 → 37 → 37 → 37 → 0
