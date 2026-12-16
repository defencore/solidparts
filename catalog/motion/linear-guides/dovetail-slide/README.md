# Dovetail slide

The default 30 × 100 mm steel bed has a bronze carriage with 56.5 mm of travel. The bed lies along X with the underside on Z = 0. Each dovetail flank is inclined 60° to the base.

Choose a 20, 30, 40 or 50 mm wide base and a 100 or 200 mm length in **Config Table**. In **Parameters → Named → Key Parameters**, edit the **Expression** for `BaseWidth` to scale the section, carriage and hardware. Keep `Length` greater than `BlockLength + 3 * StopDiameter`, initially 1.45 times the base width.

Set `Position` to a signed offset from midspan. For example, `15 mm` moves the block toward +X. `Offset` limits movement to ±`Travel/2` between the two pins. Fit the second pin after sliding the carriage onto the way. Three slotted screws seat against the side gib. Under **Named**, `Clearance` adjusts the running gap. `Adjuster` sets the screw and tap diameter. Threads use smooth cylinders.

Run `python3 tools/cad/linear_guides.py --item dovetail-slide` to regenerate and verify the models.
