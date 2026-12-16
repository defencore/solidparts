# Miniature relay picker

Opposed narrow fingers on a shared linear guide center a small component while keeping both ends accessible.

Transfer an 8 mm wide molded relay from a presentation rail into a test nest.

Locate the relay by the two parallel sides of its housing. Allow clearance for the terminals below it. Use the flat master fingers directly for a trial fit and fit compliant contact strips if needed. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Cylinder and Finger guide and ID plate to inspect the example drive. The teal piston carries inclined slots. Each slot captures a red cross pin on a guided slide. The drive illustrates one possible internal arrangement. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 3
- Moving axes — 3
- Stroke per finger — 3 mm
- Nominal gap — 4.9–10.9 mm
- Cam model — 3 mm piston travel · 45° captive slots · 1∶1

## Installation

- Finger mounting — 2 × M3 on 7 mm centers per finger
- Rear attachment — 2 × M4, 16 mm centers
- Outside across bare fingers — 14.9–20.9 mm

## Mechanical bill of materials

- 1 × blade-mhz2-16d (default) — Order the standard double-acting version with mounting threads in the opening direction.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cylinder, Finger guide, ID plate to see the drive.

- Finger piston — Drive from 0 to 3 mm. Moves Finger piston head, Finger piston rod, Cam bridge, Inclined cam Left, Inclined cam Right.
- Left slide — Follows Finger piston × 1. Moves Follower pin Left, Cam follower Left, Left blade, Left wiper.
- Right slide — Follows Finger piston × -1. Moves Follower pin Right, Cam follower Right, Right blade, Right wiper.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Finger piston (mm) — 0 → 3 → 3 → 0
- Left slide (mm) — 0 → 3 → 3 → 0
- Right slide (mm) — 0 → -3 → -3 → 0
