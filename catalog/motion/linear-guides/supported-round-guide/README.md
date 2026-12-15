# Supported round guide

The default 12 mm shaft has a 100 mm support and 64 mm of carriage travel. The rail is centered on X and the base sits on Z = 0. The open bronze liner travels above the support rib.

Choose an 8, 10, 12, 16 or 20 mm shaft and a 100 or 200 mm length in **Config Table**. In **Parameters → Named → Key Parameters**, edit the **Expression** for `Length`, `Diameter` or `Position`. Enter `25 mm` for `Position` to move the carriage 25 mm toward +X from midspan. `Offset` limits motion to ±`Travel/2`.

`Diameter` scales the matching shaft, liner, carriage and saddle. Keep `Length` greater than `BlockLength`, initially three shaft diameters. Under **Named**, adjust `FootPitch` across the mounting rows and `PitchX` and `PitchY` on the block. The plain bores and sliding clearance are for assembly layout. Specify production fits separately.

Run `python3 tools/cad/linear_guides.py --item supported-round-guide` to regenerate and verify the models.
