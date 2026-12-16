# Vertical fixture turntable

A powered faceplate indexes a nest around a fixed vertical axis. The center passage carries fixture services.

Keep a robot camera fixed while presenting the four sides of a valve body for inspection.

Put the work datum over the spindle and align the camera to the first dwell. This cycle uses an unrestricted table with no hose bundle across the rotary joint. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Inspect the underside. In this illustrative final stage a 15-tooth pinion drives the 45-tooth hollow output in reverse. The upstream servo gearhead is simplified. Hide Servo, Reduction case, Bearing rim, Pedestal, Foundation. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 8
- Moving axes — 2
- Process — Four 90° indexes with an inspection dwell after each index
- Axis — Vertical servo

## Installation

- Face height — 705 mm
- Through passage — 60 mm
- Nest — Centered above the vertical datum

## Mechanical bill of materials

- 1 × kp1-v500 (default) — Specify the vertical floor unit without a turning-range-limited energy supply for this continuous cycle.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Servo, Reduction case, Bearing rim, Pedestal, Foundation to see the drive.

- Fixture rotation — Follows Indexer pinion × -0.33333333. Moves Table wheel, Table spindle, Index plate.
- Indexer pinion — Drive from -1080 to 0 deg. Moves Motor rotor, Gearhead spindle, Servo pinion.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Fixture rotation (degrees) — 0 → 90 → 90 → 180 → 180 → 270 → 270 → 360 → 360
- Indexer pinion (degrees) — 0 → -270 → -270 → -540 → -540 → -810 → -810 → -1080 → -1080
