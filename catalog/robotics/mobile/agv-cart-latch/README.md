# Retractable cart coupling pin

An electric micro-actuator lowers a guided pin through a drawbar eye. The two cheeks carry side load while the rod moves the pin axially.

Engage a light parts cart at a fixed-height docking point behind a small indoor towing robot.

Machine both guide bores in one setup. Install the actuator between the upper ears and connect its rod eye to the forked pin using the transverse screws. Stop with the drawbar centred before extending. Remove drawbar tension before retracting. The cart supplies the approach motion. Hide the geared actuator and rod guide to inspect the screw and travelling nut through the sectioned ram. Each turn of the actuator screw lowers the pin 2 mm in this example. The cutaway, internal screw lead and nut clearance illustrate the mechanism. They are not supplier dimensions. Add independent engaged and released sensing, positive retention and a suitable controller. Validate the hitch loads before towing.

## Mechanical data

- Cycle steps — 5
- Moving axes — 3
- Pin travel — 30 mm
- Example lead — 2 mm/rev · 15 turns
- Entry clearance — 3 mm above and below eye
- Lower engagement — 12 mm

## Installation

- Chassis — 4 × Ø6.6 on 34 × 88 mm
- Eye height — 25 mm above bracket bottom
- Eye centre — 35 mm from mounting face

## Mechanical bill of materials

- 1 × amr-l12 (default) — Select the rod eye. Align the rear and front eyes on the guide centreline.
- 1 × amr-coupling-blank (default) — Machine the cheeks, actuator lugs and four mounting holes. Match the eye width to the supplied actuator.
- 1 × amr-coupler-pin (default) — Slot the upper 14 mm to 9.6 mm and cross-drill Ø4.5 at 7 mm below the top. Deburr the guide end.
- 1 × amr-draw-eye (default) — Machine the Ø40 head, Ø20 eye and 30 mm wide tongue. Fit the tongue to the cart at the specified height.
- 1 × socket-head-cap (m4-25) — Rod eye pivot through the forked pin.
- 1 × socket-head-cap (m4-30) — Rear actuator pivot through the two ears.
- 2 × nylon-lock-nut (m4) — Retain the two pivots with running clearance.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Geared actuator, Rod guide to see the drive.

- Actuator screw — Drive from 0 to 5400 deg. Moves Output drum, Actuator screw.
- Latch stroke — Follows Actuator screw × -0.0055555556. Moves Locking pin, Ram, Travel nut, Front eye, Pivot screw 1, Pivot nut 1.
- Cart approach — Drive from 0 to 82 mm. Moves Drawbar.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Actuator screw (degrees) — 0 → 0 → 5400 → 5400 → 0 → 0
- Latch stroke (mm) — 0 → 0 → -30 → -30 → 0 → 0
- Cart approach (mm) — 0 → 82 → 82 → 82 → 82 → 0
