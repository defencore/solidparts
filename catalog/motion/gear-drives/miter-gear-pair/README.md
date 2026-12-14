# Miter gear pair

Two matching straight bevel gears share a pitch apex at the origin. The driver hub faces +Z and the driven hub faces +X. Each pitch cone has a 45° half angle. Place the two shafts at right angles through the origin. The listed apex-to-hub dimension locates the outer end of either hub.

## Editing the drive

Change `DriveAngle` in degrees to rotate the input. The output turns by the same angle in the opposite sense about +X, with a half-tooth offset to keep each tooth aligned with a gap. The parameter positions the two bodies together in SolidCraft.

The wheels share `Module`, `Teeth`, `FaceWidth`, `Bore`, `HubRadius` and `HubLength`. Module is measured at the large end and face width along the sloping pitch line. Use whole tooth counts from 20 to 25 within the checked size range. Keep face width below one third of the outer cone distance and check the wall at the narrow end after increasing the bore.

The tooth flanks approximate a 20° back-cone involute with planar segments. Use this model for shaft layout, space checks and indexed positioning. Verify contact, root fillets, backlash and fit before manufacture.

## Checks

Run `python3 tools/cad/bevel.py --item miter-gear-pair` to regenerate all sizes. The generator checks both bores, hub dimensions, axes, tip counts, closed bodies and sketch constraints. It tests for interference at five angles over half a tooth pitch and repeats the checks with a new module, an extra tooth, a wider face and a larger bore. These samples do not establish continuous loaded tooth contact.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose 20 to 25 teeth. The `Teeth` favorite updates both tooth patterns and the mesh phase together. The ratio remains 1:1. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item miter-gear-pair` to restore the native controls and table. Run this step after regenerating the models.
