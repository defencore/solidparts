# Leaf spring · cambered strip

The L80 leaf spans 80 mm between its plain ends. It is 20 mm wide and 1.5 mm thick. The underside of the crown rises 8 mm above the tips, giving a total free height of 9.5 mm. A 6.4 mm mounting hole passes through the center along Z.

## Set the dimensions in SolidCraft

Choose one of eight custom span presets from L30 to L200 in **Config Table**. To adjust individual dimensions, open **Parameters → Named → Key Parameters** and edit the **Expression** values in millimeters.

- `Length` is the horizontal distance between the unloaded ends along X. The developed strip length follows the arc and is longer.
- `Width` runs along Y. Keep the positive center hole diameter `MountBore` smaller than the width.
- `Thickness` measures the material perpendicular to the curved faces.
- `Camber` sets the rise beneath the crown. Use a positive value less than half the span.

The model calculates the bend radius and free height. Confirm changes with **OK** and save a copy.

Align the hole with the central support and allow the ends to slide as the leaf straightens. These presets describe unloaded geometry only. Determine working travel, load capacity and fatigue life separately.

Run `python3 -B tools/cad/flat_springs.py leaf-spring` to regenerate and verify the models. Run `python3 -B tools/render.py leaf-spring` to render the catalog image.
