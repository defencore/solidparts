# Servo tilt and turn positioner

A tilting cradle carries its own rotary worktable between two bearing pedestals. The second axis moves with the first.

Tilt a circular lid toward a sealing robot, trace an arc around the flange, then tip away for interior access.

Locate the joint at the center of the 800 mm face. Its height is 220 mm above the tilt pivot at home. Include that offset in the tool path as the cradle tips. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled. Hide the surrounding bearing housings to inspect the shafts. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 7
- Moving axes — 4
- Tilt example — −35° to +65°
- Table rotation — −90° to +90°

## Installation

- Tilt axis elevation — 865 mm
- Face elevation — 1,085 mm
- Face diameter — 800 mm

## Mechanical bill of materials

- 1 × kp2-hv1100 (default) — Request the 800 mm faceplate and coordinate both servo axes with the robot controller.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive tower, Drive bearing, Table reducer, Rotary bearing to see the drive.

- Cradle tilt — Follows Cradle tilt shaft × 1. Moves Tilting bridge, Table reducer, Rotary bearing.
- Worktable — Follows Worktable shaft × 1. Moves Rotary platter.
- Cradle tilt shaft — Drive from -35 to 65 deg. Moves Cradle tilt coupling.
- Worktable shaft — Drive from -90 to 90 deg. Moves Worktable coupling.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Cradle tilt (degrees) — 0 → 65 → 65 → 65 → 0 → -35 → -35 → 0
- Worktable (degrees) — 0 → 0 → 90 → 0 → 0 → 0 → -90 → 0
- Cradle tilt shaft (degrees) — 0 → 65 → 65 → 65 → 0 → -35 → -35 → 0
- Worktable shaft (degrees) — 0 → 0 → 90 → 0 → 0 → 0 → -90 → 0
