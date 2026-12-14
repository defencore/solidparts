# Chamfered washer · ISO 7090

The broad bearing face sits at Z = 0. A single 45° bevel runs around the upper outer edge. The bore stays cylindrical.

## Change the size in SolidCraft

The default file opens at M6. Select the screw size in **Config Table** before making manual changes. Selecting a row restores the dimensions for that size.

Open **Parameters → Named → Key Parameters** and edit the **Expression** column in millimeters.

- `Bore` sets the clearance diameter through the washer.
- `Outer` sets the full outside diameter at the lower face.
- `Height` sets the thickness between the bearing faces.
- `Chamfer` sets both legs of the 45° bevel. The presets use 40% of the nominal thickness. For a proportional bevel after custom edits, enter `Height * 0.4`. Keep this value below both `Height` and `(Outer - Bore) / 2`.

Save a copy after editing. These models use nominal dimensions for CAD layout. Check the purchased washer for actual bevel size, tolerances and finish.

Run `python3 tools/cad/iso_washers.py chamfered-washer` to rebuild and verify the native files.
