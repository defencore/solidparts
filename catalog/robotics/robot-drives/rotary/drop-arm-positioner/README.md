# L-arm turnover positioner

The outboard platter orbits a horizontal pivot on a rigid drop arm. An independent spindle rotates the platter about its normal.

Place a gearbox cover on the low plate, then raise and tip it to reach a recessed gasket track from below.

Program the work offset relative to the moving platter center. In this layout it hangs 550 mm below the roll axis. Keep the rear wall outside the arm sweep. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled. Hide the surrounding bearing housings to inspect the shafts. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Turnover — 120° swing
- Plate motion — 90° trim during turnover

## Installation

- Load plane at home — 700 mm
- Layout pivot height — 1,250 mm
- Layout eccentricity — 550 mm

## Mechanical bill of materials

- 1 × kp2-sv1100 (default) — Order the swivel and rotary axes together. Confirm the actual arm offset and fixture layout for the selected configuration.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Swivel drive, Upright, Swivel case, Planetary hub to see the drive.

- Drop arm — Follows Drop arm shaft × 1. Moves Swing plate, Offset arm, Planetary hub.
- Plate alignment — Follows Plate alignment shaft × 1. Moves Turn plate.
- Drop arm shaft — Drive from 0 to 120 deg. Moves Drop arm coupling.
- Plate alignment shaft — Drive from 0 to 90 deg. Moves Plate alignment coupling.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Drop arm (degrees) — 0 → 60 → 120 → 120 → 120 → 60 → 0
- Plate alignment (degrees) — 0 → 0 → 90 → 90 → 0 → 0 → 0
- Drop arm shaft (degrees) — 0 → 60 → 120 → 120 → 120 → 60 → 0
- Plate alignment shaft (degrees) — 0 → 0 → 90 → 90 → 0 → 0 → 0
