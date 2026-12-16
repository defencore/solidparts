# Four-carriage process gantry

A belt-driven cross slide shares a wide tool deck with a parallel passive guide. Four bearing points spread a long tool’s moment across both rails.

Move a wide line illuminator and camera over three tray lanes. Register the camera at the deck center and keep the illumination offset fixed.

Order the LC40 dual-motor quad-carriage gantry with X-MCC3-KX14B. Fit both rails on a common plane. Bolt AP246 to the four Y carriages with its cable tab away from the working envelope. Verify parallelism over both diagonals. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Programmed path — 400 mm lines at 140 mm row spacing
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Near per input turn — 90 mm
- Far per input turn — 90 mm
- Bridge per input turn — 90 mm

## Installation

- Base fixing — 40 mm extrusion with 8 mm T-slots · paired rails
- Output interface — AP246 · M6 metric grid on 190 × 220 mm deck

## Mechanical bill of materials

- 3 × belt-lc40b0650-n2 (default) — Each drive line requires one motor, AC183 coupling and AP187 sensor bracket. Order the matching gantry fastener set K0068 twice.
- 1 × guide-lc40g0700-n2 (default) — Install the passive side parallel to the powered crossbeam. Couple the carriages using the common AP246 plate.
- 1 × ap246-plate (default) — Use the 16 M4 deck holes over the four carriage patterns. The cable guide extension and secondary mount holes are omitted.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Near Channel, Near Drive housing, Near Return housing, Far Channel, Far Drive housing, Far Return housing, Bridge Channel, Bridge Drive housing, Bridge Return housing to see the drive.

- Bridge drive — Follows Near pulley rotation × 0.25. Moves Near Carriage 1, Near Belt clamp 1, Near Carriage 2, Near Belt clamp 2, Far Carriage 1, Far Belt clamp 1, Far Carriage 2, Far Belt clamp 2, Bridge Channel, Bridge Way 1, Bridge Way 2, Bridge Drive housing, Bridge Drive wrap, Bridge Drive strand, Bridge Return housing, Bridge Return wrap, Bridge Return strand, Bridge Motor, Bridge Encoder, Follower Channel, Follower Way 1, Follower Way 2.
- Crossbeam — Follows Bridge pulley rotation × 0.25. Moves Bridge Carriage 1, Bridge Belt clamp 1, Bridge Carriage 2, Bridge Belt clamp 2, Follower Carriage 1, Follower Carriage 2, Carriage bridge.
- Near pulley rotation — Drive from 0 to 1600 deg. Moves Near Pulley axle, Near Pulley, Near Pulley hub, Near Pulley index.
- Near idler rotation — Follows Near pulley rotation × 1. Moves Near Idler axle, Near Idler, Near Idler hub, Near Idler index.
- Far pulley rotation — Follows Near pulley rotation × 1. Moves Far Pulley axle, Far Pulley, Far Pulley hub, Far Pulley index.
- Far idler rotation — Follows Near pulley rotation × 1. Moves Far Idler axle, Far Idler, Far Idler hub, Far Idler index.
- Bridge pulley rotation — Drive from 0 to 1120 deg. Moves Bridge Pulley axle, Bridge Pulley, Bridge Pulley hub, Bridge Pulley index.
- Bridge idler rotation — Follows Bridge pulley rotation × 1. Moves Bridge Idler axle, Bridge Idler, Bridge Idler hub, Bridge Idler index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Bridge drive (mm) — 0 → 400 → 400 → 0 → 0 → 400 → 0
- Crossbeam (mm) — 0 → 0 → 140 → 140 → 280 → 280 → 0
- Near pulley rotation (degrees) — 0 → 1600 → 1600 → 0 → 0 → 1600 → 0
- Near idler rotation (degrees) — 0 → 1600 → 1600 → 0 → 0 → 1600 → 0
- Far pulley rotation (degrees) — 0 → 1600 → 1600 → 0 → 0 → 1600 → 0
- Far idler rotation (degrees) — 0 → 1600 → 1600 → 0 → 0 → 1600 → 0
- Bridge pulley rotation (degrees) — 0 → 0 → 560 → 560 → 1120 → 1120 → 0
- Bridge idler rotation (degrees) — 0 → 0 → 560 → 560 → 1120 → 1120 → 0
