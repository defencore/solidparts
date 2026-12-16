# Vacuum sheet separator

A vacuum-actuated piston reaches for the top sheet, seals and retracts to peel up one corner.

Pick a veneer sheet at a corner before the robot starts a full transfer. Pair with a second pickup when the sheet needs support.

Mount vertically above the stack. Connect vacuum to the head and fit the male-thread cup to the rod. Set the stack surface within the 28 mm reach. The study represents the self-reversing lift after the lip seals. Confirm separation with a double-sheet sensor. Port locations and the internal valve are schematic.

## Mechanical data

- Cycle steps — 5
- Moving axes — 1
- Lift stroke — 28 mm
- Cup diameter — 30 mm
- Actuation — Vacuum and return spring

## Installation

- Housing — Ø50 mm
- Cylinder mount — M8, check port orientation
- Cup thread — G1/8
- Hose connection — G1/8

## Mechanical bill of materials

- 1 × hs-28-32 (default) — Connect the vacuum port on the head. The cup is a separate order.
- 1 × suf-30-nbr (default) — Screw the 7.5 mm male thread into the piston rod.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Barrel, Gland to see the drive.

- Vacuum piston — Drive from 0 to 28 mm. Moves Piston, Hollow rod, Nipple, Adapter, Lip.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Vacuum piston (mm) — 0 → 28 → 28 → 0 → 0 → 0
