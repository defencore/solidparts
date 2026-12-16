# Horizontal barrel fixture exchanger

Two pairs of faceplates orbit a lengthwise shaft. Each pair can clock a fixture independently after the barrel stops.

Present opposite sides of seat-frame rails to a joining robot where a horizontal carousel would sweep into the next bay.

Check the entire barrel orbit against the floor, especially the fixture at its lowest point. The counterbearings follow the fixtures. This layout uses a small tool envelope and 1,140 mm station spacing. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled. Hide the surrounding bearing housings to inspect the shafts. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 8
- Moving axes — 6
- Change axis — Horizontal X
- Independent roll axes — Two, parallel to the exchange axis

## Installation

- Face spacing — 1,600 mm
- Loading height — 1,019 mm
- Arrangement — Back-to-back fixtures

## Mechanical bill of materials

- 1 × kp3-h2h500 (default) — Select the 1,600 mm face spacing. Specify both driven stations and the common barrel drive.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Exchange servo, Motor upright, Motor race, Geared servo A, Motor rocker, Drive seat A, Geared servo B, Drive seat B to see the drive.

- Barrel turnover — Follows Barrel turnover shaft × 1. Moves Motor rocker, Bearing rocker, Torque beam, Drive seat A, Geared servo A, Idle seat A, Drive seat B, Geared servo B, Idle seat B.
- Fixture A spindle — Follows Fixture A spindle shaft × 1. Moves Drive face A, Idle face A.
- Fixture B spindle — Follows Fixture B spindle shaft × 1. Moves Drive face B, Idle face B.
- Barrel turnover shaft — Drive from 0 to 180 deg. Moves Barrel turnover coupling.
- Fixture A spindle shaft — Drive from 0 to 135 deg. Moves Fixture A spindle coupling.
- Fixture B spindle shaft — Drive from -105 to 0 deg. Moves Fixture B spindle coupling.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Barrel turnover (degrees) — 0 → 0 → 0 → 90 → 180 → 180 → 180 → 90 → 0
- Fixture A spindle (degrees) — 0 → 135 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Fixture B spindle (degrees) — 0 → 0 → 0 → 0 → 0 → -105 → 0 → 0 → 0
- Barrel turnover shaft (degrees) — 0 → 0 → 0 → 90 → 180 → 180 → 180 → 90 → 0
- Fixture A spindle shaft (degrees) — 0 → 135 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Fixture B spindle shaft (degrees) — 0 → 0 → 0 → 0 → 0 → -105 → 0 → 0 → 0
