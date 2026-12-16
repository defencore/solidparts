# Four-cup panel lifter

Four independently sprung vacuum posts take up height differences across a sheet.

Transfer a smooth 300 × 220 mm acrylic panel from a stack to a jig. All four lips must seal inside the outline.

Machine a 220 × 170 × 10 mm aluminum plate to the hole pattern shown. Fit the posts with their nuts and screw the cups onto the lower threads. The two rows seat successively on a slightly tilted panel. Plunger travel is shown relative to the wrist. Springs, flexible lips, locknut flats and threads use rigid envelopes. Provide flexible vacuum lines with room for the moving stems, individual check valves, a monitored supply and a load-rated wrist interface. Validate holding force on the actual surface.

## Mechanical data

- Cycle steps — 5
- Moving axes — 4
- Cup spacing — 160 × 110 mm
- Cup diameter — 80 mm
- Plunger travel — 25 mm per post
- Working compression — 15–18 mm
- Unloaded lip plane — Z = 102.4 mm

## Installation

- Wrist — ISO 9409-1-50-4-M6
- Post holes — 4 × Ø20.5 at X ±80 and Y ±55 mm
- Supply — 4 × G1/8 female

## Mechanical bill of materials

- 4 × fste-25-vg (default) — Use the M20 × 1.5 mount and supplied nut pair. Adjust all four unloaded heights together.
- 4 × suf-80-nbr (default) — One cup per post. Allow Ø87.1 mm for each loaded lip.
- 1 × vacuum-carrier-blank (default) — Buy a rectangular blank. Machine the four post holes, central wrist pattern and two reliefs to the included model.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.

- Plunger 1 — Drive from -18 to 0 mm. Moves Stem 1, Stop 1, Seat 1, Skirt 1.
- Plunger 2 — Drive from -18 to 0 mm. Moves Stem 2, Stop 2, Seat 2, Skirt 2.
- Plunger 3 — Drive from -15 to 0 mm. Moves Stem 3, Stop 3, Seat 3, Skirt 3.
- Plunger 4 — Drive from -15 to 0 mm. Moves Stem 4, Stop 4, Seat 4, Skirt 4.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Plunger 1 (mm) — 0 → -3 → -18 → -18 → -3 → 0
- Plunger 2 (mm) — 0 → -3 → -18 → -18 → -3 → 0
- Plunger 3 (mm) — 0 → 0 → -15 → -15 → 0 → 0
- Plunger 4 (mm) — 0 → 0 → -15 → -15 → 0 → 0
