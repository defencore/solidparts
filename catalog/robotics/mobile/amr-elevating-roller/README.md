# Variable-height pallet conveyor

A telescoping deck raises a pallet to a second transfer height. The rollers are held during the lift and run together at the upper station.

Exchange a rigid 1000 × 800 mm pallet between conveyors at 563 mm and 803 mm using a MiR1350 or MiR600.

Mount the complete ROEQ TR1000 Auto on the robot. Check station docking and cargo handshakes before triggering the roller drive. The model shows a short centring move at the upper height, assuming no slip. The cylinders represent the lift envelope. Internal lift hardware, roller diameters, pitch and frame details are illustrative. Add a compatible station interface and the host robot.

## Mechanical data

- Cycle steps — 4
- Moving axes — 14
- Example index — 175 mm
- Cargo footprint — 1000 × 800 mm
- Transfer direction — +X

## Installation

- Host — MiR600 or MiR1350
- Height to roller crown — 563–803 mm from floor
- Bed — 1320 × 1066 mm
- Roller span — 960 mm

## Mechanical bill of materials

- 1 × amr-tr1000 (default) — Order the automatic-height conveyor for MiR600 or MiR1350 with its robot mounting kit.
- 1 × amr-transit-pallet (default) — Use uninterrupted runners parallel to X so that the load bridges multiple rollers.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Deck rise — Drive from 0 to 240 mm. Moves Deck frame, Top post 1, Top post 2, Top post 3, Top post 4, Guard 1, Guard 2.
- Mid sleeve — Follows Deck rise × 0.33333333. Moves Lower post 1, Lower post 2, Lower post 3, Lower post 4.
- High sleeve — Follows Deck rise × 0.66666667. Moves Upper post 1, Upper post 2, Upper post 3, Upper post 4.
- Roller 1 — Drive from 0 to 222.8169 deg. Moves Roller 1.
- Roller 2 — Follows Roller 1 × 1. Moves Roller 2.
- Roller 3 — Follows Roller 1 × 1. Moves Roller 3.
- Roller 4 — Follows Roller 1 × 1. Moves Roller 4.
- Roller 5 — Follows Roller 1 × 1. Moves Roller 5.
- Roller 6 — Follows Roller 1 × 1. Moves Roller 6.
- Roller 7 — Follows Roller 1 × 1. Moves Roller 7.
- Roller 8 — Follows Roller 1 × 1. Moves Roller 8.
- Roller 9 — Follows Roller 1 × 1. Moves Roller 9.
- Roller 10 — Follows Roller 1 × 1. Moves Roller 10.
- Cargo travel — Follows Roller 1 × 0.78539816. Moves Pallet.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Deck rise (mm) — 0 → 240 → 240 → 240 → 0
- Mid sleeve (mm) — 0 → 80 → 80 → 80 → 0
- High sleeve (mm) — 0 → 160 → 160 → 160 → 0
- Roller 1 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 2 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 3 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 4 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 5 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 6 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 7 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 8 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 9 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Roller 10 (degrees) — 0 → 0 → 222.817 → 0 → 0
- Cargo travel (mm) — 0 → 0 → 175 → 0 → 0
