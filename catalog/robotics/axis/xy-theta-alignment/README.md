# XYθ fiducial alignment table

A through-bore worm table turns above two orthogonal screw stages. The nest can translate and rotate under a fixed camera.

Register a small printed circuit carrier to two fiducials before a separate robot places a connector.

Square the two lower stages. Mount the rotary unit on the Y carriage with its motor across the rail. Check the restricted travel window before homing. Calibrate the camera-to-center offset using two fiducials. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 5
- Moving axes — 6
- Programmed path — 30 mm X, 24 mm Y and 12° angular correction
- Cross slide per input turn — 6.35 mm
- Long slide per input turn — 6.35 mm
- Table per input turn — 3 degrees

## Installation

- Base fixing — M6 at 25 × 50 mm
- Output interface — 4 × M4 on 25 mm square, Ø60 mm rotary table

## Mechanical bill of materials

- 2 × stage-x-lsq150b (default) — Fit two screw axes at right angles. Keep the moving X table near center while tightening the upper stage.
- 4 × socket-head-cap (m6-12) — Join the Y base to the X carriage on 25 × 50 mm centers. Allow for the 7.5 mm base thickness and check engagement.
- 1 × stage-x-rsw60a (default) — Install the indexer using the factory fixing set. Keep its motor transverse to the supporting slide. Route cables off the fixed housing.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross slide Saddle, Cross slide Way 1, Cross slide Way 2, Long slide Saddle, Long slide Way 1, Long slide Way 2, Worm base to see the drive.

- Registration X — Follows Cross slide screw input × 0.017638889. Moves Cross slide Nut, Cross slide Saddle, Long slide Bed, Long slide Way 1, Long slide Way 2, Long slide Stop, Long slide Bearing, Long slide Motor, Long slide Dial.
- Registration Y — Follows Long slide screw input × 0.017638889. Moves Long slide Nut, Long slide Saddle, Worm base, Worm motor, Angle knob.
- Cross slide screw input — Drive from 0 to 1700.787 deg. Moves Cross slide Leadscrew, Cross slide Rotation mark.
- Long slide screw input — Drive from -1360.63 to 0 deg. Moves Long slide Leadscrew, Long slide Rotation mark.
- Rotary registration — Follows Table worm input × 0.0083333333. Moves Worm wheel, Index rim.
- Table worm input — Drive from -1440 to 0 deg. Moves Table Worm shaft, Table Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Registration X (mm) — 0 → 30 → 30 → 26 → 30 → 0
- Registration Y (mm) — 0 → -24 → -24 → -20 → -24 → 0
- Cross slide screw input (degrees) — 0 → 1700.79 → 1700.79 → 1474.02 → 1700.79 → 0
- Long slide screw input (degrees) — 0 → -1360.63 → -1360.63 → -1133.86 → -1360.63 → 0
- Rotary registration (degrees) — 0 → 0 → -12 → -12 → 0 → 0
- Table worm input (degrees) — 0 → 0 → -1440 → -1440 → 0 → 0
