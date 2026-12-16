# Spherical-wrist machine loader

Three positioning axes carry a wrist with intersecting roll, pitch and spin axes. Wrist pitch compensates the shoulder during insertion.

Reach horizontally into a machine vise, withdraw, then reorient the flange toward a pack-out tray.

Locate the foot on the fixture grid and mount a chuck or pickup adapter at the 31.5 mm pitch circle. Check the tray level using the loaded tool length. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 6
- Arm chain — Z · Y · Y · X · Y · X
- Shoulder height — 290 mm
- Upper arm — 270 mm
- Elbow rise — 70 mm
- Wrist center at start — X 302 · Y 0 · Z 630 mm
- Tool projection — 72 mm

## Installation

- Base — 4 × M10 on a 150 mm square
- Tool face — 4 × M5 on Ø31.5, Ø20 register

## Mechanical bill of materials

- 1 × unit-machine-tending-arm (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Base yaw — Drive from -56 to 0 deg. Moves Azimuth race, Turntable, Shoulder stator, Shoulder plug.
- Shoulder — Drive from -12 to 18 deg. Moves Upper arm, Hinge 1, Hinge 2.
- Elbow — Drive from -15 to 8 deg. Moves Elbow case, Elbow cap.
- Forearm roll — Drive from -19 to 14 deg. Moves Roll race, Roll case, Pitch cap.
- Wrist pitch — Drive from -3 to 85 deg. Moves Pitch rotor.
- Tool spin — Drive from -12 to 30 deg. Moves Faceplate.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Base yaw (degrees) — 0 → 0 → 0 → -56 → -56 → -56 → 0
- Shoulder (degrees) — 0 → 18 → -12 → -12 → 3 → -8 → 0
- Elbow (degrees) — 0 → -15 → 8 → 8 → 2 → -10 → 0
- Forearm roll (degrees) — 0 → 0 → 0 → 14 → 0 → -19 → 0
- Wrist pitch (degrees) — 0 → -3 → 4 → 10 → 85 → 34 → 0
- Tool spin (degrees) — 0 → 0 → 0 → -12 → 30 → -6 → 0
