# Opposed cobot handoff

Two opposed elbow arms approach a common horizontal datum. The second arm takes over a part before the first one retracts.

Check access around a transfer fixture for a small cylindrical pin. The opposed bare tool faces approach within 80 mm of each other.

Locate both bases on the same table at the offsets listed. Size the tool projections around the face gap. Add a handoff interlock and independently validate the synchronized trajectories. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 5
- Moving axes — 12
- Arm pitches — 243.55 + 213.2 mm
- Base to shoulder — 151.85 mm
- Wrist offsets — 131.05 · 85.35 · 92.1 mm

## Installation

- Base — Ø128 · 4 × Ø6.6 on Ø110
- Tool face — ISO 9409-1-50-4-M6 · Ø31.5 register
- Base center offsets — ΔX 837.122 · ΔY 262.10 mm · second yaw 180°
- Nominal face gap at handoff — 76 mm

## Mechanical bill of materials

- 2 × unit-opposed-handoff (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Loader yaw — Drive from -19 to 0 deg. Moves Loader pan, Loader shoulder cover.
- Loader shoulder — Drive from -6 to 18 deg. Moves Loader upper arm, Loader outer cap 0, Loader seal 0, Loader outer cap 1, Loader seal 1.
- Loader elbow — Drive from -18 to 6 deg. Moves Loader elbow, Loader elbow cover, Loader wrist cover.
- Loader wrist pitch — Drive from -23 to 0 deg. Moves Loader wrist axle, Loader wrist seal.
- Loader wrist yaw — Drive from -19 to 0 deg. Moves Loader wrist turret, Loader tool cap.
- Loader tool roll — Drive from 0 to 36 deg. Moves Loader tool face.
- Receiver yaw — Drive from 0 to 25 deg. Moves Receiver pan, Receiver shoulder cover.
- Receiver shoulder — Drive from -18 to 0 deg. Moves Receiver upper arm, Receiver outer cap 0, Receiver seal 0, Receiver outer cap 1, Receiver seal 1.
- Receiver elbow — Drive from 0 to 18 deg. Moves Receiver elbow, Receiver elbow cover, Receiver wrist cover.
- Receiver wrist pitch — Drive from -20 to 0 deg. Moves Receiver wrist axle, Receiver wrist seal.
- Receiver wrist yaw — Drive from 0 to 25 deg. Moves Receiver wrist turret, Receiver tool cap.
- Receiver tool roll — Drive from -36 to 0 deg. Moves Receiver tool face.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Loader yaw (degrees) — 0 → 0 → 0 → 0 → -19 → 0
- Loader shoulder (degrees) — 0 → 18 → 18 → 0 → -6 → 0
- Loader elbow (degrees) — 0 → -18 → -18 → 0 → 6 → 0
- Loader wrist pitch (degrees) — 0 → 0 → 0 → 0 → -23 → 0
- Loader wrist yaw (degrees) — 0 → 0 → 0 → 0 → -19 → 0
- Loader tool roll (degrees) — 0 → 0 → 0 → 0 → 36 → 0
- Receiver yaw (degrees) — 0 → 0 → 0 → 0 → 25 → 0
- Receiver shoulder (degrees) — 0 → 0 → -18 → -18 → 0 → 0
- Receiver elbow (degrees) — 0 → 0 → 18 → 18 → 0 → 0
- Receiver wrist pitch (degrees) — 0 → 0 → 0 → 0 → -20 → 0
- Receiver wrist yaw (degrees) — 0 → 0 → 0 → 0 → 25 → 0
- Receiver tool roll (degrees) — 0 → 0 → 0 → 0 → -36 → 0
