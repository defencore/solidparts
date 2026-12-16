# Grip-and-index wrist

A coaxial rotary actuator turns the moving parallel gripper through 180° between pickup and release.

Rotate a keyed 7.9 mm wide connector insert by half a turn while carrying it between two assembly stations.

Connect the two valve pairs separately. Clamp, verify grip, index the wrist and only then release. Interlock the return with clearance above the receiving nest. The animation uses a nominal mid-stroke clamp. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Output spindle and Gripper head and Finger guide to inspect the example drive. The teal piston carries inclined slots. Each slot captures a red cross pin on a guided slide. The drive illustrates one possible internal arrangement. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Stroke per finger — 3 mm
- Nominal gap — 4.9–10.9 mm
- Cam model — 1.5 mm piston travel · 45° captive slots · 1∶1
- Turn — 180°
- Gripper stroke — 6 mm total
- Demo grip — 7.9 mm

## Installation

- Finger mounting — 2 × M3 on 7 mm centers per finger
- Rear mount — 2 × M5 on 30 mm centers
- Finger sweep — Allow rotation around Z with the part attached.

## Mechanical bill of materials

- 1 × grip-mrhq16d (default) — Double acting, 180° option. Confirm switch and stop options when ordering.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Output spindle, Gripper head, Finger guide to see the drive.

- Indexing spindle — Drive from 0 to 180 deg. Moves Output spindle, Gripper head, Timing mark, Finger guide.
- Finger piston — Drive from 0 to 1.5 mm. Moves Finger piston head, Finger piston rod, Cam bridge, Inclined cam Left, Inclined cam Right.
- Left slide — Follows Finger piston × 1. Moves Follower pin Left, Cam follower Left, Left blade, Left wiper.
- Right slide — Follows Finger piston × -1. Moves Follower pin Right, Cam follower Right, Right blade, Right wiper.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Indexing spindle (degrees) — 0 → 0 → 180 → 180 → 0
- Finger piston (mm) — 0 → 1.5 → 1.5 → 0 → 0
- Left slide (mm) — 0 → 1.5 → 1.5 → 0 → 0
- Right slide (mm) — 0 → -1.5 → -1.5 → 0 → 0
