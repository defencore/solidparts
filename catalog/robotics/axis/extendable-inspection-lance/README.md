# Cantilever inspection lance

A fixed drive cartridge advances a slender profile through a narrow opening. Both the tip and the rear overhang translate.

Insert an inspection camera into a deep tote from a service opening. Route its lead along the moving beam and provide a return loop.

Bolt the fixed head to a vertical support with room for the retracted profile. Use the LC40C kit with the external stepper controller. Fit the sensor, measure the cantilever deflection and set both approach limits before imaging. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Programmed path — 220 mm insertion plus 50 mm close approach
- Ram per input turn — 90 mm

## Installation

- Base fixing — M4 on 25 mm grid
- Output interface — M4 end pad at 25 mm pitch

## Mechanical bill of materials

- 1 × lc40c-access (default) — Order the 300 mm unit with matching external-controller motor kit, coupling and limit switch. Supply power and a compatible controller.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Ram Fixed head to see the drive.

- Lance extension — Follows Ram pulley rotation × 0.25. Moves Ram Moving profile, Ram Rack belt, Ram End flange.
- Ram pulley rotation — Drive from -1080 to 0 deg. Moves Ram Pulley axle, Ram Pulley, Ram Pulley hub, Ram Pulley index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Lance extension (mm) — 0 → -220 → -270 → -220 → 0
- Ram pulley rotation (degrees) — 0 → -880 → -1080 → -880 → 0
