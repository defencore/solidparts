# Four-motor skid-steer cradle

Front and rear wheel drives share a side command on a rigid folded tray with a central service opening.

Fit a low-speed inspection rover with four powered contacts and a removable battery tray over the central window.

Match both wheels on each side. The cycle rolls forward then commands unequal speeds for a skid turn. Actual turn radius depends on tyre scrub and floor grip. Mount the drives through the Ø54 holes with the cable openings upwards. Match the unoccupied bolt position to the leads. Hide the motor housing and fixed annulus. Drive each motor input by 90° for 10° of wheel rotation. The indexed planets roll between the sun and stationary ring. The 9:1 stage uses simplified pitch cylinders with display clearance. Internal geometry illustrates the ratio, not the supplier gear design. The formed blank needs drilling and milling. Bolt heads, corner radii and fasteners are omitted. Verify the flange clocking before machining. Supply compatible motor controllers, wiring, host attachment and load support.

## Mechanical data

- Cycle steps — 4
- Moving axes — 20
- Wheelbase — 270 mm
- Track — 356.5 mm
- Drive — MPW52 geared brushless wheel
- Tread — Ø150 × 34.5 mm
- Roll per turn — 471.2 mm nominal
- Motor to wheel — 9:1 · fixed annulus

## Installation

- Battery window — 166 × 200 mm
- Chassis holes — 4 × Ø9 on 356 × 266 mm
- Deck above floor — 141 mm
- Wheel clearance — Reserve outboard space to 150 mm above the floor
- Motor face — 7 × M4 on Ø62 mm
- Cable relief — 20 mm wide, top at 40 mm above centre

## Mechanical bill of materials

- 4 × amr-mpw52 (default) — Select wheel 0 with differential encoder, no brake. Provide a motor drive per wheel.
- 1 × amr-skid-plate (default) — Order formed to the outer dimensions. Machine the cable and bolt clearances after bending using the wheel centre 66 mm below the upper face.
- 28 × socket-head-cap (m4-10) — Drive flange, seven per motor. Maximum engagement 5 mm.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Rear R motor housing, Rear R fixed annulus, Rear L motor housing, Rear L fixed annulus, Front R motor housing, Front R fixed annulus, Front L motor housing, Front L fixed annulus to see the drive.

- Rear R motor input — Drive from 0 to 1620 deg. Moves Rear R rotor and sun.
- Rear R wheel carrier — Follows Rear R motor input × 0.11111111. Moves Rear R carrier, Rear R wheel, Rear R tread, Rear R cap.
- Rear R planet 1 spin — Follows Rear R motor input × -0.25396825. Moves Rear R planet 1.
- Rear R planet 2 spin — Follows Rear R motor input × -0.25396825. Moves Rear R planet 2.
- Rear R planet 3 spin — Follows Rear R motor input × -0.25396825. Moves Rear R planet 3.
- Rear L motor input — Drive from 0 to 1215 deg. Moves Rear L rotor and sun.
- Rear L wheel carrier — Follows Rear L motor input × 0.11111111. Moves Rear L carrier, Rear L wheel, Rear L tread, Rear L cap.
- Rear L planet 1 spin — Follows Rear L motor input × -0.25396825. Moves Rear L planet 1.
- Rear L planet 2 spin — Follows Rear L motor input × -0.25396825. Moves Rear L planet 2.
- Rear L planet 3 spin — Follows Rear L motor input × -0.25396825. Moves Rear L planet 3.
- Front R motor input — Drive from 0 to 1620 deg. Moves Front R rotor and sun.
- Front R wheel carrier — Follows Front R motor input × 0.11111111. Moves Front R carrier, Front R wheel, Front R tread, Front R cap.
- Front R planet 1 spin — Follows Front R motor input × -0.25396825. Moves Front R planet 1.
- Front R planet 2 spin — Follows Front R motor input × -0.25396825. Moves Front R planet 2.
- Front R planet 3 spin — Follows Front R motor input × -0.25396825. Moves Front R planet 3.
- Front L motor input — Drive from 0 to 1215 deg. Moves Front L rotor and sun.
- Front L wheel carrier — Follows Front L motor input × 0.11111111. Moves Front L carrier, Front L wheel, Front L tread, Front L cap.
- Front L planet 1 spin — Follows Front L motor input × -0.25396825. Moves Front L planet 1.
- Front L planet 2 spin — Follows Front L motor input × -0.25396825. Moves Front L planet 2.
- Front L planet 3 spin — Follows Front L motor input × -0.25396825. Moves Front L planet 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Rear R motor input (degrees) — 0 → 810 → 1620 → 810 → 0
- Rear R wheel carrier (degrees) — 0 → 90 → 180 → 90 → 0
- Rear R planet 1 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear R planet 2 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear R planet 3 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear L motor input (degrees) — 0 → 810 → 1215 → 810 → 0
- Rear L wheel carrier (degrees) — 0 → 90 → 135 → 90 → 0
- Rear L planet 1 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
- Rear L planet 2 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
- Rear L planet 3 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
- Front R motor input (degrees) — 0 → 810 → 1620 → 810 → 0
- Front R wheel carrier (degrees) — 0 → 90 → 180 → 90 → 0
- Front R planet 1 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Front R planet 2 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Front R planet 3 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Front L motor input (degrees) — 0 → 810 → 1215 → 810 → 0
- Front L wheel carrier (degrees) — 0 → 90 → 135 → 90 → 0
- Front L planet 1 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
- Front L planet 2 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
- Front L planet 3 spin (degrees) — -0 → -205.714 → -308.571 → -205.714 → -0
