# Twin-screw inspection bridge

Three encoder-equipped screw drives raster a camera above stationary parts. The two X carriages share a single commanded displacement.

Inspect two rows of solder joints with a line-scan head. Keep the board fixture fixed below the bridge.

Order the LSQ gantry components with matched AP200 plates. Square both X screws on coplanar risers. Use the X-MCC3-KX15B controller kit with three MC10T3 leads. Slave and reference both X drives together before traversing. Plate outlines and motor tails are simplified. Set the final riser spacing using the supplied plates. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 5
- Moving axes — 5
- Programmed path — 250 mm lines at 40 mm pitch
- Near per input turn — 6.35 mm
- Far per input turn — 6.35 mm
- Bridge per input turn — 6.35 mm

## Installation

- Base fixing — M6 at 25 × 50 mm per rail
- Output interface — M6 × 1 on 12.5 mm pitch, 6.3 mm deep

## Mechanical bill of materials

- 3 × stage-lsq300b-e01t3a (default) — Install two as the paired X drives and the third across their carriages.
- 1 × ap200-pair (default) — Use the supplied fasteners. Keep home and away plates on their respective ends.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Near Saddle, Near Way 1, Near Way 2, Far Saddle, Far Way 1, Far Way 2, Bridge Saddle, Bridge Way 1, Bridge Way 2 to see the drive.

- Paired X screws — Follows Near screw input × 0.017638889. Moves Near Nut, Near Saddle, Near adapter, Far Nut, Far Saddle, Far adapter, Bridge Bed, Bridge Way 1, Bridge Way 2, Bridge Stop, Bridge Bearing, Bridge Motor.
- Bridge traverse — Follows Bridge screw input × 0.017638889. Moves Bridge Nut, Bridge Saddle.
- Near screw input — Drive from -7086.614 to 7086.614 deg. Moves Near Leadscrew, Near Rotation mark.
- Far screw input — Follows Near screw input × 1. Moves Far Leadscrew, Far Rotation mark.
- Bridge screw input — Drive from -1133.858 to 1133.858 deg. Moves Bridge Leadscrew, Bridge Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Paired X screws (mm) — 0 → -125 → 125 → 125 → -125 → 0
- Bridge traverse (mm) — 0 → -20 → -20 → 20 → 20 → 0
- Near screw input (degrees) — 0 → -7086.61 → 7086.61 → 7086.61 → -7086.61 → 0
- Far screw input (degrees) — 0 → -7086.61 → 7086.61 → 7086.61 → -7086.61 → 0
- Bridge screw input (degrees) — 0 → -1133.86 → -1133.86 → 1133.86 → 1133.86 → 0
