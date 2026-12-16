# Pneumatic vane tool inverter

A double-acting rotary vane sweeps a keyed shaft between two end positions. The drive body stays fixed on the robot bracket.

Flip a lightweight inspection mirror from its parked side to the reverse face of a camera mount.

Clamp the keyed output hub near the bearing. Supply a directional valve, metered air lines, end sensors and a balanced mirror bracket. Use the mechanical end settings for positioning. Mid-sweep samples are transit positions. The body and ports are schematic. Check actual end-stop energy, side load and mounting dimensions before use. Apply the 0 to 180 degree sweep at Pneumatic vane. Air acts across the radial blade against the fixed divider. The hub and keyed shaft turn together. Hide Vane case, Bearing cover. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 2
- Sweep — 180° out and back
- Actuation — Double-acting compressed air

## Installation

- Output — Ø10 mm shaft
- Key — 3 × 3 × 18 mm
- Shaft end — M3
- Body — Side bracket, verify pitch on drawing

## Mechanical bill of materials

- 1 × dsr-16-180 (default) — Procure the double-acting keyed shaft unit with the matching bracket and line fittings.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Vane case, Bearing cover to see the drive.

- Pneumatic vane — Drive from 0 to 180 deg. Moves Vane hub.
- Vane shaft — Follows Pneumatic vane × 1. Moves Output, Parallel key.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pneumatic vane (degrees) — 0 → 0 → 90 → 180 → 180 → 90 → 0
- Vane shaft (degrees) — 0 → 0 → 90 → 180 → 180 → 90 → 0
