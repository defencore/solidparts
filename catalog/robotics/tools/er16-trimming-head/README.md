# ER16 trimming spindle

A bearing-supported rotor drives an ER16 tool from a fixed 43 mm clamping neck.

Mount on a rigid Cartesian robot for trimming thermoformed plastic. Check the swept nut against raised edges.

Clamp only the 43 mm collar in a split mount and fit a matched collet. Set tool length from the actual assembly. The animation is a single slowed revolution. The motor shell and flute relief are approximate. Provide a rigid carriage, speed control, enclosure and chip extraction. Hide the motor shell to see the rotor, shaft and cooling impeller rotating with the tool. Rotor and fan dimensions illustrate the working principle.

## Mechanical data

- Cycle steps — 4
- Moving axes — 1
- Spindle — 1050 W
- Tool — Ø6 mm two-flute cutter
- Example projection — 30 mm
- Drive — Electric

## Installation

- Clamp — Ø43 mm Euro neck
- Chuck — ER16
- Shank — 6 mm

## Mechanical bill of materials

- 1 × fme-1050-p (default) — Specify the ER16 version with integrated 43 mm clamping collar.
- 1 × er16-collet-six (default) — Seat in the retaining nut before mounting to the spindle. Collet slots and taper are simplified.
- 1 × trim-cutter-six (default) — A 47 mm long cutter is shown with 30 mm free projection. Match speed rating to the spindle.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Windings, Fan casing, Front bearing, Clamping neck to see the drive.

- Collet rotation — Drive from 0 to 360 deg. Moves Rotor, Impeller, Nut, Collet, Cutter.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Collet rotation (degrees) — 0 → 90 → 180 → 270 → 360
