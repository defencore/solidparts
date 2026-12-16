# Headstock and tailstock rotator

A powered headstock and coaxial passive support carry opposite ends of a long fixture. The two flanges track together through the workpiece.

Rotate a 1,250 mm fixture carrying a tubular frame so a robot can dress both longitudinal seams.

Locate the fixture on the drive end and follow it with the tailstock. The animation assumes a rigid fixture between the faces. A bare passive end will not turn with the motor. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive Sun shaft one revolution to advance the carrier 90 degrees. The three satellite centers orbit at the carrier speed. Each satellite turns −270 degrees relative to the carrier. The example planetary set shows pitch cylinders with a small display clearance and timing holes. Gear teeth and earlier reduction stages are omitted. Hide Driven reducer, Driven motor, Driven stand, Driven bearing, Fixed annulus. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier. The example tube and seam stand in for the customer fixture. Supply the two end connections separately.

## Mechanical data

- Cycle steps — 6
- Moving axes — 5
- Operation — Half-turn between seams
- Output — One powered spindle and one follower

## Installation

- Face gap — 1,250 mm
- Axis height — 950 mm
- Fixture ends — X = ±625 mm

## Mechanical bill of materials

- 1 × irbp-l300 (default) — Specify the 1,250 mm installation with both uprights, the matched tailstock, drive and base beam.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Driven reducer, Driven motor, Driven stand, Driven bearing, Fixed annulus to see the drive.

- Fixture roll — Follows Sun shaft × 0.25. Moves Driven flange, Follower flange, Planet carrier, Output quill, Planet 1 pin, Planet 2 pin, Planet 3 pin, Sample fixture tube.
- Sun shaft — Drive from 0 to 720 deg. Moves Servo rotor, Input shaft, Sun wheel.
- Planet 1 spin — Follows Sun shaft × -0.75. Moves Planet 1.
- Planet 2 spin — Follows Sun shaft × -0.75. Moves Planet 2.
- Planet 3 spin — Follows Sun shaft × -0.75. Moves Planet 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Fixture roll (degrees) — 0 → 0 → 90 → 180 → 180 → 90 → 0
- Sun shaft (degrees) — 0 → 0 → 360 → 720 → 720 → 360 → 0
- Planet 1 spin (degrees) — 0 → 0 → -270 → -540 → -540 → -270 → 0
- Planet 2 spin (degrees) — 0 → 0 → -270 → -540 → -540 → -270 → 0
- Planet 3 spin (degrees) — 0 → 0 → -270 → -540 → -540 → -270 → 0
