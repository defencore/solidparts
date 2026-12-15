# Hex shaft

The default shaft is 8 mm across flats and 50 mm long. It runs along +X from the origin. Two opposing flats face +Z and −Z. Rotate the shaft by −90° around Y for a hub on the +Z axis with flats facing ±X.

Choose a size in **Config Table**. For example, `d10-100` sets the width across flats to 10 mm and the length to 100 mm. In **Parameters → Named → Key Parameters**, edit the **Expression** for `Diameter` to adjust the width across the flats, or `Length` to move the second end. Both chamfers follow `EdgeBreak`.

Match the nominal width to the mating hex bore. Allow clearance for the corners, the chosen fit and axial retention. The corner-to-corner size is `2 * Diameter / sqrt(3)`.

Run `python3 tools/cad/shafts.py --item hex-shaft` to rebuild the files and verify the six working faces.
