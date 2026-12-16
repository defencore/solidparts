# Retracting electric screwdriver

The shank advances through a fixed guide. Rotation starts after the bit reaches the work.

Seat a captive M4 cover screw on an electronics enclosure. One turn follows a 0.7 mm pitch.

Use the OnRobot mounting kit and matched bit system. Align the spindle with the tapped hole, set the axial feed and verify the torque program on the joint. The first 50 mm illustrates free travel. The final turn advances 0.7 mm. The housing, bit carrier and connector outlines are schematic. Screw presenter and controller are separate.

## Mechanical data

- Cycle steps — 5
- Moving axes — 2
- Shank stroke — 55 mm
- Programmed reach — 50.7 mm
- Pitch — 0.7 mm per turn
- Housing reference — 308 × 86 × 114 mm

## Installation

- Tool connection — OnRobot Quick Changer
- Wrist adapter — ISO 9409-1-50-4-M6
- Bit — Match driver insert to screw recess

## Mechanical bill of materials

- 1 × or-screwdriver-set (default) — Order the screwdriver kit with wrist coupling and a matched insert for M4 screws.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Feed body, Guide to see the drive.

- Shank feed — Drive from 0 to 50.7 mm. Moves Carriage, Sleeve.
- Bit rotation — Drive from 0 to 360 deg. Moves Spindle, Socket, Bit, Blade.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Shank feed (mm) — 0 → 45 → 50 → 50.35 → 50.7 → 0
- Bit rotation (degrees) — 0 → 0 → 0 → 180 → 360 → 360
