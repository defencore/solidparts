# Offset-wrist inspection sweep

A six-revolute cobot presents its offset wrist to three inspection faces. Independent wrist tilt, swivel and spin reorient a side-looking sensor.

Compare access to a face, a side pocket and an angled rim of a die casting before fixing the camera bracket.

Bolt the base on its four-hole circle. Locate the camera carrier on the ISO tool interface. Add the lens working distance to the flange transform. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 5
- Moving axes — 6
- Arm pitches — 425 + 392.2 mm
- Base to shoulder — 162.5 mm
- Wrist offsets — 133.3 · 99.7 · 99.6 mm

## Installation

- Base — Ø149 · 4 × Ø8.4 on Ø132
- Tool face — ISO 9409-1-50-4-M6 · Ø31.5 register

## Mechanical bill of materials

- 1 × unit-offset-elbow-scan (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Loader yaw — Drive from -34 to 28 deg. Moves Loader pan, Loader shoulder cover.
- Loader shoulder — Drive from 0 to 28 deg. Moves Loader upper arm, Loader outer cap 0, Loader seal 0, Loader outer cap 1, Loader seal 1.
- Loader elbow — Drive from -24 to 20 deg. Moves Loader elbow, Loader elbow cover, Loader wrist cover.
- Loader wrist pitch — Drive from -19 to 17 deg. Moves Loader wrist axle, Loader wrist seal.
- Loader wrist yaw — Drive from -18 to 32 deg. Moves Loader wrist turret, Loader tool cap.
- Loader tool roll — Drive from -13 to 43 deg. Moves Loader tool face.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Loader yaw (degrees) — 0 → -12 → -34 → 5 → 28 → 0
- Loader shoulder (degrees) — 0 → 28 → 14 → 5 → 17 → 0
- Loader elbow (degrees) — 0 → -24 → 0 → 20 → 9 → 0
- Loader wrist pitch (degrees) — 0 → -4 → -19 → 17 → -11 → 0
- Loader wrist yaw (degrees) — 0 → 12 → 32 → 14 → -18 → 0
- Loader tool roll (degrees) — 0 → 5 → 20 → 43 → -13 → 0
