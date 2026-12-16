# Reversible tote transfer bed

A bank of independently driven cylindrical rollers moves a flat tote along the top of a small mobile robot.

Centre a 400 × 300 mm returnable bin before carrying it between two same-height packing stations.

Fit all rollers cable ends to the same bent sidewall. Broach 11.2 mm across flats there and use the M8 screw ends opposite. Mount the tray to the robot with clear access for the cables. Run the motor controllers at equal surface speed. The bin motion assumes no slip. The model uses round seat envelopes. Keep the actual cable seat hexagonal. Nuts, cables and controllers are omitted. Verify bin retention before travelling.

## Mechanical data

- Cycle steps — 4
- Moving axes — 8
- Example index — 120 mm
- Cargo footprint — 400 × 300 mm
- Transfer direction — +X

## Installation

- Roller pitch — 76 mm, seven positions
- Frame bore — 11.2 mm AF hex opposite Ø8.5
- Chassis — 4 × Ø9 on 390 × 360 mm
- Transfer height — 83 mm over chassis

## Mechanical bill of materials

- 7 × amr-ec5000 (default) — Specify plain tube, RL 440 mm, installation length 450 mm, M8 female end. Include the cable-end fastener kit.
- 1 × amr-tote-cradle (default) — Machine roller seats at 76 mm pitch, at Z58 from the underside. Broach cable-side seats to retain the motor shafts.
- 7 × socket-head-cap (m8-12) — One opposite the cable side of each roller through a 5 mm wall. Confirm thread engagement.
- 1 × amr-tote-bin (default) — Use a stiff, continuous base. Select height for the payload and travel envelope.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Roller 1 — Drive from 0 to 275.0197 deg. Moves Roller 1.
- Roller 2 — Follows Roller 1 × 1. Moves Roller 2.
- Roller 3 — Follows Roller 1 × 1. Moves Roller 3.
- Roller 4 — Follows Roller 1 × 1. Moves Roller 4.
- Roller 5 — Follows Roller 1 × 1. Moves Roller 5.
- Roller 6 — Follows Roller 1 × 1. Moves Roller 6.
- Roller 7 — Follows Roller 1 × 1. Moves Roller 7.
- Cargo travel — Follows Roller 1 × 0.43633231. Moves Bin.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Roller 1 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 2 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 3 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 4 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 5 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 6 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Roller 7 (degrees) — 0 → 137.51 → 275.02 → 137.51 → 0
- Cargo travel (mm) — 0 → 60 → 120 → 60 → 0
