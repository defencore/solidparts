# Rack-driven turnover jaws

A pneumatic rack turns opposing pinions and folds the two tapped fingers through a wide approach arc.

Capture a narrow edge on a molded tote in a loading cell. The 18 mm example edge meets the removable pads near parallel.

Bolt the two dies to the inner faces. Leave the lateral swing area clear when passing the tote wall. The demo starts at the parallel position. Set the physical close stop for the contact geometry. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide the actuator and left bearing cheek to see the piston, double rack and opposed pinions. This example uses a rack drive to reproduce the jaw movement. Internal geometry and force multiplication of the purchased actuator can differ.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Opening per side — 90°
- At parallel — 12 mm between flats
- Fingertip from hinge — 32 mm
- Pivot spacing in layout — 38 mm
- Drive example — 16 teeth · Ø16.000 mm pitch · 12.566 mm stroke

## Installation

- Rear mount — 2 × M5, 36 mm centers
- Attachment — 2 × M4 on 12 mm centers per finger
- Finger sweep — Clear both sides of the yoke before opening.

## Mechanical bill of materials

- 1 × grip-mhw2-20d1 (default) — Order the double-acting unit with matching finger option. Check the finger drawing before machining any pad.
- 2 × die-mhw2-20d1 (default) — Drill two Ø4.5 mm clearance holes 12 mm apart. Sink the heads 4.5 mm from the contact face. Install with both arms open.
- 4 × socket-head-cap (m4-8) — Two screws per die. Keep both screw heads recessed.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Actuator, Left bearing cheek, ID plate to see the drive.

- Double acting rack — Drive from 0 to 12.56637 mm. Moves Double rack, Rack piston, Rack rod, Rack saddle.
- Left hinge — Follows Double acting rack × -7.1619724. Moves Left pinion, Left shoulder, Left jaw, Left die, Left die screw 1, Left die screw 2.
- Right hinge — Follows Double acting rack × 7.1619724. Moves Right pinion, Right shoulder, Right jaw, Right die, Right die screw 1, Right die screw 2.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Double acting rack (mm) — 0 → 12.5664 → 12.5664 → 0 → 0
- Left hinge (degrees) — 0 → -90 → -90 → 0 → 0
- Right hinge (degrees) — 0 → 90 → 90 → 0 → 0
