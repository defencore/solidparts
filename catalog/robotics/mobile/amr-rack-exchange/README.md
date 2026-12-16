# Under-run rack pickup

A low-profile electric top lifter takes a returnable tray off two fixed ledges. Contact occurs halfway through the stroke.

Collect an 800 mm wide tray from a stationary rack using a MiR250. Lift the base above the ledges before driving out.

Mount the complete TML200 kit on the MiR250. Align two freestanding steel supports about the travel centreline and anchor them. Set the ledges 385 mm above the floor. The first 20 mm take up clearance, then the tray rises 20 mm. Use the cargo sensor before leaving the stand. The host robot, anchors, sensor wiring and internal lift linkage are omitted. The telescoping supports show travel only.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Lift range — 365–405 mm from floor
- Usable clearance — 20 mm above and below stand plane

## Installation

- Host — MiR250 · deck at 295 mm
- Lift pad — 655 × 495 mm
- Stand spacing — 736 mm centres, 660 mm clear at tray
- Tray bearing — 70 mm per side with the tray centred

## Mechanical bill of materials

- 1 × amr-tml200 (default) — Order the MiR250 version with integration hardware, controller and cargo detection.
- 2 × amr-rack-rail (default) — Order a pair of fixed stands or height-adjustable conveyor rails set to the same level. Anchor to the floor.
- 1 × amr-rack-tray (default) — Select a rigid tray rated for support both along the outer ledges and under the centre.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Lift with tray — Drive from 0 to 20 mm. Moves Exchange tray.
- Take up gap — Drive from 0 to 20 mm. Moves Lift panel, Presence sensor, Lift stem 1, Lift stem 2, Lift stem 3, Lift stem 4.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Lift with tray (mm) — 0 → 0 → 20 → 0 → 0
- Take up gap (mm) — 0 → 20 → 20 → 20 → 0
