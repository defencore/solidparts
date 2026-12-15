# E-clip for shafts · DIN 6799

Choose the ring by the groove bottom diameter. The default 8 mm clip fits an 8 mm groove on a 9–12 mm shaft. Its 1 mm thickness leaves 0.05 mm nominal axial clearance in the 1.05 mm groove. Leave at least 1.8 mm between the groove and the shaft end.

## Placement and editing

Align the shaft with Z. The back face lies on Z = 0 and the mouth opens toward +X. In SolidCraft, choose one of the 18 groove sizes in **Config Table**. Open **Document Settings → Parameters** for custom dimensions.

- `RingSize` sets the diameter of all three curved contact lands.
- `Opening` sets the narrowest gap between the tips. Keep it below `RingSize`.
- `Outside` uses the maximum d3 envelope for clearance checks.
- `Thickness` controls the stamping along Z.
- `WebWidth` controls the material outside the two relief arcs.

The relief widths, corner blends and tip flare approximate a stamped profile. The model does not simulate elastic spreading or include the shaft. Custom edits may fall outside the standard sizes.

## Regenerate

Run `python3 tools/cad/e_clips.py e-clip` from the project root to recreate and check the native models. The checks measure the three contact arcs, tip gap, overall diameter and thickness, then switch configurations and edit the thickness.
