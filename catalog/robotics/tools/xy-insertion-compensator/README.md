# Floating assembly wrist

Two lateral degrees of freedom and a small rotation let a tooling plate follow a lead-in chamfer.

Insert a keyed connector into a fixture when the gripped housing has small lateral and yaw errors.

Install the compensation unit between the robot and the connector gripper. Unlock during alignment, unload the springs after insertion and center before locking. The two guided slides illustrate the available compliance. The actual centering springs, lock and output fastener pattern require the manufacturer drawing.

## Mechanical data

- Cycle steps — 5
- Moving axes — 3
- Housing — Ø65 × 48 mm
- Lateral compliance — ±2.5 mm
- Rotation allowance — ±12°
- Example offset — 1.8 × 1.2 mm and 7°

## Installation

- Robot side — ISO 9409-1-50-4-M6
- Tool side — AGE-XY-050 tool adapter
- Lock — Pneumatic

## Mechanical bill of materials

- 1 × age-xy-050 (default) — Use the purchased unit with integrated return springs. Select the gripper adapter for the actual tooling.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Lateral X — Drive from 0 to 1.8 mm. Moves X carrier.
- Lateral Y — Drive from -1.2 to 0 mm. Moves Y carrier, Bearing.
- Yaw correction — Drive from 0 to 7 deg. Moves Bearing hub, Output plate.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Lateral X (mm) — 0 → 1.8 → 1.8 → 1.8 → 1.8 → 0
- Lateral Y (mm) — 0 → 0 → 0 → -1.2 → -1.2 → 0
- Yaw correction (degrees) — 0 → 0 → 7 → 7 → 7 → 0
