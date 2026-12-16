# Telescoping inventory camera mast

A screw-driven column changes the height of a stereo camera at a shelf station. The two scan stops share the same optical heading.

Inspect barcodes or bin occupancy in two shelf rows 450 mm apart from a stationary indoor inventory robot.

Fit the eight-millimetre end plates and match the mounting holes to the actual column drawing. The bracket places the camera facing −Y. Secure the camera from behind without exceeding its thread depth. Supply a compatible column control box, USB cable loop and host attachment. Check stability and overhead clearance before extending. Hide the outer guide and inner slide. The rotating screw advances the captive nut and its crosshead, raising the entire camera carrier. Set the screw to −360° for 20 mm of travel. The drive uses an illustrative lead and a clearance bore for the nut. Internal drive geometry, shell profiles, mounting patterns and optics are schematic.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Scan positions — 700 and 1150 mm above base
- Stowed optical axis — 680 mm
- Working extension — 470 mm
- Example lead — 20 mm/rev · 23.5 turns

## Installation

- Column footprint — 220 × 147 mm
- Mounting allowance — 204 × 102 mm layout, verify corner holes
- Camera mount — 2 × Ø3.4 on 50 mm centres

## Mechanical bill of materials

- 1 × amr-dl2 (default) — Select the 655 mm installation length and compatible column drive. Verify power supply for mobile service.
- 1 × amr-d435i (default) — Centre the camera on the vertical face. Keep USB connector and lens windows clear.
- 1 × amr-camera-bracket (default) — Mill a 4 mm base with a 104 mm wide upright. Transfer the column drilling and add the two camera holes.
- 2 × socket-head-cap (m3-6) — Camera rear mounting through the 4 mm flange. Nominal engagement 2 mm.
- 4 × socket-head-cap (m6-10) — For the modelled M6 tapped upper plate option. Match to the actual end plate specification.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Outer guide, Inner slide to see the drive.

- Elevation screw — Drive from -8460 to 0 deg. Moves Indexed coupling, Elevation screw.
- Camera elevation — Follows Elevation screw × -0.055555556. Moves Inner slide, Crosshead, Elevation nut, Top plate, Camera carrier, Stereo camera, Front mask, Optic 1, Window 1, Optic 2, Window 2, Optic 3, Window 3, Optic 4, Window 4.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Elevation screw (degrees) — 0 → -360 → -8460 → -8460 → 0
- Camera elevation (mm) — 0 → 20 → 470 → 470 → 0
