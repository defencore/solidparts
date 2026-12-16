# XYZ dispensing robot

Two stacked horizontal screw slides carry an upright fine-pitch Z axis with a lateral tool face.

Lay four straight adhesive beads around a 90 × 60 mm electronics cover. A side-mounted dispense valve must overhang the stationary nest.

Square the Y base to X with the assembly square and attach Z upright via the end block. Use a coordinated controller for uninterrupted beads or stop flow at each corner. Calibrate the tip offset and retract before returning. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 6
- Programmed path — 90 × 60 mm bead with 18 mm Z clearance
- Cross slide per input turn — 6.35 mm
- Long slide per input turn — 6.35 mm
- Vertical per input turn — 1.27 mm

## Installation

- Base fixing — M6 at 25 × 50 mm
- Output interface — M6 × 1 on 12.5 mm pitch, 6.3 mm deep

## Mechanical bill of materials

- 2 × stage-x-lsq150b (default) — Fit two screw axes at right angles. Keep the moving X table near center while tightening the upper stage.
- 4 × socket-head-cap (m6-12) — Join the Y base to the X carriage on 25 × 50 mm centers. Allow for the 7.5 mm base thickness and check engagement.
- 1 × stage-x-lsq075a (default) — Seat the far end on the supporting carriage. Use the internal end access and factory fixing set. Check tool overhang.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross slide Saddle, Cross slide Way 1, Cross slide Way 2, Long slide Saddle, Long slide Way 1, Long slide Way 2, Vertical Saddle, Vertical Way 1, Vertical Way 2 to see the drive.

- Long bead — Follows Cross slide screw input × 0.017638889. Moves Cross slide Nut, Cross slide Saddle, Long slide Bed, Long slide Way 1, Long slide Way 2, Long slide Stop, Long slide Bearing, Long slide Motor, Long slide Dial.
- Short bead — Follows Long slide screw input × 0.017638889. Moves Long slide Nut, Long slide Saddle, Vertical Bed, Vertical Way 1, Vertical Way 2, Vertical Stop, Vertical Bearing, Vertical Motor, Vertical Dial.
- Nozzle lift — Follows Vertical screw input × 0.0035277778. Moves Vertical Nut, Vertical Saddle.
- Cross slide screw input — Drive from 0 to 5102.362 deg. Moves Cross slide Leadscrew, Cross slide Rotation mark.
- Long slide screw input — Drive from 0 to 3401.575 deg. Moves Long slide Leadscrew, Long slide Rotation mark.
- Vertical screw input — Drive from -5102.362 to 0 deg. Moves Vertical Leadscrew, Vertical Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Long bead (mm) — 0 → 0 → 90 → 90 → 0 → 0 → 0
- Short bead (mm) — 0 → 0 → 0 → 60 → 60 → 0 → 0
- Nozzle lift (mm) — 0 → -18 → -18 → -18 → -18 → -18 → 0
- Cross slide screw input (degrees) — 0 → 0 → 5102.36 → 5102.36 → 0 → 0 → 0
- Long slide screw input (degrees) — 0 → 0 → 0 → 3401.57 → 3401.57 → 0 → 0
- Vertical screw input (degrees) — 0 → -5102.36 → -5102.36 → -5102.36 → -5102.36 → -5102.36 → 0
