# Micro loading arm with parallel gripper

A six-axis bench robot carries an electric parallel gripper. The two moving jaw bases close after approach and retract before the return.

Load a small optical component into a horizontal fixture. At pickup the jaw gap changes from 52 to 20 mm before adding the jaw tooling.

Mount the Meca500 to a tapped grid. Fit the MEGP 25LS with the supplied adapter and configure the tool center after adding workpiece fingers. The slider profile and cable socket are schematic. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Arm chain — Z · Y · Y · X · Y · X
- Shoulder height — 135 mm
- Upper arm — 135 mm
- Elbow rise — 38 mm
- Wrist center at start — X 120 · Y 0 · Z 308 mm
- Tool projection — 70 mm

## Installation

- Base — 4 × M6 on 100 × 75 mm
- Tool face — 4 × M3 on Ø15.5, Ø9 register

## Mechanical bill of materials

- 1 × unit-micro-loading-arm (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.
- 1 × megp-long-slide (default) — Install the supplied adapter on the Meca500 flange. Fit application fingers to the outer surfaces of the jaw bases.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Base yaw — Drive from -25 to 12 deg. Moves Azimuth race, Turntable, Shoulder stator, Shoulder plug.
- Shoulder — Drive from -12 to 12 deg. Moves Upper arm, Hinge 1, Hinge 2.
- Elbow — Drive from -8 to 14 deg. Moves Elbow case, Elbow cap.
- Forearm roll — Drive from 0 to 35 deg. Moves Roll race, Roll case, Pitch cap.
- Wrist pitch — Drive from -6 to 13 deg. Moves Pitch rotor.
- Tool spin — Drive from -35 to 8 deg. Moves Faceplate, Adapter, Gripper, Jaw guide.
- Jaw 1 slide — Drive from 0 to 16 mm. Moves Jaw 1.
- Jaw 2 slide — Follows Jaw 1 slide × -1. Moves Jaw 2.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Base yaw (degrees) — 0 → 6 → 6 → 12 → -25 → -25 → 0
- Shoulder (degrees) — 0 → 12 → 12 → -5 → -12 → -12 → 0
- Elbow (degrees) — 0 → -6 → -6 → -8 → 14 → 14 → 0
- Forearm roll (degrees) — 0 → 0 → 0 → 10 → 35 → 35 → 0
- Wrist pitch (degrees) — 0 → -6 → -6 → 13 → -2 → -2 → 0
- Tool spin (degrees) — 0 → 8 → 8 → 2 → -35 → -35 → 0
- Jaw 1 slide (mm) — 0 → 0 → 16 → 16 → 16 → 0 → 0
- Jaw 2 slide (mm) — 0 → 0 → -16 → -16 → -16 → 0 → 0
