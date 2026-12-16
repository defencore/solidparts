# Undercut flange lifter

Opposed long-stroke slides carry stepped hooks that engage beneath a molded flange.

Lift a tray insert with a 7 mm neck and a 12 mm head. The hooks clear the head when open and seat below it.

Open above the insert, lower the hooks below the lip and close. Verify axial clearance under the head before approaching. The empty cycle shows the full stroke. Make the hooks as a matched pair and check the actual finger offset. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Cylinder and Finger guide and ID plate to inspect the example drive. The teal piston carries inclined slots. Each slot captures a red cross pin on a guided slide. The drive illustrates one possible internal arrangement. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 3
- Moving axes — 3
- Stroke per finger — 11 mm
- Nominal gap — 5.6–27.6 mm at the blades
- Cam model — 11 mm piston travel · 45° captive slots · 1∶1
- Hook opening — 3.6–25.6 mm

## Installation

- Finger mounting — 2 × M4 on 10 mm centers per finger
- Rear attachment — 2 × M5, 22 mm centers
- Outside across bare fingers — 21.6–43.6 mm

## Mechanical bill of materials

- 1 × blade-mhzl2-20d (default) — Order the standard double-acting version with mounting threads in the opening direction.
- 2 × grip-hook-blank (default) — Mill an L profile with a 5 mm shank and 4 mm foot. On the 12 mm centerline drill two Ø4.5 mm holes at 5 and 15 mm from the shank end.
- 4 × socket-head-cap (m4-10) — Insert from the outside, two screws per hook.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cylinder, Finger guide, ID plate to see the drive.

- Finger piston — Drive from 0 to 11 mm. Moves Finger piston head, Finger piston rod, Cam bridge, Inclined cam Left, Inclined cam Right.
- Left slide — Follows Finger piston × 1. Moves Follower pin Left, Cam follower Left, Left blade, Left wiper, Left hook, Left hook screw 1, Left hook screw 2.
- Right slide — Follows Finger piston × -1. Moves Follower pin Right, Cam follower Right, Right blade, Right wiper, Right hook, Right hook screw 1, Right hook screw 2.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Finger piston (mm) — 0 → 11 → 11 → 0
- Left slide (mm) — 0 → 11 → 11 → 0
- Right slide (mm) — 0 → -11 → -11 → 0
