# XYZ screw pick-and-place gantry

Two encoder-equipped X drives carry a transverse screw axis and a short vertical pick slide.

Transfer IC trays between nests separated by 240 mm in X and 180 mm in Y. Mount a pickup head outboard of the Y bridge.

Order the LSQ gantry components with matched AP200 plates. Square both X screws on coplanar risers. Use the X-MCC4-KX15B controller kit, three MC10T3 leads and one MC10T3L300. Attach the short stage via AB151. Slave and reference both X drives together before traversing. Plate outlines and motor tails are simplified. Set the final riser spacing using the supplied plates. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 7
- Programmed path — 240 × 180 mm transfer with 32 mm Z approach
- Near per input turn — 6.35 mm
- Far per input turn — 6.35 mm
- Bridge per input turn — 6.35 mm
- Lift per input turn — 1.27 mm

## Installation

- Base fixing — M6 at 25 × 50 mm per rail
- Output interface — M6 × 1 on 12.5 mm pitch, 6.3 mm deep

## Mechanical bill of materials

- 3 × stage-lsq300b-e01t3a (default) — Install two as the paired X drives and the third across their carriages.
- 1 × ap200-pair (default) — Use the supplied fasteners. Keep home and away plates on their respective ends.
- 1 × ab151-angle (default) — Mount the short axis to the outside face. Hardware included.
- 1 × stage-lsq075a-e01t3a (default) — Fit the 75 mm fine-pitch slide with the motor up. Reserve room below the saddle.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Near Saddle, Near Way 1, Near Way 2, Far Saddle, Far Way 1, Far Way 2, Bridge Saddle, Bridge Way 1, Bridge Way 2, Lift Saddle, Lift Way 1, Lift Way 2 to see the drive.

- Paired X screws — Follows Near screw input × 0.017638889. Moves Near Nut, Near Saddle, Near adapter, Far Nut, Far Saddle, Far adapter, Bridge Bed, Bridge Way 1, Bridge Way 2, Bridge Stop, Bridge Bearing, Bridge Motor.
- Bridge traverse — Follows Bridge screw input × 0.017638889. Moves Bridge Nut, Bridge Saddle, Bracket foot, Bracket back, Lift Bed, Lift Way 1, Lift Way 2, Lift Stop, Lift Bearing, Lift Motor.
- Near screw input — Drive from 0 to 13606.3 deg. Moves Near Leadscrew, Near Rotation mark.
- Far screw input — Follows Near screw input × 1. Moves Far Leadscrew, Far Rotation mark.
- Bridge screw input — Drive from 0 to 10204.72 deg. Moves Bridge Leadscrew, Bridge Rotation mark.
- Pick slide — Follows Lift screw input × 0.0035277778. Moves Lift Nut, Lift Saddle.
- Lift screw input — Drive from -9070.866 to 0 deg. Moves Lift Leadscrew, Lift Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Paired X screws (mm) — 0 → 0 → 0 → 240 → 240 → 240 → 0
- Bridge traverse (mm) — 0 → 0 → 0 → 180 → 180 → 180 → 0
- Near screw input (degrees) — 0 → 0 → 0 → 13606.3 → 13606.3 → 13606.3 → 0
- Far screw input (degrees) — 0 → 0 → 0 → 13606.3 → 13606.3 → 13606.3 → 0
- Bridge screw input (degrees) — 0 → 0 → 0 → 10204.7 → 10204.7 → 10204.7 → 0
- Pick slide (mm) — 0 → -32 → 0 → 0 → -32 → 0 → 0
- Lift screw input (degrees) — 0 → -9070.87 → 0 → 0 → -9070.87 → 0 → 0
