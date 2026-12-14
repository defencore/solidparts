# Hypoid gear pair

A 16-tooth pinion drives a 24- or 32-tooth wheel on perpendicular, non-intersecting axes. The pinion turns around +Z at X = 0, Y = `ShaftOffset`. The wheel turns around +X at Y = Z = 0. Positive `DriveAngle` produces negative wheel rotation, scaled by the pinion-to-wheel tooth count ratio.

## Dimensions and motion

Choose the normal module, speed reduction and face width before insertion. `Module` scales both pitch surfaces, the shaft offset and the nominal hub geometry. `DriverBore` and `DrivenBore` control the shaft seats. `FaceWidth` trims the working lengths of both spirals about their common pitch station. The catalog presets use three or four normal modules of face width. The tooth-space cutters extend to just over six modules. Keep the face narrower than that and recheck root clearance after changes.

Turn the pinion with `DriveAngle`. Changing it by 90° turns the wheel by −60° for a 16/24 set or −45° for a 16/32 set. The motion is a prescribed angular relation without deformation or lost motion.

## Geometry and checks

The pitch cones are tangent at the middle of the face. Their local spiral angles follow the relative sliding direction at that station. The pinion has the larger spiral angle and a correspondingly larger transverse tooth pitch. Three sections form each tapered spiral space. Relieved trapezoidal flanks approximate the clearance envelope of a hypoid mesh.

Use these layouts to study shaft arrangement, reach and motion. They do not define manufacturing tooth contact, load ratings or cutter settings. Validate tooth bearing, clearances and mounting distances for a production set.

Run `python3 tools/cad/hypoid.py` from the project root to generate the eight configurations. The generator checks closed bodies, bores, axis offset, parameter edits and sampled mesh positions over one tooth pitch.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose a face width of three or four modules and adjust either shaft bore in Favorites. Each row keeps the matched tooth counts and the same reduction. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item hypoid-gear-pair` to restore the native controls and table. Run this step after regenerating the models.
