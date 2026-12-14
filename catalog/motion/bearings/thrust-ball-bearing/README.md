# Single-direction thrust ball bearing

Select a miniature F-series bearing for 5–9 mm shafts or a 511-series bearing for 10–120 mm shafts. The default F8-16M measures 8 × 16 × 5 mm. The Z axis follows the shaft. The steel washers sit at the bottom and top of the stack. Hide the upper race to inspect the bronze cage, its pockets and the steel balls.

## Edit in SolidCraft

Select a bearing number in **Config Table** first. This sets all three dimensions and replaces earlier manual edits. For custom sizes open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Bore` sets the nominal shaft diameter.
- `OuterDiameter` sets the radial envelope.
- `Width` includes both washers. For example, 51110 has a 50 mm bore, 70 mm outside diameter and 14 mm total height.

`Pitch`, `BallDia`, `Race` and `ElementCount` follow the envelope. Keep the width greater than the ball diameter and leave enough metal for both race grooves. Save the edited design as a copy.

The model shows the assembled envelope. The two washers share nominal boundary diameters. Internal fits, rolling elements and clearances illustrate the layout. Confirm shaft and housing washer fits separately before manufacture.

Rebuild and verify the presets with `python3 tools/cad/bearings.py thrust-ball-bearing`. The original miniature presets keep their short file IDs.
