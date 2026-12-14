# Needle thrust bearing

Select an AXK assembly for a 10–120 mm shaft. The default AXK1528 measures 15 × 28 × 2 mm. The shaft follows +Z. The steel needles lie radially in the cage and project above and below it. The lower roller surface touches the Z = 0 plane.

## Edit in SolidCraft

Choose a bearing number in **Config Table** first. Changing rows resets all three dimensions. To adjust a custom size, open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Bore` sets the nominal shaft diameter.
- `OuterDiameter` sets the outer edge of the cage.
- `Width` sets the roller diameter and total axial thickness. For example, AXK5070 has a 50 mm bore, 70 mm outside diameter and 3 mm thickness.

`RollerStart`, `RollerLength`, cage windows and `ElementCount` follow the selected dimensions. Leave room for a complete needle and both cage rims. Save the edited design as a copy.

The listed axial space covers the cage and rollers. Budget extra thickness for any separate race washers. Roller count, cage windows and internal clearances illustrate the layout. Confirm actual fits and race surfaces against the purchased part.

Rebuild and verify the presets with `python3 tools/cad/bearings.py needle-thrust-bearing`. The original five presets keep their short file IDs.
