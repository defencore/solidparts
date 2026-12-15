# Dovetail slide

The default 30 × 100 mm steel bed has a bronze carriage with 65.5 mm of travel. The bed lies along X with the underside on Z = 0. Each dovetail flank is inclined 60° to the base.

Choose a 20, 30, 40 or 50 mm wide base and a 100 or 200 mm length in **Config Table**. In **Parameters → Named → Key Parameters**, edit the **Expression** for `BaseWidth` to scale the cross section, block and mounting holes. Keep `Length` greater than `BlockLength`, initially 1.15 times the base width.

Set `Position` to a signed offset from midspan. For example, `15 mm` moves the block toward +X. `Offset` limits movement to ±`Travel/2`. Under **Named**, `Clearance` lifts the carriage and widens the mating profile. These layout dimensions omit a gib, stops and drive screw. Allow space at one end for assembly.

Run `python3 tools/cad/linear_guides.py --item dovetail-slide` to regenerate and verify the models.
