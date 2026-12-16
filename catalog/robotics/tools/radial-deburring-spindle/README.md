# Compliant edge deburring spindle

A pneumatic spindle pivots inside a compliant body while the burr turns about its own moving centerline.

Follow a molded housing perimeter with a small cylindrical burr, allowing for variation in the flash line.

Use the rear dovetail mount with the BC50 adapter. Supply separate regulated air circuits for the motor and radial compliance. The example shows approximately 3 mm collet deflection in one plane over one slowed revolution. The internal centering ring and flutes are simplified. Check the actual tool projection and spindle limits.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Wrist adapter — ATI 9005-50-6080
- Spindle — 340 W air motor
- Rear face to collet — 226.4 mm
- Illustrated tilt — ±0.79°

## Installation

- Mount — ISO 9409-1-50-4-M6
- Collet — 1/4 inch
- Motor hose — 10 mm OD
- Compliance hose — 4 mm OD

## Mechanical bill of materials

- 1 × rc340-deburr (default) — Order the air spindle with its standard 1/4 inch collet.
- 1 × rc340-adapter (default) — Use the adapter kit with its supplied alignment hardware. Dovetail form is represented by its mounting envelope.
- 1 × cylindrical-rotary-burr (default) — Choose the cut and speed rating for the material and motor. Adjust the tip position for the actual stickout.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Body to see the drive.

- Radial compliance — Drive from -0.79 to 0.79 deg. Moves Air motor, Spindle barrel, Transition.
- Burr spindle — Drive from 0 to 360 deg. Moves Rotor, Collet, Shank, Burr.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Radial compliance (degrees) — 0 → 0.79 → 0 → -0.79 → 0
- Burr spindle (degrees) — 0 → 90 → 180 → 270 → 360
