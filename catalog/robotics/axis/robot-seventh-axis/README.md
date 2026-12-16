# Seventh axis for a lightweight arm

An encoder-equipped belt moves a pair of bearing carriages and a common adapter along the front of two workstations.

Relocate a small inspection arm between fixtures 1.2 m apart. Move the arm to a folded travel pose before transferring.

Support the extrusion continuously and leave clearance beneath the side motor. Set the carriage centers to 150 mm with the plate loose. Tighten only after a full hand traverse. Use the integrated drive for indexed stops, and verify arm overturning moments at maximum reach before use. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 3
- Moving axes — 3
- Programmed path — 1,200 mm between stations with a midway stop
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Track per input turn — 90 mm

## Installation

- Base fixing — 40 mm extrusion with 8 mm T-slots
- Output interface — 4 × M6 on a 50 mm square

## Mechanical bill of materials

- 1 × lc40b-long-track (default) — Specify two carriages and the X-NMS23 motor kit. The common plate fixes the usable carriage spacing.
- 1 × lc40-carrier-blank (default) — Machine the blank as shown. Drill Ø4.5 at X ±50 and ±100, Y ±12.5 mm. Counterbore Ø8 by 4.5 mm from the top. Tap four M6 through holes at X and Y ±25 mm. Coordinates refer to the plate center.
- 8 × socket-head-cap (m4-10) — Fasten the adapter through the eight counterbores. Nominal thread engagement is 4.5 mm.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Track Channel, Track Drive housing, Track Return housing to see the drive.

- Arm translation — Follows Track pulley rotation × 0.25. Moves Track Carriage 1, Track Belt clamp 1, Track Carriage 2, Track Belt clamp 2, Arm base.
- Track pulley rotation — Drive from -2400 to 2400 deg. Moves Track Pulley axle, Track Pulley, Track Pulley hub, Track Pulley index.
- Track idler rotation — Follows Track pulley rotation × 1. Moves Track Idler axle, Track Idler, Track Idler hub, Track Idler index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Arm translation (mm) — 0 → -600 → 600 → 0
- Track pulley rotation (degrees) — 0 → -2400 → 2400 → 0
- Track idler rotation (degrees) — 0 → -2400 → 2400 → 0
