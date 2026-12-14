# Small washer · ISO 7092

The small series fits confined seating areas. The washer sits on the XY plane with the bore along Z. The M6 preset uses an 11 mm outside diameter.

## Change the size in SolidCraft

Choose a row in **Config Table** for the screw diameter. This restores the preset dimensions. Then go to **Parameters → Named → Key Parameters** and edit the **Expression** column in millimeters.

- `Bore` sets the screw clearance diameter.
- `Outer` sets the footprint. Allow radial space between this edge and the counterbore wall.
- `Height` sets the washer thickness. Include it in the available depth under the screw head.

Keep `Outer` larger than `Bore`. Confirm with **OK** and save a copy. Check the actual bearing area and tolerances for the selected fastener.

Run `python3 tools/cad/iso_washers.py small-washer` to rebuild and verify the native files.
