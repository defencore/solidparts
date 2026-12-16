# Wide-opening case handler

Two opposing piston sets extend the fingers outside the cylinder. The moving rod sets pass one another in separate guide bores.

Center a 140 mm wide polymer instrument case between two loading rails.

Place the case between the projecting ends of the fingers. Keep its upper face below the guide rods. Allow 200 mm overall open width before adding tooling. Set the approach clearance around the fittings. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Twin cylinder to follow both sets of pistons in their separate bores. The timing link keeps the two end carriages centered.

## Mechanical data

- Cycle steps — 3
- Moving axes — 2
- Finger opening — 110–170 mm
- Total stroke — 60 mm
- Clearance across fingers — 200 mm fully open

## Installation

- Rear mount — 2 × M5 on 70 mm centers
- Attachment — 2 × M5 through per finger, 25 mm pitch

## Mechanical bill of materials

- 1 × grip-mhl2-16d1 (default) — Order the 60 mm total stroke option. The projecting rods and finger plates are included.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Twin cylinder to see the drive.

- Left piston pair — Drive from 0 to 30 mm. Moves Left end carriage, Left piston 0, Left rod 0, Left end nut 0, Left piston 1, Left rod 1, Left end nut 1.
- Right piston pair — Follows Left piston pair × -1. Moves Right end carriage, Right piston 0, Right rod 0, Right end nut 0, Right piston 1, Right rod 1, Right end nut 1.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Left piston pair (mm) — 0 → 30 → 30 → 0
- Right piston pair (mm) — 0 → -30 → -30 → 0
