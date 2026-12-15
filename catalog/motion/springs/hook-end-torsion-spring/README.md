# Hook-end torsion spring

The default spring uses 1 mm wire on a 10 mm mean diameter with five complete turns and two tangential arms at 90°. Each arm ends in a half circle with a 2.5 mm centerline radius and a 5 mm straight return. This leaves 4 mm between the parallel wire surfaces.

Choose a preset in **Config Table**. In **Parameters → Named → Key Parameters**, change the **Expression** for the dimensions you need.

- `WireDiameter` sets the round section throughout the winding, arms and hooks.
- `MeanDiameter` measures across the wire centerline. Subtract the wire diameter for the clear bore.
- `Turns` rounds to whole windings. `Pitch` sets the axial advance per turn. Leave clearance between neighboring turns.
- `LegAngle` sets the included angle from 0° to 180°. A partial turn sets this angle after the full turns.
- `FirstLeg` and `SecondLeg` set the straight lengths before the hooks.
- `BendRadius` sets the hook radius at the wire centerline. The clear opening is `2 * BendRadius - WireDiameter`.
- `TipLength` sets the straight return toward the coil. Keep it shorter than both arms.

To fit a wider tab, increase `BendRadius` and check the overall axial span. These are unloaded layout shapes. Spring force and material stress are outside the model.

Run `python3 tools/cad/formed_torsion.py --item hook-end-torsion-spring` to regenerate the presets and check the geometry.
