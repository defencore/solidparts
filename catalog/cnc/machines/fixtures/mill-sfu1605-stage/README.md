# 16×5 ball screw feed table

A direct-drive stepper turns a TBI 16×5 screw. Four HIWIN carriages carry the removable saddle.

Use as an X or Y stage for a small fixture. The support pair and nut carrier are shared with the bridge mills.

The SFNU01605-4 nut travels 5 mm per turn. Positive feed moves the carriage toward the motor. The fixed DF pair takes axial load. The BF-12 allows thermal expansion along X. Balls orbit with each cage at its nominal rolling speed. Individual ball spin and the helical screw race are omitted. Verify preload, lubrication and end stops before commissioning.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Lead — 5 mm per turn
- Stroke — ±110 mm
- Rail spacing — 120 mm
- Saddle — 180 × 170 mm at Z92

## Installation

- Base — 520 × 200 mm, 4 × Ø9 on 470 × 170 mm
- Workholding — 8 × M6 on a 50 mm grid, 14 mm deep
- Guide stack — Rail seats at Z44, carriage faces at Z74
- Motor — 23HS32-4004S, MH2530-8-10 jaw coupling
- Lubrication — Ø12 through saddle above the M6 nut port. Remove tooling to reach the service point.

## Assembly sequence

1. Face the guide lands together. Seat the master rail and align the other at 120 mm centers.
2. Fit two carriages per rail with the shipping retainers. Bolt the saddle loosely to the four blocks.
3. Align the ball nut carrier, fixed and floating ends. Check the complete stroke before tightening.
4. Fit the jaw coupling with the motor on the positive end. Check the 6 mm shaft gap and set stops within ±110 mm.

## Mechanical bill of materials

- 2 × HIWIN HGR20R4000H (5-001922), cut to 420 mm, E1/E2 30 mm (default) — Specify two cut rails with centered hole pattern.
- 4 × HIWIN HGH20CAZAH (5-001634) (default) — Use a matched pair of high-accuracy blocks on each rail.
- 6 × socket-head-cap (m6-40) — Seat each BK-12 with four screws and each BF-12 with two. Use the 46 mm foot spacing.
- 24 × socket-head-cap (m5-20) — Six through each ball nut flange and four through the moving plate into its carrier. Leave 12 mm plate grip. Use seven screws per rail with 11 mm engagement in the bed.
- 4 × socket-head-cap (m5-12) — Secure each stepper to its tapped plate with four screws.
- 2 × socket-head-cap (m5-25) — Secure each motor plate from the underside, leaving 14 mm grip.
- 1 × fixture-cnc-sfu1605 (default) — Table feed. Specify 430 mm end to end including both journals. Order a matched rolled screw and nut with BK-12 and BF-12 end machining. The model uses the major diameter in place of the helical race.
- 1 × STEPPERONLINE 23HS32-4004S (s57p3-82-47p14-38p1-1p6-4p8-5p2-8-21-15-0p5-0) — Direct drive. Use a matched driver per axis. Provide separate fall protection on a vertical axis.
- 1 × TBI MOTION BK-12 (default) — Buy as a matched unit including the opposed bearing pair, collars, seals and M12×1 locknut.
- 1 × TBI MOTION BF-12 (default) — Includes one 6000ZZ and the C10 shaft ring. Keep the outer ring axially free in the support.
- 1 × STEPPERONLINE MH2530-8-10 (default) — Use the 10 mm hub on the screw, 8 mm on the motor. Leave 6 mm between shaft tips. The model shows the installed envelope.
- 1 × mill-nut-seat (default) — Bore Ø28.05 at 27 mm below the top datum. Tap six flange holes and four M5 saddle holes.
- 1 × mill-motor-seat (default) — Bore Ø38.3 through for the register. Tap the flange pattern and both M5 mounting holes from the bottom face.
- 1 × fixture-cnc-stage-bed (default) — Mill the 76 mm center pocket down to Z22 and relieve the motor end to Z16.
- 1 × fixture-cnc-stage-saddle (default) — Counterbore the sixteen block bolts to 7 mm and four nut carrier bolts to 6 mm.
- 4 × socket-head-cap (m8-35) — Clamp the base through the four outer feet. Counterbore each foot to leave 20 mm grip.
- 16 × socket-head-cap (m5-16) — Four per HGH20CA carriage with 5 mm engagement.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Saddle, Table 7001 DF 1 outer race, Table 7001 DF 2 outer race, Table BK12 housing, Table BK rear seal, Table BK front seal, Table 6000 ZZ outer race, Table 6000 ZZ shield A, Table 6000 ZZ shield B, Table BF12 housing, Table Nut carrier to see the drive.

- Ball screw input — Drive from -7920 to 7920 deg. Moves Table Rolled screw, Table Index, Table 7001 DF 1 inner race, Table 7001 DF 2 inner race, Table BK inner collar, Table BK outer collar, Table M12 fine locknut, Table 6000 ZZ inner race, Table C10 retaining ring, Table Screw coupling hub, Table Jaw insert, Table Motor coupling hub, Table Stepper shaft.
- Table feed — Follows Ball screw input × 0.013888889. Moves Saddle, Front west carriage, Front west carriage A, Front west carriage B, Front east carriage, Front east carriage A, Front east carriage B, Rear west carriage, Rear west carriage A, Rear west carriage B, Rear east carriage, Rear east carriage A, Rear east carriage B, Table SFNU01605-4, Table Nut carrier.
- Table BK12 cage orbit — Follows Ball screw input × 0.41339746. Moves Table 7001 DF 1 cage, Table 7001 DF 1 ball 1, Table 7001 DF 1 ball 2, Table 7001 DF 1 ball 3, Table 7001 DF 1 ball 4, Table 7001 DF 1 ball 5, Table 7001 DF 1 ball 6, Table 7001 DF 1 ball 7, Table 7001 DF 1 ball 8, Table 7001 DF 1 ball 9, Table 7001 DF 1 ball 10, Table 7001 DF 1 ball 11, Table 7001 DF 2 cage, Table 7001 DF 2 ball 1, Table 7001 DF 2 ball 2, Table 7001 DF 2 ball 3, Table 7001 DF 2 ball 4, Table 7001 DF 2 ball 5, Table 7001 DF 2 ball 6, Table 7001 DF 2 ball 7, Table 7001 DF 2 ball 8, Table 7001 DF 2 ball 9, Table 7001 DF 2 ball 10, Table 7001 DF 2 ball 11.
- Table BF12 cage orbit — Follows Ball screw input × 0.36772222. Moves Table 6000 ZZ cage, Table 6000 ZZ ball 1, Table 6000 ZZ ball 2, Table 6000 ZZ ball 3, Table 6000 ZZ ball 4, Table 6000 ZZ ball 5, Table 6000 ZZ ball 6, Table 6000 ZZ ball 7.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Ball screw input (degrees) — 0 → 7920 → 0 → -7920 → 0
- Table feed (mm) — 0 → 110 → 0 → -110 → 0
- Table BK12 cage orbit (degrees) — 0 → 3274.11 → 0 → -3274.11 → 0
- Table BF12 cage orbit (degrees) — 0 → 2912.36 → 0 → -2912.36 → 0
