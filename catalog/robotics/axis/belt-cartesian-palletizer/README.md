# XYZ belt palletizing portal

Two synchronized drives carry a crossbeam and guide. A four-carriage platform supports an inverted moving Z beam with a stationary motor and brake.

Carry cartons between a pickup point and a pallet grid. Attach the vacuum array to the lower end of the moving ram.

Use the LC40 XYZ gantry kit with the X-MCC4 controller. Fit the brake-equipped motor to the LC40C and square the X pair. Set raised rail supports to clear the descending ram and tool. Configure the vertical brake and interlock the lateral transfer to the raised position. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 10
- Programmed path — 460 × 360 mm transfer, 80 mm descent
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Near per input turn — 90 mm
- Far per input turn — 90 mm
- Bridge per input turn — 90 mm
- Ram per input turn — 90 mm

## Installation

- Base fixing — 40 mm extrusion with 8 mm T-slots · paired rails
- Output interface — LC40C end · M4 on 25 mm pitch

## Mechanical bill of materials

- 3 × belt-lc40b0750-n2 (default) — Each drive line requires one motor, AC183 coupling and AP187 sensor bracket. Order the matching gantry fastener set K0068 twice.
- 1 × guide-lc40g0800-n2 (default) — Install the passive side parallel to the powered crossbeam. Couple the carriages using the common AP246 plate.
- 1 × ap246-plate (default) — Use the 16 M4 deck holes over the four carriage patterns. The cable guide extension and secondary mount holes are omitted.
- 1 × ap266-plate (default) — Join the quad carriage and the stationary Z drive with the matching factory screws. The plate is shown as a mounting envelope.
- 1 × lc40c-braked (default) — Use the NMS23-BE08P1T10A brake motor kit, AC183 and AP265. Keep the 350 mm moving beam clear at both ends.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Near Channel, Near Drive housing, Near Return housing, Far Channel, Far Drive housing, Far Return housing, Bridge Channel, Bridge Drive housing, Bridge Return housing, Ram Fixed head to see the drive.

- Paired belt drives — Follows Near pulley rotation × 0.25. Moves Near Carriage 1, Near Belt clamp 1, Near Carriage 2, Near Belt clamp 2, Far Carriage 1, Far Belt clamp 1, Far Carriage 2, Far Belt clamp 2, Bridge Channel, Bridge Way 1, Bridge Way 2, Bridge Drive housing, Bridge Drive wrap, Bridge Drive strand, Bridge Return housing, Bridge Return wrap, Bridge Return strand, Bridge Motor, Bridge Encoder, Follower Channel, Follower Way 1, Follower Way 2.
- Pallet row — Follows Bridge pulley rotation × 0.25. Moves Bridge Carriage 1, Bridge Belt clamp 1, Bridge Carriage 2, Bridge Belt clamp 2, Follower Carriage 1, Follower Carriage 2, Carriage bridge, Ram adapter, Ram Fixed head, Ram Motor, Ram Motor cap.
- Vertical ram — Follows Ram pulley rotation × 0.25. Moves Ram Moving profile, Ram Rack belt, Ram End flange.
- Near pulley rotation — Drive from 0 to 1840 deg. Moves Near Pulley axle, Near Pulley, Near Pulley hub, Near Pulley index.
- Near idler rotation — Follows Near pulley rotation × 1. Moves Near Idler axle, Near Idler, Near Idler hub, Near Idler index.
- Far pulley rotation — Follows Near pulley rotation × 1. Moves Far Pulley axle, Far Pulley, Far Pulley hub, Far Pulley index.
- Far idler rotation — Follows Near pulley rotation × 1. Moves Far Idler axle, Far Idler, Far Idler hub, Far Idler index.
- Bridge pulley rotation — Drive from 0 to 1440 deg. Moves Bridge Pulley axle, Bridge Pulley, Bridge Pulley hub, Bridge Pulley index.
- Bridge idler rotation — Follows Bridge pulley rotation × 1. Moves Bridge Idler axle, Bridge Idler, Bridge Idler hub, Bridge Idler index.
- Ram pulley rotation — Drive from -320 to 0 deg. Moves Ram Pulley axle, Ram Pulley, Ram Pulley hub, Ram Pulley index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Paired belt drives (mm) — 0 → 0 → 0 → 460 → 460 → 460 → 0
- Pallet row (mm) — 0 → 0 → 0 → 360 → 360 → 360 → 0
- Vertical ram (mm) — 0 → -80 → 0 → 0 → -80 → 0 → 0
- Near pulley rotation (degrees) — 0 → 0 → 0 → 1840 → 1840 → 1840 → 0
- Near idler rotation (degrees) — 0 → 0 → 0 → 1840 → 1840 → 1840 → 0
- Far pulley rotation (degrees) — 0 → 0 → 0 → 1840 → 1840 → 1840 → 0
- Far idler rotation (degrees) — 0 → 0 → 0 → 1840 → 1840 → 1840 → 0
- Bridge pulley rotation (degrees) — 0 → 0 → 0 → 1440 → 1440 → 1440 → 0
- Bridge idler rotation (degrees) — 0 → 0 → 0 → 1440 → 1440 → 1440 → 0
- Ram pulley rotation (degrees) — 0 → -320 → 0 → 0 → -320 → 0 → 0
