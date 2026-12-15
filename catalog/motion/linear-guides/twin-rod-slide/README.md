# Twin-rod slide

The default stage is 100 mm long with two 10 mm shafts spaced 35 mm apart and a 26 mm carriage. The fixed end blocks leave 54 mm of travel. The shafts run along X with the feet on Z = 0.

Choose a 6, 8, 10 or 12 mm rod pair and a 100 or 200 mm length in **Config Table**. In **Parameters → Named → Key Parameters**, edit the **Expression** for `ShaftSpacing` to change the center distance of the shafts, liners and support bores. Keep the spacing at least three times `Diameter`. To scale the spacing with rod size, enter `3.5 * Diameter`.

`Length` includes both end blocks. Keep it greater than `BlockLength + 2 * EndWidth`. Set `Position` to a signed distance from midspan. For example, `-20 mm` moves the platform toward −X. `Offset` limits motion at the inner faces of the end blocks. The sliding clearance is for layout. Shaft retention and production fits are left to the assembly designer.

Run `python3 tools/cad/linear_guides.py --item twin-rod-slide` to regenerate and verify the models.
