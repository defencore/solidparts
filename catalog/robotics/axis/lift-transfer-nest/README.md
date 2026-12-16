# Lift-and-transfer shuttle

An enclosed vertical lift keeps the upper nest horizontal as a screw shuttle moves between stations.

Raise a machined part off a conveyor pallet, carry it to an adjacent gauge and lower it onto the gauge supports.

Bolt the lift to the X carriage with the motor perpendicular to the rail. Restrict X to the modeled central window. Set the deck below both handoff levels before referencing the slide. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Programmed path — 180 mm transfer and 30 mm pickup
- Cross slide per input turn — 6.35 mm
- Lift per input turn — 1.2192 mm

## Installation

- Base fixing — M6 at 25 × 50 mm
- Output interface — 80 × 80 mm platform, M6 holes on 25 mm pitch

## Mechanical bill of materials

- 1 × stage-x-lsq300b (default) — Reference the stage on a flat bed. Place the drive end clear of the transfer window.
- 1 × stage-x-vsr40a (default) — Mount the complete lift by its lower plate. Include the supplied mounting set. Leave the rear motor and adjuster clear.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross slide Saddle, Cross slide Way 1, Cross slide Way 2, Lift housing, Guided riser to see the drive.

- Pallet transfer — Follows Cross slide screw input × 0.017638889. Moves Cross slide Nut, Cross slide Saddle, Lift plinth, Lift housing, Vertical drive, Lift handwheel.
- Cross slide screw input — Drive from 0 to 10204.72 deg. Moves Cross slide Leadscrew, Cross slide Rotation mark.
- Nest clearance — Follows Lift screw input × 0.0033866667. Moves Guided riser, Lift Nut, Lift deck.
- Lift screw input — Drive from 0 to 8858.268 deg. Moves Lift Leadscrew, Lift Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pallet transfer (mm) — 0 → 0 → 180 → 180 → 0
- Cross slide screw input (degrees) — 0 → 0 → 10204.7 → 10204.7 → 0
- Nest clearance (mm) — 0 → 30 → 30 → 0 → 0
- Lift screw input (degrees) — 0 → 8858.27 → 8858.27 → 0 → 0
