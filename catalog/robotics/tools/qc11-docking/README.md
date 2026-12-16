# Pneumatic tool exchange coupling

A wrist-side pilot seats into the tool plate and six service passages meet at the parting plane.

Exchange a vacuum end effector and a gauging probe at a fixed tool rack.

Mount the master with its original cover and supplied screws. Locate the tool plate by its Ø25 recess. The axial movement represents the robot approaching a supported tool, viewed in wrist coordinates. The actuator stays inside the master. The lock balls and seals are omitted. Provide the rack, valve and positive lock confirmation before lifting.

## Mechanical data

- Cycle steps — 5
- Moving axes — 1
- Coupled height — 36.1 mm
- Pilot reach — 12.5 mm
- Approach shown — 32 mm
- Utilities — 6 pneumatic passages

## Installation

- Master — 4 × M3 on Ø40 mm, Ø45 boss
- Tool — 4 × M5 on Ø40 mm, Ø25 recess
- Pneumatic ports — M5

## Mechanical bill of materials

- 1 × qc11-master (default) — Attach the master to a compatible robot adapter with the supplied mounting set.
- 1 × qc11-tool (default) — One receiver per tool. Locate the tool with the central register and manufacturer dowel pattern.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Docking approach — Drive from -32 to 0 mm. Moves Receiver.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Docking approach (mm) — 0 → -20 → -32 → -32 → -18 → 0
