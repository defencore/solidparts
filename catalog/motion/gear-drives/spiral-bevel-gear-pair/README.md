# Spiral bevel gear pair

The pinion turns about +Z and the wheel turns about +X. The axes intersect at the pitch apex. For a 16/32 assembly, rotating the input by +90° rotates the output by −45° from its starting position.

## Editing

Select the matched tooth counts in the library. `Module` defines transverse pitch at the large end. `FaceWidth` is measured along the pitch cone. Keep the width below one third of the outer cone distance. Adjust `DriverBore`, `DrivenBore` and `HubLength` to suit the shafts. Use `DriveAngle` to place both wheels.

Four rotated section planes guide each tapered tooth space. Their rotations follow logarithmic spirals of opposite hand at the selected dimensions. The nominal spiral angle is 25°. The planes keep their orientations when dimensions change. If you edit the ratio of face width to module in SolidCraft, the spiral angle changes. Regenerate for a new nominal width to retain the same spiral angle.

The tooth flanks approximate segmented 20° back-cone involutes. Use the model for layout and positioning. Verify contact, backlash, fillets and loads separately before manufacture.

Run `python3 tools/cad/cone_drives.py --item spiral-bevel-gear-pair` to regenerate the checked files. Checks cover bore centers, axial extents, tip counts and interference at eight input phases over one pitch before and after dimensional edits.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Each row scales face width, bores and hub length with the module to preserve the spiral geometry. Use Favorites to adjust individual shaft fits. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item spiral-bevel-gear-pair` to restore the native controls and table. Run this step after regenerating the models.
