# Extra-large washer · ISO 7094

Use this broad washer to lay out timber joints. The axis is Z and the lower bearing face rests on the XY plane. The default M6 size has an outside diameter of 22 mm and adds 2 mm to the stack.

## Change the size in SolidCraft

Start in **Config Table** and choose the screw size. Switching rows restores all three dimensions. Open **Parameters → Named → Key Parameters** and change **Expression** in millimeters.

- `Bore` sets the clearance hole diameter.
- `Outer` sets the diameter of the bearing face. Keep it greater than `Bore` and check the footprint against nearby edges.
- `Height` sets the thickness. Recheck the required screw length after changing it.

Save a copy after editing. Check the actual washer dimensions, tolerances and bearing surface before use.

Run `python3 tools/cad/iso_washers.py extra-large-washer` to rebuild and verify the native files.
