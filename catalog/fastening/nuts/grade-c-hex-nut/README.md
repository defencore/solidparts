# Grade C hex nut · ISO 4034

This regular style 1 nut uses nominal wrench flats and the maximum height for each size in ISO 4034:2012. Use it to check pocket depth and bolt projection. Product grade C describes dimensional tolerances. Check the purchased nut for actual dimensions, chamfers and strength class.

## Edit in SolidCraft

The bearing face lies at Z = 0 with the thread along +Z. The default M6 nut is 10 mm across the flats and 6.4 mm high.

1. In **Config Table**, choose M5, M6, M8, M10, M12, M14, M16, M18 or M20. Each row selects the coarse metric thread, width and height together. Changing rows restores those dimensions.
2. To match a measured nut, open **Parameters → Named → Key Parameters**. Edit the **Expression** for `Width` across opposite flats and `Height` from the bearing face. Leave `Nominal` at the selected thread size.
3. Confirm with **OK** and save a copy.

## Cut a captive pocket

Download **Seat tool .sc** for the same thread. Match its **Config Table** row to the nut and copy any manual adjustments to `Width` and `Height`. The two files share an axis, pocket floor and flat orientation.

- `Play` adds 0.30 mm to the total width across flats by default. `Recess` adds 0.20 mm to the pocket depth. The M6 starting pocket is 10.30 mm across flats and 6.60 mm deep.
- `Bore` sets the screw clearance diameter. `ThroughDepth` sets how far the hole extends below the pocket floor.

Align the top of the tool with the host surface and use **Combine → Cut**. Test the pocket with the intended material and print orientation before committing to the fit.

Run `python3 tools/cad/iso_nuts.py grade-c-hex-nut` to rebuild and check the models and tools. Run `python3 tools/render.py grade-c-hex-nut` to update the card.
