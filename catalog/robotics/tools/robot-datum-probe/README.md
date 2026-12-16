# Touch-trigger datum probe

A hinged ruby stylus deflects on a bore wall and reseats between touches.

Locate a cast housing in a machine-tending fixture before loading. Opposed X touches establish the bore center.

Fit the matched probe-ready shank, M4 stylus and radio interface. Calibrate the ball center after installation. Deflection is exaggerated for visibility. The hinge and shank are layout references. The actual trigger and deceleration distances must be measured.

## Mechanical data

- Cycle steps — 4
- Moving axes — 1
- Body — Ø63 × 76 mm
- Ball — Ø6 mm
- Stylus length — 50 mm
- Indicated deflection — ±6°

## Installation

- Rear — Probe-ready shank, select for spindle
- Stylus thread — M4
- Nominal tip center — Z = 126 mm

## Mechanical bill of materials

- 1 × rmp60-probe (default) — Fit the compatible radio receiver and system-specific shank separately. Confirm the rear attachment with the supplier.
- 1 × m4-ruby-50 (default) — Choose a probe-compatible straight stylus. Length is measured to the ball center.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Sensor housing, Front bezel, Nose, Boot to see the drive.

- Stylus deflection — Drive from -6 to 6 deg. Moves Trigger seat, Thread, Stylet base, Ceramic, Ruby.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Stylus deflection (degrees) — 0 → -6 → 0 → 6 → 0
