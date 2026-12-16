# Reciprocating slot finisher

A pneumatic file slides along its own axis while a compliant joint permits a small lateral deflection.

Finish the parallel walls of an injection-molded slot where a rotary burr would round the inside corners.

Bolt the side flat to a matching plate and connect separate air supplies for drive and compliance. Fit the flat file with a 5 mm shank. The study slows two reciprocations and shows a small tool lean. The compliance mechanism, hose ends and file teeth are simplified. Confirm file reach and mounting datums with the supplier.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Stroke — 5 mm
- Shown deflection — 0.9°
- Housing OD — 109.2 mm
- Chuck travel from housing — 127.6–132.6 mm

## Installation

- Side mount — 4 × M6, depth 9 mm
- File shank — Ø5 mm, insertion 18 mm
- Hoses — 10 mm drive and 4 mm compliance

## Mechanical bill of materials

- 1 × crt12-file (default) — Specify the 5 mm chuck. The rectangular file in the standard set is shown. Replacement reference 3710-50-1459.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cylinder, Nose, Nose guide to see the drive.

- Radial float — Drive from 0 to 0.9 deg. Moves Cylinder, Nose, Nose guide.
- File stroke — Drive from 0 to 5 mm. Moves Slider, Chuck, File shank, Flat file.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Radial float (degrees) — 0 → 0.9 → 0.9 → 0.9 → 0
- File stroke (mm) — 0 → 5 → 0 → 5 → 0
