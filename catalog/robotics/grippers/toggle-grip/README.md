# Transfer clamp with recessed dies

The drive example synchronizes the clamp arms with a rack. It demonstrates the jaw envelope of a toggle gripper without modelling its over-center lock.

Transfer a pallet fitted with a dedicated 24 mm pickup lug between two locating nests.

Set the die thickness for the toggle engagement point specified by the manufacturer. Test engagement with the real lug before lifting. The demo starts at the parallel position. Set the physical close stop for the contact geometry. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide the actuator and left bearing cheek to see the piston, double rack and opposed pinions. This example uses a rack drive to reproduce the jaw movement. Internal geometry and force multiplication of the purchased actuator can differ.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Opening per side — 28°
- At parallel — 24 mm between flats
- Fingertip from hinge — 32 mm
- Pivot spacing in layout — 60 mm
- Drive example — 16 teeth · Ø11.478 mm pitch · 2.805 mm stroke

## Installation

- Rear mount — 2 × M6, 40 mm centers
- Attachment — 2 × M6 on 14 mm centers per finger
- Finger sweep — Clear both sides of the yoke before opening.

## Mechanical bill of materials

- 1 × grip-mht2-32dz (default) — Order the double-acting unit with matching finger option. Check the finger drawing before machining any pad.
- 2 × die-mht2-32dz (default) — Drill two Ø6.5 mm clearance holes 14 mm apart. Sink the heads 6.5 mm from the contact face. Install with both arms open.
- 4 × socket-head-cap (m6-12) — Two screws per die. Keep both screw heads recessed.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Actuator, Left bearing cheek, ID plate to see the drive.

- Double acting rack — Drive from 0 to 2.804668 mm. Moves Double rack, Rack piston, Rack rod, Rack saddle.
- Left hinge — Follows Double acting rack × -9.9833555. Moves Left pinion, Left shoulder, Left jaw, Left die, Left die screw 1, Left die screw 2.
- Right hinge — Follows Double acting rack × 9.9833555. Moves Right pinion, Right shoulder, Right jaw, Right die, Right die screw 1, Right die screw 2.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Double acting rack (mm) — 0 → 2.80467 → 2.80467 → 0 → 0
- Left hinge (degrees) — 0 → -28 → -28 → 0 → 0
- Right hinge (degrees) — 0 → 28 → 28 → 0 → 0
