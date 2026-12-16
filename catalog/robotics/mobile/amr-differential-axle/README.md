# Differential AMR drive axle

Two independently commanded wheel motors face outwards on one inverted channel. The axle can pivot the robot about its midpoint.

Place the axle across the centre of a warehouse AMR with a spring-loaded caster at each end.

The first quarter turn drives straight. Reversing the left wheel while the right continues pivots the chassis. Reverse the motor polarity convention on the mirrored side. Mount the drives through the Ø54 holes with the cable openings upwards. Match the unoccupied bolt position to the leads. Hide the motor housing and fixed annulus. Drive each motor input by 90° for 10° of wheel rotation. The indexed planets roll between the sun and stationary ring. The 9:1 stage uses simplified pitch cylinders with display clearance. Internal geometry illustrates the ratio, not the supplier gear design. The formed blank needs drilling and milling. Bolt heads, corner radii and fasteners are omitted. Verify the flange clocking before machining. Supply compatible motor controllers, wiring, host attachment and load support.

## Mechanical data

- Cycle steps — 4
- Moving axes — 10
- Track — 306.5 mm
- Drive — MPW52 geared brushless wheel
- Tread — Ø150 × 34.5 mm
- Roll per turn — 471.2 mm nominal
- Motor to wheel — 9:1 · fixed annulus

## Installation

- Chassis holes — 4 × Ø9 on 96 × 216 mm
- Deck above floor — 141 mm
- Wheel clearance — Reserve outboard space to 150 mm above the floor
- Motor face — 7 × M4 on Ø62 mm
- Cable relief — 20 mm wide, top at 40 mm above centre

## Mechanical bill of materials

- 2 × amr-mpw52 (default) — Select wheel 0 with differential encoder, no brake. Provide a motor drive per wheel.
- 1 × amr-axle-plate (default) — Order formed to the outer dimensions. Machine the cable and bolt clearances after bending using the wheel centre 66 mm below the upper face.
- 14 × socket-head-cap (m4-10) — Drive flange, seven per motor. Maximum engagement 5 mm.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive R motor housing, Drive R fixed annulus, Drive L motor housing, Drive L fixed annulus to see the drive.

- Drive R motor input — Drive from 0 to 1620 deg. Moves Drive R rotor and sun.
- Drive R wheel carrier — Follows Drive R motor input × 0.11111111. Moves Drive R carrier, Drive R wheel, Drive R tread, Drive R cap.
- Drive R planet 1 spin — Follows Drive R motor input × -0.25396825. Moves Drive R planet 1.
- Drive R planet 2 spin — Follows Drive R motor input × -0.25396825. Moves Drive R planet 2.
- Drive R planet 3 spin — Follows Drive R motor input × -0.25396825. Moves Drive R planet 3.
- Drive L motor input — Drive from 0 to 810 deg. Moves Drive L rotor and sun.
- Drive L wheel carrier — Follows Drive L motor input × 0.11111111. Moves Drive L carrier, Drive L wheel, Drive L tread, Drive L cap.
- Drive L planet 1 spin — Follows Drive L motor input × -0.25396825. Moves Drive L planet 1.
- Drive L planet 2 spin — Follows Drive L motor input × -0.25396825. Moves Drive L planet 2.
- Drive L planet 3 spin — Follows Drive L motor input × -0.25396825. Moves Drive L planet 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Drive R motor input (degrees) — 0 → 810 → 1620 → 810 → 0
- Drive R wheel carrier (degrees) — 0 → 90 → 180 → 90 → 0
- Drive R planet 1 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Drive R planet 2 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Drive R planet 3 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Drive L motor input (degrees) — 0 → 810 → 0 → 810 → 0
- Drive L wheel carrier (degrees) — 0 → 90 → 0 → 90 → 0
- Drive L planet 1 spin (degrees) — -0 → -205.714 → -0 → -205.714 → -0
- Drive L planet 2 spin (degrees) — -0 → -205.714 → -0 → -205.714 → -0
- Drive L planet 3 spin (degrees) — -0 → -205.714 → -0 → -205.714 → -0
