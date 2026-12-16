# Powered pipe turning rolls

A drive bed turns a cylindrical workpiece while a second idler bed supports the far end. The four rollers turn together under a round load.

Keep the weld seam under a stationary robot torch while rotating a cylindrical shell about its longitudinal axis.

Align the two beds and set spacing to suit the shell. Here a Ø750 mm shell would touch Ø250 mm rollers on 600 mm centers. Its axis would be 400 mm above the roller centers. One full shell turn requires three reverse roller turns without slip. The example shows one roller revolution and assumes contact at the idlers. Provide the workpiece, axial restraint and a compatible speed command. The adjustable mount, motors and bases are schematic. Verify both bed drawings, shell support and balance with the supplier. Drive A roller by 360 degrees and follow the gold seam through −120 degrees. The example tube is work stock and moves the two unpowered rollers by friction.

## Mechanical data

- Cycle steps — 4
- Moving axes — 5
- Roller diameter — 250 mm
- Example workpiece — Ø750 mm shell, supplied by user
- Example shaft speed ratio — Shell −1/3 of roller speed

## Installation

- Roller pitch in layout — 600 mm
- Bed spacing in layout — 1,300 mm
- Shell center in layout — 690 mm above floor

## Mechanical bill of materials

- 1 × roll-gk05d (default) — Order the powered twin roller bed with both geared drives.
- 1 × roll-gk05i (default) — Install the matched passive roller bed parallel to the drive bed.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Drive A roller — Drive from 0 to 360 deg. Moves Drive A axle, Drive A hub, Drive A tyre.
- Drive B roller — Follows Drive A roller × 1. Moves Drive B axle, Drive B hub, Drive B tyre.
- Idler A roller — Follows Drive A roller × 1. Moves Idler A axle, Idler A hub, Idler A tyre.
- Idler B roller — Follows Drive A roller × 1. Moves Idler B axle, Idler B hub, Idler B tyre.
- Pipe rotation — Follows Drive A roller × -0.33333333. Moves Sample shell, Seam tracker.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Drive A roller (degrees) — 0 → 90 → 180 → 270 → 360
- Drive B roller (degrees) — 0 → 90 → 180 → 270 → 360
- Idler A roller (degrees) — 0 → 90 → 180 → 270 → 360
- Idler B roller (degrees) — 0 → 90 → 180 → 270 → 360
- Pipe rotation (degrees) — 0 → -30 → -60 → -90 → -120
