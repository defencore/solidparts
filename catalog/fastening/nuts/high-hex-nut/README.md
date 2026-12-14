# High hex nut · ISO 4033

A style 2 hexagon nut with an extended steel thread and turned end chamfers. Choose the high pattern when the joint calls for extra thread engagement.

## Placement and sizing

The bearing face lies at Z = 0. The thread axis points along +Z. The default file opens at M6. Use **Config Table** to select M5, M6, M8, M10, M12. Each row sets the internal coarse thread, wrench flats and height together. Use **Parameters** to adjust `Width` across flats or overall `Height`. Check all dimensions against the purchased nut after a manual edit.

The layout follows ISO 4033:2023 with nominal wrench flats and maximum height. The sketch represents a nut without an optional washer face.

## Captive pocket

1. Download **Seat tool .sc** for the selected size. The cutter shares the nut axis, pocket floor and flat orientation. If you resize the nut in SolidCraft, select the matching row in the cutter's **Config Table**.
2. Set `Play` for extra space across both flats and `Recess` for extra depth. The defaults of 0.30 mm and 0.20 mm are starting allowances. Print a test pocket with the same material and orientation to check fit.
3. Adjust `Bore` and `ThroughDepth` for the screw clearance below the pocket floor. Align the top of the cutter with the host surface, then use **Combine → Cut**. Remove the cutter from production exports.

Run `python3 tools/cad/iso_nuts.py high-hex-nut` to rebuild and check all native files.
