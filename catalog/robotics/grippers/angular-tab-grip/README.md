# Angular tab picker

A compact angle gripper swings two blades apart to admit a raised tab without a long transverse slide.

Lift a molded carrier by its raised 12 mm web in a fixture with a narrow approach.

Keep the pickup near the finger ends and set the closed stop near parallel. Add profiled contact strips for soft surfaces. The demo starts at the parallel position. Set the physical close stop for the contact geometry. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide the actuator and left bearing cheek to see the piston, double rack and opposed pinions. This example uses a rack drive to reproduce the jaw movement. Internal geometry and force multiplication of the purchased actuator can differ.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Opening per side — 30°
- At parallel — 12 mm between flats
- Fingertip from hinge — 18.5 mm
- Pivot spacing in layout — 17 mm
- Drive example — 16 teeth · Ø8.000 mm pitch · 2.094 mm stroke

## Installation

- Rear mount — 2 × M4, 16 mm centers
- Attachment — 2 × M3 on 7 mm centers per finger
- Finger sweep — Clear both sides of the yoke before opening.

## Mechanical bill of materials

- 1 × grip-mhc2-16d (default) — Order the double-acting unit with matching finger option. Check the finger drawing before machining any pad.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Actuator, Left bearing cheek, ID plate to see the drive.

- Double acting rack — Drive from 0 to 2.094395 mm. Moves Double rack, Rack piston, Rack rod, Rack saddle.
- Left hinge — Follows Double acting rack × -14.323945. Moves Left pinion, Left shoulder, Left jaw.
- Right hinge — Follows Double acting rack × 14.323945. Moves Right pinion, Right shoulder, Right jaw.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Double acting rack (mm) — 0 → 2.0944 → 2.0944 → 0 → 0
- Left hinge (degrees) — 0 → -30 → -30 → 0 → 0
- Right hinge (degrees) — 0 → 30 → 30 → 0 → 0
