# Cycloidal joint · 11∶1

A NEMA 17 drives an eccentric bearing. An eleven-lobe disc orbits against twelve steel pins and turns a four-pin output carrier in reverse.

Build a bench prototype of a low-speed camera pan joint or an encoder test axis. The single disc is unbalanced. Add an external support for cantilever loads.

Machine the five custom parts from their separate files. Bolt the motor to the rear plate, press the fixed pins in 5 mm and seat the D-bore eccentric on the flat. Fit the 6000 in the disc and slide it over the eccentric. Seat the four carrier pins 6.4 mm into the rear of the flange. Fit the 6808 into the bridge and install the carrier, registering its pins in the Ø8.2 windows. Use a suitable retaining fit or bearing retainer for the axial seats. Close on four spacers. The narrow tap bores are nominal thread envelopes. Verify fits, axial retention and backlash on samples. Turn the unpowered shaft through eleven revolutions before attaching tooling. Supply a stepper driver and a rigid base. Bearing races are shown without balls.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Drive — NEMA 17 · Ø5 D shaft
- Input / output — −11∶1
- Output per turn — −32.727°
- Eccentricity — 1.5 mm
- Disc — 11 lobes · 352 profile vertices
- Pin circle — 12 × Ø6 on Ø72
- Minimum nominal pin clearance — 0.082 mm
- Carrier — 4 × Ø5 on Ø44, Ø8.2 windows

## Installation

- Rear plate — 4 × Ø4.5 through on Ø88, 45° clocking
- Motor — 4 × M3 on 31 mm square · Ø22.2 pilot
- Tool face — 4 × M4 on Ø28 mm, 45° clocking, 7 mm depth
- Axial passage — Ø12 through flange, motor shaft behind
- Bearings — 6000 input · 6808 output

## Mechanical bill of materials

- 1 × nema17-stepper (s42p3-40-31-22-2-4p5-5-24-15-0p5-0) — Select the 40 mm body with a 24 mm projecting shaft and 15 mm long flat.
- 4 × socket-head-cap (m3-10) — Motor screws in Ø6 counterbores, 4 mm engagement.
- 12 × dowel-pin (d6-20) — Stationary ring pins. Use a lubricated running surface.
- 1 × ball-bearing (6000) — Fit between the eccentric and disc. Seat both races at Z12 to Z20.
- 4 × dowel-pin (d5-18) — Press into the rear face on the 44 mm pitch circle.
- 1 × thin-section-bearing (6808) — Retain both races in the front bridge and carrier journal.
- 4 × round-spacer (m4-20) — Separate the bridge from the rear plate at four points.
- 4 × socket-head-cap (m4-30) — Fit in recessed seats on the front bridge, 6 mm nominal engagement.
- 1 × cycloid-back (default) — Tap the four cardinal outer holes M4. The diagonal holes secure the joint to its host.
- 1 × cycloid-cam (default) — Wire-cut the D bore 1.5 mm off center. Set the flat 2.01 mm from the motor center.
- 1 × cycloid-disc (default) — Machine the profile about the Ø26 bore. Offset the cutter to the outside and finish the bearing seat to suit the purchased race.
- 1 × cycloid-carrier (default) — Turn the Ø40 journal concentric to the hub. Tap the four front holes M4.
- 1 × cycloid-bridge (default) — Bore the central Ø52 seat to the actual bearing fit.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Front bridge, Output carrier, Output inner race, Output outer race to see the drive.

- Motor shaft — Drive from 0 to 360 deg. Moves Shaft, Eccentric, Cam inner race.
- Relative cycloid rotation — Follows Motor shaft × -1.0909091. Moves Cam outer race, Cycloidal disc.
- Tool rotation — Follows Motor shaft × -0.090909091. Moves Output carrier, Output pin 1, Output pin 2, Output pin 3, Output pin 4, Output inner race.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Motor shaft (degrees) — 0 → 90 → 180 → 270 → 360
- Relative cycloid rotation (degrees) — 0 → -98.1818 → -196.364 → -294.545 → -392.727
- Tool rotation (degrees) — 0 → -8.18182 → -16.3636 → -24.5455 → -32.7273
