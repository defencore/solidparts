# Grade C flat washer · ISO 7091

This normal-series washer has flat faces with the lower face at Z = 0. The M6 preset has a 6.6 mm hole, a 12 mm outside diameter and a thickness of 1.6 mm.

## Change the size in SolidCraft

Select a screw size in **Config Table**. Choosing a different row resets the three dimensions. Open **Parameters → Named → Key Parameters** and edit **Expression** in millimeters.

- `Bore` sets the hole diameter. The nominal clearance on each side equals half the difference between the bore and the screw diameter.
- `Outer` sets the outside diameter. Keep it larger than `Bore`.
- `Height` sets the distance between the bearing faces.

Save a copy after editing. The CAD model omits stamping marks and edge burrs. Check the purchased washer for tolerances and finish.

Run `python3 tools/cad/iso_washers.py grade-c-washer` to rebuild and verify the native files.
