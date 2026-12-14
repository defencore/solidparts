# Washer head thread-forming screw for plastic

The flat underside of the head is at Z = 0. The tip points down the negative Z axis. This is a generic nominal profile with a simplified cross recess. Match the actual fastener before designing a joint.

The single-start helical rib has a 30° profile. The conical entry removes part of the first turn.

## Native configuration

Choose a diameter and length in **Config Table** first. Activating a row resets the dimensions and thread settings to that row’s values. Then open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` measures the distance from the underside of the head to the tip in millimeters. `Pitch` sets the distance between turns.
- Set `FullThread` to `1` to thread the entire available straight shank. The thread follows changes to `Length`.
- Set `FullThread` to `0` for a partial thread. Enter `ThreadLength` in millimeters, measured from the tip toward the head. Allow at least two pitches of thread. For example, a 1.5 mm pitch requires at least 3 mm of thread. SolidCraft limits the modeled thread to the available shank.

## Pilot tool

Choose **Include pilot tool** for an aligned, hidden body called **CUT TOOL - Pilot hole**. The separate cutter download uses the same origin. Set `Grip` to the cover thickness so the pilot starts at the top of the boss. The default `PilotDepth` leaves one pitch below the tip. Check the remaining floor thickness. Use the cutter on the receiving part only. Allow clearance through the cover separately.

The two pilot presets are trial diameters. Print the matching test strip with the same material, orientation and slicer settings as your part. Check for splitting and for thread engagement. Enter the chosen diameter in `PilotDiameter` after selecting a row. A preset does not establish a load rating.

Regenerate both families with `python3 tools/cad/plastic_screws.py`.
