# Powered walking-beam bogie

Two driven wheels move on a common equalising beam around a bronze journal. One axle rises while the other drops.

Carry both wheels on one side of an indoor mobile platform over a low threshold. Use a matching bogie opposite.

Fix the inboard end of the shaft in a rigid chassis socket. Fit a collar on either side of the bushed beam with 0.2 mm end clearance. The imposed rocker angle represents terrain contact. Add travel stops at the chassis. Mount the drives through the Ø54 holes with the cable openings upwards. Match the unoccupied bolt position to the leads. Hide the motor housing and fixed annulus. Drive each motor input by 90° for 10° of wheel rotation. The indexed planets roll between the sun and stationary ring. The 9:1 stage uses simplified pitch cylinders with display clearance. Internal geometry illustrates the ratio, not the supplier gear design. The formed blank needs drilling and milling. Bolt heads, corner radii and fasteners are omitted. Verify the flange clocking before machining. Supply compatible motor controllers, wiring, host attachment and load support.

## Mechanical data

- Cycle steps — 4
- Moving axes — 11
- Suspension — ±6° around Y
- Axle displacement — ±11.5 mm at each wheel
- Drive — MPW52 geared brushless wheel
- Tread — Ø150 × 34.5 mm
- Roll per turn — 471.2 mm nominal
- Motor to wheel — 9:1 · fixed annulus

## Installation

- Pivot — Ø12 × 100 mm shaft, 53.8 mm free inboard
- Motor spacing — 220 mm
- Bush pocket — Ø16 through 20 mm
- Running fit — Ø12.10 finished bush over Ø12 shaft
- Motor face — 7 × M4 on Ø62 mm
- Cable relief — 20 mm wide, top at 40 mm above centre

## Mechanical bill of materials

- 2 × amr-mpw52 (default) — Select wheel 0 with differential encoder, no brake. Provide a motor drive per wheel.
- 1 × amr-rocker-plate (default) — Bore the centre for a Ø16 bush. Cut motor centres 110 mm either side, then drill both bolt patterns.
- 14 × socket-head-cap (m4-25) — Drive flange, seven per motor. Maximum engagement 5 mm.
- 1 × round-shaft (d12-100) — Stationary rocker pivot with chassis end projecting inboard.
- 1 × bronze-sleeve-bearing (d12-20) — Fit at the centre of the rocker. Select a finished 12.10 mm bore after installation for 0.10 mm diametral clearance.
- 2 × two-piece-shaft-collar (s12-32-12-1) — Retain the rocker axially. Clamp each ring to the dead axle.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Front motor housing, Front fixed annulus, Rear motor housing, Rear fixed annulus to see the drive.

- Bogie pitch — Drive from -6 to 6 deg. Moves Wheel carrier, Pivot sleeve, Front motor housing, Front fixed annulus, Front encoder, Front flange, Rear motor housing, Rear fixed annulus, Rear encoder, Rear flange.
- Front motor input — Drive from 0 to 1620 deg. Moves Front rotor and sun.
- Front wheel carrier — Follows Front motor input × 0.11111111. Moves Front carrier, Front wheel, Front tread, Front cap.
- Front planet 1 spin — Follows Front motor input × -0.25396825. Moves Front planet 1.
- Front planet 2 spin — Follows Front motor input × -0.25396825. Moves Front planet 2.
- Front planet 3 spin — Follows Front motor input × -0.25396825. Moves Front planet 3.
- Rear motor input — Drive from 0 to 1620 deg. Moves Rear rotor and sun.
- Rear wheel carrier — Follows Rear motor input × 0.11111111. Moves Rear carrier, Rear wheel, Rear tread, Rear cap.
- Rear planet 1 spin — Follows Rear motor input × -0.25396825. Moves Rear planet 1.
- Rear planet 2 spin — Follows Rear motor input × -0.25396825. Moves Rear planet 2.
- Rear planet 3 spin — Follows Rear motor input × -0.25396825. Moves Rear planet 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Bogie pitch (degrees) — 0 → -6 → 0 → 6 → 0
- Front motor input (degrees) — 0 → 810 → 1620 → 810 → 0
- Front wheel carrier (degrees) — 0 → 90 → 180 → 90 → 0
- Front planet 1 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Front planet 2 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Front planet 3 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear motor input (degrees) — 0 → 810 → 1620 → 810 → 0
- Rear wheel carrier (degrees) — 0 → 90 → 180 → 90 → 0
- Rear planet 1 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear planet 2 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
- Rear planet 3 spin (degrees) — -0 → -205.714 → -411.429 → -205.714 → -0
