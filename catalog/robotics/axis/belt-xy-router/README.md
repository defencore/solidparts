# Dual-drive XY sorting portal

Two synchronized belt axes translate a single crossbeam. The third drive routes the tool between one infeed and three outfeed nests.

Position a small part sorter above three parallel conveyor lanes. Attach a short lifting gripper to the cross carriage.

Use the LC40 dual-motor XY kit with X-MCC3-KX14B. Supply a level extrusion frame. Install the two X drives on the outside faces, square their home positions and configure gantry lock before attaching a payload. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Programmed path — 320 mm transfer to bins on 180 mm centers
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Near per input turn — 90 mm
- Far per input turn — 90 mm
- Bridge per input turn — 90 mm

## Installation

- Base fixing — 40 mm extrusion with 8 mm T-slots · paired rails
- Output interface — M4 on 50 × 25 mm centers

## Mechanical bill of materials

- 3 × belt-lc40b0500 (default) — Each drive line requires one motor, AC183 coupling and AP187 sensor bracket. Order the matching gantry fastener set K0068.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Near Channel, Near Drive housing, Near Return housing, Far Channel, Far Drive housing, Far Return housing, Bridge Channel, Bridge Drive housing, Bridge Return housing to see the drive.

- Infeed traverse — Follows Near pulley rotation × 0.25. Moves Near Carriage 1, Near Belt clamp 1, Far Carriage 1, Far Belt clamp 1, Bridge Channel, Bridge Way 1, Bridge Way 2, Bridge Drive housing, Bridge Drive wrap, Bridge Drive strand, Bridge Return housing, Bridge Return wrap, Bridge Return strand, Bridge Motor, Bridge Encoder.
- Bin selection — Follows Bridge pulley rotation × 0.25. Moves Bridge Carriage 1, Bridge Belt clamp 1.
- Near pulley rotation — Drive from 0 to 1280 deg. Moves Near Pulley axle, Near Pulley, Near Pulley hub, Near Pulley index.
- Near idler rotation — Follows Near pulley rotation × 1. Moves Near Idler axle, Near Idler, Near Idler hub, Near Idler index.
- Far pulley rotation — Follows Near pulley rotation × 1. Moves Far Pulley axle, Far Pulley, Far Pulley hub, Far Pulley index.
- Far idler rotation — Follows Near pulley rotation × 1. Moves Far Idler axle, Far Idler, Far Idler hub, Far Idler index.
- Bridge pulley rotation — Drive from -720 to 720 deg. Moves Bridge Pulley axle, Bridge Pulley, Bridge Pulley hub, Bridge Pulley index.
- Bridge idler rotation — Follows Bridge pulley rotation × 1. Moves Bridge Idler axle, Bridge Idler, Bridge Idler hub, Bridge Idler index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Infeed traverse (mm) — 0 → 320 → 0 → 320 → 0 → 320 → 0
- Bin selection (mm) — 0 → -180 → 0 → 0 → 0 → 180 → 0
- Near pulley rotation (degrees) — 0 → 1280 → 0 → 1280 → 0 → 1280 → 0
- Near idler rotation (degrees) — 0 → 1280 → 0 → 1280 → 0 → 1280 → 0
- Far pulley rotation (degrees) — 0 → 1280 → 0 → 1280 → 0 → 1280 → 0
- Far idler rotation (degrees) — 0 → 1280 → 0 → 1280 → 0 → 1280 → 0
- Bridge pulley rotation (degrees) — 0 → -720 → 0 → 0 → 0 → 720 → 0
- Bridge idler rotation (degrees) — 0 → -720 → 0 → 0 → 0 → 720 → 0
