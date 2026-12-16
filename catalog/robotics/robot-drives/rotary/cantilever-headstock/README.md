# Cantilever spindle positioner

One powered horizontal faceplate holds a short fixture with no tailstock in the robot approach path.

Present three faces of a small pump housing for robotic deflashing with access to the free end.

Fasten the nest at X = 0, extending into +X. Keep the center of mass close to the supported end. The shaft rotates +120°, crosses center to −120° and returns. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive Sun shaft one revolution to advance the carrier 90 degrees. The three satellite centers orbit at the carrier speed. Each satellite turns −270 degrees relative to the carrier. The example planetary set shows pitch cylinders with a small display clearance and timing holes. Gear teeth and earlier reduction stages are omitted. Hide Drive reducer, Drive motor, Drive stand, Drive bearing, Fixed annulus. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 5
- Operation — Three presentation angles
- Drive — Horizontal servo spindle

## Installation

- Axis height — 840 mm
- Support — Single end
- Reference face — X = 0 mm

## Mechanical bill of materials

- 1 × kp1-h500 (default) — Select the 840 mm load-center option and a fixture interface matching the delivered spindle.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive reducer, Drive motor, Drive stand, Drive bearing, Fixed annulus to see the drive.

- Cantilever axis — Follows Sun shaft × 0.25. Moves Drive flange, Planet carrier, Output quill, Planet 1 pin, Planet 2 pin, Planet 3 pin.
- Sun shaft — Drive from -480 to 480 deg. Moves Servo rotor, Input shaft, Sun wheel.
- Planet 1 spin — Follows Sun shaft × -0.75. Moves Planet 1.
- Planet 2 spin — Follows Sun shaft × -0.75. Moves Planet 2.
- Planet 3 spin — Follows Sun shaft × -0.75. Moves Planet 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Cantilever axis (degrees) — 0 → 120 → 120 → 0 → -120 → -120 → 0
- Sun shaft (degrees) — 0 → 480 → 480 → 0 → -480 → -480 → 0
- Planet 1 spin (degrees) — 0 → -360 → -360 → 0 → 360 → 360 → 0
- Planet 2 spin (degrees) — 0 → -360 → -360 → 0 → 360 → 360 → 0
- Planet 3 spin (degrees) — 0 → -360 → -360 → 0 → 360 → 360 → 0
