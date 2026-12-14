# Straight bevel gear pair

The pitch apex is at the origin. Mount the pinion on +Z and the wheel on +X. The pitch angles sum to 90°. The default 16/24 pair at module 2 mm has pitch diameters of 32 and 48 mm. A 90° input turns the output by −60° relative to its assembled position.

## Editing

Choose the tooth counts as a matched ratio in the catalog. Edit `Module` to scale the outer pitch diameters and `FaceWidth` to adjust the width along the pitch cone. Keep the face width below one third of the outer cone distance. `DriverBore`, `DrivenBore` and `HubLength` control the shaft seats. The input angle `DriveAngle` positions both wheels.

The generator cuts each tooth space between two scaled back-cone profiles and patterns it about its shaft. Both wheels use a nominal 20° pressure angle. The tooth flanks are segmented approximations intended for layout. Check contact, root fillets, tolerances and loading separately before manufacture.

Run `python3 tools/cad/cone_drives.py --item bevel-gear-pair` to regenerate the checked files. Tests cover bore centers, axial extents, tip counts and interference over eight phases of a tooth pitch at the catalog size and again after dimensional edits.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose a face width of three or four modules. The shaft diameters follow the module. Edit either bore independently in Favorites. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item bevel-gear-pair` to restore the native controls and table. Run this step after regenerating the models.
