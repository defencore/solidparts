# Miniature XY probe table

Two compact motorized stages stack directly on a 20 mm mounting grid. The axes carry a small test nest under a stationary probe.

Move a six-position sensor strip beneath a fixed optical probe. The 18 mm pitch by 12 mm pattern fits inside both 50.8 mm strokes.

Attach the lower stage to an M3 grid and fit the second stage across its carriage with the supplied low-profile hardware. Align the upper stage to a square before tightening. Support moving cables off the sensing area. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Programmed path — 36 × 12 mm zigzag, six measurement sites
- X per input turn — 0.6096 mm
- Y per input turn — 0.6096 mm

## Installation

- Base fixing — Low-profile M3, 20 × 20 mm
- Output interface — M3 on 10 mm pitch

## Mechanical bill of materials

- 2 × stage-x-lsm050a (default) — Use one unit on the base and the other across the first carriage. Retain both removable plates.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide X Table, X Runner 1, X Runner 2, Y Table, Y Runner 1, Y Runner 2 to see the drive.

- Probe pitch — Follows X screw input × 0.0016933333. Moves X Table, X Feed block, Y Base, Y Runner 1, Y Runner 2, Y Stop, Y Control, Y Knob.
- Probe row — Follows Y screw input × 0.0016933333. Moves Y Table, Y Feed block.
- X screw input — Drive from 0 to 21259.84 deg. Moves X Leadscrew, X Rotation mark.
- Y screw input — Drive from 0 to 7086.614 deg. Moves Y Leadscrew, Y Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Probe pitch (mm) — 0 → 18 → 36 → 36 → 18 → 0 → 0
- Probe row (mm) — 0 → 0 → 0 → 12 → 12 → 12 → 0
- X screw input (degrees) — 0 → 10629.9 → 21259.8 → 21259.8 → 10629.9 → 0 → 0
- Y screw input (degrees) — 0 → 0 → 0 → 7086.61 → 7086.61 → 7086.61 → 0
