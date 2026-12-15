# Miniature linear guide

The default assembly uses an MGN12H carriage on a 150 mm rail. The rail lies along X, centered at the origin with the underside on Z = 0. The block has 104.6 mm of travel and a 20 × 20 mm mounting pattern.

Choose MGN7, MGN9, MGN12 or MGN15 in **Config Table**. Each size has a short C and a long H carriage on 150 or 300 mm rails. Selecting a new row returns the carriage to midspan.

In **Parameters → Named → Key Parameters**, edit the **Expression** for `Length` and `Position`. For example, enter `230 mm` and `-35 mm` to move the block 35 mm toward −X on a 230 mm rail. `Offset` limits the displacement to ±`Travel/2`. Keep `Length` greater than `BlockLength` and at least `2*EndMargin + RailPitch` to retain two or more fixings.

`RailPitch` sets the center spacing of the counterbored rail holes. `EndMargin` sets the minimum distance to the first and last holes. The pattern stays centered. `PitchX` and `PitchY` give the carriage mounting pattern. `BlockLength` includes both caps. Tapped holes are represented at nominal diameter and rail clearances are illustrative. This assembly omits recirculating balls, seals and fastening hardware.

Run `python3 tools/cad/linear_guides.py --item miniature-linear-guide` to regenerate and verify the models.
