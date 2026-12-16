# Switchable magnetic blank picker

A double-acting piston moves a permanent magnet toward or away from the pole face. A section through the housing shows the magnetic carriage.

Lift a perforated steel stamping where vacuum cups cannot maintain a seal.

Use the intact commercial head. Mount the four rear holes to a wrist plate and connect the two valve lines. Confirm pickup and release on the intended steel thickness, coating and air gap. The cutaway, internal travel and flux path are illustrative. No force model is implied.

## Mechanical data

- Cycle steps — 4
- Moving axes — 1
- Piston bore — 32 mm
- Envelope — 50 × 50 × 63 mm
- Actuation — Double-acting air
- Section travel shown — 24 mm

## Installation

- Rear pattern — 4 × M5 on 38 mm square
- Pneumatics — 2 × 1/8 ports, specify thread when ordering

## Mechanical bill of materials

- 1 × mhm32d-head (default) — Order the assembled head. The piston and magnet shown through the section are captive.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cylinder to see the drive.

- Magnet piston — Drive from 0 to 24 mm. Moves Backing, Seal, Magnet.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Magnet piston (mm) — 0 → 24 → 24 → 0 → 0
