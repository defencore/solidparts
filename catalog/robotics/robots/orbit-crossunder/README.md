# Orbit SCARA cross-under transfer

Two equal arms fold beneath a ceiling joint. The elbow passes 180° while the vertical slide stays clear below the shoulder.

Feed a small instrument tray to opposite sides of the mounting center with a short inboard stroke.

Use the overhead mounting bracket and supply the RCX340 controller. Verify the upper fixing pattern with the mounting template. The spline guide is a telescopic envelope. Order the arm with its matched controller and cables. The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances in the manufacturer model before layout release.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Axis sequence — R · R · P · R
- Arm pitches — 175 + 175 mm
- Quill stroke used — 76 mm
- Feed XY — 175, 175 mm
- Drop XY — -17.6, -82.8 mm
- Change of heading — 0°

## Installation

- Support — Overhead bracket, six M10 fixing positions shown schematically
- Tool — M8 × 1.25 spline tip, standard model

## Mechanical bill of materials

- 1 × unit-orbit-crossunder (default) — Use the complete servo manipulator assembly with its factory reducers and drives. Link centers define the motion. Motor covers and castings are simplified.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Shoulder — Drive from -26 to 0 deg. Moves Lower link, Pivot lid, Inset, Elbow bearing.
- Elbow — Drive from 0 to 118 deg. Moves Wrist link, Servo cover, Spline guide.
- Spline feed — Drive from -76 to 0 mm. Moves Quill.
- Tool heading — Drive from -92 to 0 deg. Moves Spline shoulder, Tool shank.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Shoulder (degrees) — 0 → 0 → 0 → -26 → -26 → -26 → 0
- Elbow (degrees) — 0 → 0 → 0 → 118 → 118 → 118 → 0
- Spline feed (mm) — 0 → -76 → 0 → 0 → -76 → 0 → 0
- Tool heading (degrees) — 0 → 0 → 0 → -92 → -92 → -92 → 0
