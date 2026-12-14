# D shaft

The default shaft is Ø8 × 50 mm. The shaft runs along +X from the origin with a full-length flat facing +Z.

Choose a size in **Config Table**. Each row sets `Diameter`, `Length` and `FlatDepth` together. The preset flat depth is 15% of the diameter, so the default cut removes 1.2 mm from the radius and leaves 6.8 mm across the profile.

In **Parameters → Named → Key Parameters**, change the **Expression** for any of these dimensions. For a flat that follows later diameter edits, set `FlatDepth` to `0.15 * Diameter`. Keep the depth smaller than the radius. Check that the mating D bore has the same nominal diameter and flat depth. Allow for the required fit and any separate axial stop.

Run `python3 tools/cad/shafts.py --item d-shaft` to rebuild the shaft files and check the flat and overall dimensions.
