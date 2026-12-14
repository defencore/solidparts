# Cylindrical roller bearing · NU 2

The bearing axis is +Z. Both rings start at Z = 0. The two outer ribs guide the rollers and the smooth inner race allows axial displacement in either direction. Use a separate locating support to set the shaft's axial position.

## Edit in SolidCraft

Select a designation in **Config Table** before editing individual values. For example, NU206 is 30 × 62 × 16 mm. A new row replaces all three dimensions.

In **Parameters → Named → Key Parameters**, edit the **Expression** column in millimeters.

- `Bore` sets the shaft diameter.
- `OuterDiameter` sets the housing diameter.
- `Width` sets the overall axial span of both rings.

Keep `Bore` smaller than `OuterDiameter`. The races, roller size, roller count and cage windows follow the dimensions. Check the section after custom edits. The rolling elements, running clearances, ribs and bronze cage are illustrative. This model does not specify load capacity or displacement limits.

## Housing

Place the separate seat tool at the same origin and select the matching row. Set `SeatDepth` for the housing shoulder and `DiameterAllowance` for the diametral fit adjustment. Subtract it from the housing and provide a separate shaft opening. Verify fits and clearances against the part drawing.

Rebuild with `python3 tools/cad/radial_rollers.py cylindrical-roller-bearing` and refresh the card with `python3 tools/render.py cylindrical-roller-bearing`.
