# Double torsion spring

One continuous steel wire forms two mirrored coils, a U-shaped bridge and two straight outer legs. The default uses 1 mm wire, a 10 mm mean diameter, four turns per coil, a 12 mm bridge and two 25 mm legs.

## Edit in SolidCraft

Select a size in **Config Table**. To change a dimension, open **Parameters → Named → Key Parameters** and edit its **Expression**.

- `MeanDiameter` measures the wire centerline. Subtract `WireDiameter` for the opening around the hinge pin.
- `Turns` rounds to the nearest whole number per coil. Set `Pitch` above `WireDiameter` to leave space between turns.
- `Spacing` measures between the two inner winding ends, center to center. Subtract one wire diameter for the clear gap.
- `BridgeLength` sets how far the bridge reaches from the winding axis in the −Y direction. The two corner radii equal 1.5 wire diameters. Keep `Spacing` above three wire diameters and `BridgeLength` above the bend radius.
- `LegLength` measures each straight leg from the winding tangent to the tip in the +Y direction.

The two coils share the Z axis. The model shows the unloaded shape and does not calculate torque or fatigue life.

Run `python3 tools/cad/double_torsion.py --item double-torsion-spring` to regenerate and check all six sizes.
