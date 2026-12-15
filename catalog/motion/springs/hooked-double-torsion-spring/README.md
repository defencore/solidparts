# Double torsion spring with eyes

One continuous steel wire forms two mirrored coils, a rounded U-shaped bridge and two arms with outward-facing eyes. The default uses 1 mm wire, a 10 mm mean diameter, four turns per coil, 25 mm straight legs and 5 mm eyes.

## Edit in SolidCraft

Select a size in **Config Table**. To change a dimension, open **Parameters → Named → Key Parameters** and edit its **Expression**.

- `MeanDiameter` measures at the wire centerline. Subtract `WireDiameter` for the opening around the hinge pin.
- `Turns` rounds to the nearest whole number per coil. Set `Pitch` above `WireDiameter` to leave space between turns.
- `Spacing` measures between the two inner winding ends, center to center. Subtract one wire diameter for the clear gap.
- `BridgeLength` measures from the winding axis to the crossbar center in the −Y direction. Keep it above the bend radius of 1.5 wire diameters. Leave more than three wire diameters for `Spacing`.
- `LegLength` ends where the 285° curl begins. Each eye extends another half eye diameter plus half a wire diameter in the +Y direction.
- `EyeDiameter` sets the eye centerline diameter. Subtract one wire diameter for the inside diameter. Use at least four wire diameters and keep each leg longer than the eye diameter.

The two coils share the Z axis. This is an unloaded layout without torque or fatigue calculations.

Run `python3 tools/cad/double_torsion.py --item hooked-double-torsion-spring` to regenerate and check all six sizes.
