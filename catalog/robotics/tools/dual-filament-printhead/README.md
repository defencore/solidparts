# Dual-drive filament printhead

A pair of opposed hobbed wheels feeds filament toward the hot end. A cutaway exposes both wheels and their retraction motion.

Mount a direct-drive printhead on a small Cartesian robot for conformal bead deposition on curved parts.

Use the 1.75 mm direct kit with its motor, fan and temperature controller. The feed is computed at a nominal 3.875 mm rolling radius. The cycle shows a prime and matching retract. Calibrate feed with the fitted hobs. The section omits the front cover, gearing, tensioner and wiring. Verify the mounting slot positions on the actual kit.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Filament — Ø1.75 mm
- Nozzle — 0.4 mm
- Prime and retract — 12 mm
- Drive — Opposed feed wheels

## Installation

- Mount — M3 T-slot hardware
- Nominal mounting plate — 5 mm
- Heater — 24 V configuration

## Mechanical bill of materials

- 1 × hemera-xs-kit (default) — Select the complete direct-drive kit with heater, nozzle, fan and supplied M3 T-nuts.
- 1 × polymer-feedstock (default) — The short segment is a sample of a continuous feed from a spool. Choose polymer to suit the substrate.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive housing to see the drive.

- Filament travel — Follows Left hob × -0.067631509. Moves Filament.
- Left hob — Drive from -177.4321 to 0 deg. Moves Left shaft, Left hob.
- Right hob — Follows Left hob × -1. Moves Right shaft, Right hob.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Filament travel (mm) — 0 → 12 → 12 → 0 → 0
- Left hob (degrees) — 0 → -177.432 → -177.432 → 0 → 0
- Right hob (degrees) — 0 → 177.432 → 177.432 → 0 → 0
