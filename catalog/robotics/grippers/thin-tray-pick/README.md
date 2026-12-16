# Low-profile tray clamp

The actuator sits behind two short precision slides. A shallow body keeps the wrist close to the pickup plane.

Grip the outside of a 12 mm wide carrier from a shallow feeder tray where tall fingers would hit the cover.

Present the Z face of the slides to the carrier. Contact the short flat ends and leave room for the guides behind them. The cycle stops 0.1 mm short of face contact. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide the flat cylinder and finger guide to inspect the example drive. Opposing pistons move two racks. A single idler synchronizes the slides. The internal arrangement is illustrative. Verify actual cylinder construction with the supplier.

## Mechanical data

- Cycle steps — 3
- Moving axes — 3
- Rated total stroke — 24 mm
- Bare gap in demo — 0.1–24 mm
- Body — 68 × 40 × 19 mm
- Overall height — 25 mm

## Installation

- Rear mount — 2 × M4, 58 mm centers, 10 mm deep
- Location — Ø3 mm seats, 42 mm centers
- Ports — 2 × M5

## Mechanical bill of materials

- 1 × grip-mhf2-12d1 (default) — Double-acting long version. Use the rear face or the supplied dedicated mounting screws.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Flat cylinder, Finger guide to see the drive.

- Left low slide — Drive from 0 to 11.95 mm. Moves Left slide, Left seal, Left rack, Left piston, Left rod, Left clevis, Left key.
- Right low slide — Follows Left low slide × -1. Moves Right slide, Right seal, Right rack, Right piston, Right rod, Right clevis, Right key.
- Synchronizer — Follows Left low slide × 13.021768. Moves Idler pinion.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Left low slide (mm) — 0 → 11.95 → 11.95 → 0
- Right low slide (mm) — 0 → -11.95 → -11.95 → 0
- Synchronizer (degrees) — 0 → 155.61 → 155.61 → 0
