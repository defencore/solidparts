# Twin trunnion carousel

A vertical exchange table carries two independent roll fixtures between powered heads and following tailstocks.

Clock long crossmembers for a welding robot, then swap the entire fixture to an adjacent handling station.

Set up both 1,600 mm fixture spans about their own roll centers. Restore both roll datums before slewing. The opposed tailstocks follow the rigid work holders. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled. Hide the surrounding bearing housings to inspect the shafts. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 8
- Moving axes — 6
- Change axis — Vertical Z
- Independent roll axes — Two horizontal spindles

## Installation

- Face spacing — 1,600 mm
- Insert height — 950 mm
- Layout station pitch — 1,500 mm

## Mechanical bill of materials

- 1 × kp3-v2h500 (default) — Specify 1,600 mm face spacing and 950 mm insert height with two rotary fixture modules.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Central yaw drive, Slew bearing, DriveA motor, DriveA reducer, DriveA stand, DriveA bearing, DriveB motor, DriveB reducer, DriveB stand, DriveB bearing to see the drive.

- Carousel exchange — Follows Carousel exchange shaft × 1. Moves H carrier, Infeed beam, Return beam, DriveA stand, DriveA hatch, DriveA bearing, DriveA reducer, DriveA motor, IdleA stand, IdleA hatch, IdleA bearing, DriveB stand, DriveB hatch, DriveB bearing, DriveB reducer, DriveB motor, IdleB stand, IdleB hatch, IdleB bearing.
- Fixture A spindle — Follows Fixture A spindle shaft × 1. Moves DriveA flange, IdleA flange.
- Fixture B spindle — Follows Fixture B spindle shaft × 1. Moves DriveB flange, IdleB flange.
- Carousel exchange shaft — Drive from 0 to 180 deg. Moves Carousel exchange coupling.
- Fixture A spindle shaft — Drive from 0 to 135 deg. Moves Fixture A spindle coupling.
- Fixture B spindle shaft — Drive from -105 to 0 deg. Moves Fixture B spindle coupling.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Carousel exchange (degrees) — 0 → 0 → 0 → 90 → 180 → 180 → 180 → 90 → 0
- Fixture A spindle (degrees) — 0 → 135 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Fixture B spindle (degrees) — 0 → 0 → 0 → 0 → 0 → -105 → 0 → 0 → 0
- Carousel exchange shaft (degrees) — 0 → 0 → 0 → 90 → 180 → 180 → 180 → 90 → 0
- Fixture A spindle shaft (degrees) — 0 → 135 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Fixture B spindle shaft (degrees) — 0 → 0 → 0 → 0 → 0 → -105 → 0 → 0 → 0
