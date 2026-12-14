# Planetary gear set

Each download opens at the size selected in SolidParts. The native file contains four gear ratios and a configuration table with 40 combinations of ratio, module, face width and shaft sizes. It works after download without a network connection.

## Change the drive in SolidCraft

Open **Display Configuration Table** and activate a row. For example, `3.2:1 · m1.5 · 11 mm` selects a 30-tooth sun, a 66-tooth ring, a module of 1.5 mm and an 11 mm face. Rows also set both bores. Select a row first, then open **Change Parameters** for individual adjustments.

| Favorite parameter | What it controls |
| --- | --- |
| `Ratio` | Input turns per carrier turn. Use 3, 3.2, 3.5 or 4. |
| `Module` | Tooth size, outside diameter and planet pin spacing, in mm. |
| `FaceWidth` | Axial width of all five gears, in mm. |
| `SunBore` | Input shaft diameter, in mm. |
| `PlanetBore` | Pin diameter for all three planets, in mm. |

For example, set `Ratio` to 3.5, `Module` to 1.75 mm, `FaceWidth` to 10.5 mm, `SunBore` to 10 mm and `PlanetBore` to 8 mm. This places the three planet axes on a 73.5 mm pitch circle. Changing the module alone keeps the width and bores unchanged. Before reducing the module, check the shaft sizes against the smaller tooth roots.

Use `Ratio` or a configuration row to switch the paired profiles. The inactive profiles stay suppressed in the timeline. Leave the calculated `SunTeeth`, `RingTeeth` and `OrbitRadius` expressions and the unit-module gear sketches intact. Editing a single gear with **Edit Gear** bypasses the matching profiles.

## Motion and mounting

Drive the `Input` revolute joint in SolidCraft. Three planets spin on their own axes and orbit on a virtual carrier. The ring stays fixed. The `Output` joint measures the carrier angle. At 4:1, 360° of input gives 90° of output in the same direction. Return the input to 0° before changing the gear set.

| Ratio | Sun teeth | Planet teeth | Ring teeth |
| --- | ---: | ---: | ---: |
| 3:1 | 36 | 18 | 72 |
| 3.2:1 | 30 | 18 | 66 |
| 3.5:1 | 24 | 18 | 60 |
| 4:1 | 18 | 18 | 54 |

At zero input the first planet lies on +X. All axes run parallel to Z and all bottom faces lie at Z = 0 mm. The pin axes are 120° apart on a circle of diameter `Module × (SunTeeth + 18)`. The tooth pressure angle is 20°. The reduction in tooth thickness at the pitch circle is `0.04 × Module` per wheel.

Use the virtual carrier as a reference for pin placement. Design the carrier plates, pins, bearings and housing separately. Verify tooth contact, tolerances, clearances and loads before manufacture.

## Regeneration

Run `python3 tools/cad/configure_planetary.py` from the repository root with the SolidCraft CLI available. The generator builds the eight library files. It checks gear envelopes, bores, orbital motion and interference, including parameter edits. Run it after any regeneration of the original fixed-size files by `planetary.py` or `drive_widths.py`. Use `python3 tools/render.py planetary-gear-set` to refresh the card if its default geometry changes.
