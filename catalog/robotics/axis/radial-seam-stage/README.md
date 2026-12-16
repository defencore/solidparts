# Radial seam inspection positioner

A screw traverse selects an inspection radius while a worm table turns a circular workpiece under a stationary probe.

Inspect two concentric sealing tracks on a valve cover. Center the cover on a jig fixed to the rotating face.

Aim the worm motor across the slide. Dial in the center and run one revolution at each radius. Shift only when the probe is clear. Restrict use to the central X window. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Programmed path — Two revolutions, radial step 18 mm
- Cross slide per input turn — 6.35 mm
- Table per input turn — 3 degrees

## Installation

- Base fixing — M6 at 25 × 50 mm
- Output interface — 4 × M4 on 25 mm square, Ø60 mm rotary table

## Mechanical bill of materials

- 1 × stage-x-lsq150b (default) — Reference the stage on a flat bed. Place the drive end clear of the transfer window.
- 1 × stage-x-rsw60a (default) — Install the indexer using the factory fixing set. Keep its motor transverse to the supporting slide. Route cables off the fixed housing.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross slide Saddle, Cross slide Way 1, Cross slide Way 2, Worm base to see the drive.

- Seam radius — Follows Cross slide screw input × 0.017638889. Moves Cross slide Nut, Cross slide Saddle, Worm base, Worm motor, Angle knob.
- Cross slide screw input — Drive from 0 to 1020.472 deg. Moves Cross slide Leadscrew, Cross slide Rotation mark.
- Rotary registration — Follows Table worm input × 0.0083333333. Moves Worm wheel, Index rim.
- Table worm input — Drive from 0 to 43200 deg. Moves Table Worm shaft, Table Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Seam radius (mm) — 0 → 0 → 18 → 18 → 0
- Cross slide screw input (degrees) — 0 → 0 → 1020.47 → 1020.47 → 0
- Rotary registration (degrees) — 0 → 360 → 360 → 0 → 0
- Table worm input (degrees) — 0 → 43200 → 43200 → 0 → 0
