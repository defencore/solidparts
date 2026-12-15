# Hooked flat spiral spring

The default part has 4.5 turns of 0.5 × 6 mm steel strip. A straight tab points down inside the first turn. At the bottom of the last turn the strip extends left, folds back 180° and returns to the right. The model represents the unloaded shape.

## Editing the spring

Select one of six rows in **Config Table**. To customize it, open **Parameters → Named → Key Parameters**, edit the **Expression** cells and confirm with **OK**. Selecting another row resets all eight dimensions.

| Parameter | Default | Meaning |
| --- | --- | --- |
| `StripThickness` | 0.5 mm | Radial strip thickness, often marked t |
| `StripWidth` | 6 mm | Width along the Z axis, often marked b |
| `InnerDiameter` | 10 mm | Inside diameter d at the start of the spiral, before the tab |
| `OuterDiameter` | 30 mm | Outside diameter at the end of the spiral, excluding the hook |
| `Turns` | 4.5 | Spiral revolutions, excluding the two end bends |
| `InnerTabLength` | 4 mm | Distance L from the horizontal centerline down to the tab tip |
| `HookGap` | 2 mm | Clear gap C between the two parallel legs |
| `HookLength` | 7 mm | Length D from the outside of the return bend to the free tip |

Drawing conventions vary. Here the radial distance r to the outside of the first hook leg is `OuterDiameter / 2`. The outermost face of the return lies another `HookGap + StripThickness` farther out. With the default settings these radii are 15 mm and 17.5 mm. The straight tab is offset to the left of center by twice the strip thickness.

## Adjusting the ends

Use a half-integer count such as 3.5 or 5.5 turns to keep the hook at the bottom. Reducing the count by 0.25 rotates the hook to the right. The return bend has an inside radius of `HookGap / 2`. Keep `HookLength` greater than `HookGap / 2 + StripThickness` so both straight legs have positive length.

The two spiral edges ease into the end fittings. Keep the average radial pitch `((OuterDiameter - InnerDiameter) / 2 - StripThickness) / Turns` comfortably above the strip thickness and check the tab clearance inside the first turn. Verify the fit, winding range, preload and torque for the application separately.

Run `python3 tools/cad/hooked_spiral.py` to rebuild and verify the native files. Refresh the catalog thumbnail with `python3 tools/render.py hooked-spiral-spring`.
