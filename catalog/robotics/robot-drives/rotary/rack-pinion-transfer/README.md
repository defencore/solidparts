# Pneumatic quarter-turn transfer

Opposed racks rotate a compact drilled platen through 90°. The two travel stops set the pick and place positions.

Swing a suction head between perpendicular conveyor lanes. At 80 mm radius the two pickup points are about 113 mm apart.

Set the stops for 0° and 90° and support the arm on the table pilot. Keep air tubing clear during the swing. Supply the pick arm, suction head, valve, sensors and flow controls. The rack cylinders, port details and stop screws are simplified. Confirm bolt locations, inertia and cushion setting from the selected drawing. Drive Air piston A through 15.708 mm. The second piston returns the same distance as the module 1, 20-tooth pinion turns 90 degrees. Hide Rack housing, Bearing register, Swing table. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 3
- Configured travel — 90°
- Actuation — Two pneumatic racks
- Example piston travel — 5π mm per quarter turn

## Installation

- Table diameter — 46 mm
- Air connection — M5 × 0.8
- Passage — Ø7 mm
- Table fixing — 4 × M5, depth 6 mm

## Mechanical bill of materials

- 1 × msq10a-rotary (default) — Specify the basic type with adjustment bolts. Select auto switches and fittings separately.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Rack housing, Bearing register, Swing table to see the drive.

- Air piston A — Drive from 0 to 15.70796 mm. Moves Piston rack A, Pressure face A.
- Air piston B — Follows Air piston A × -1. Moves Piston rack B, Pressure face B.
- Platen angle — Follows Air piston A × 5.729578. Moves Hollow pinion, Output spindle, Swing table.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Air piston A (mm) — 0 → 0 → 7.85398 → 15.708 → 15.708 → 7.85398 → 0
- Air piston B (mm) — -0 → -0 → -7.85398 → -15.708 → -15.708 → -7.85398 → -0
- Platen angle (degrees) — 0 → 0 → 45 → 90 → 90 → 45 → 0
