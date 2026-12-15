# Bent-leg torsion spring

The default spring uses 1 mm wire, a 10 mm mean diameter and five complete turns. The two straight arms are 14 and 16 mm long, with a 90° angle between them. A 2.5 mm centerline radius leads into a 6 mm axial pin at each end.

Choose a preset in **Config Table**. In **Parameters → Named → Key Parameters**, change the **Expression** for the dimensions you need.

- `WireDiameter` sets the round section throughout the winding, arms, bends and pins.
- `MeanDiameter` measures across the wire centerline. Subtract the wire diameter for the clear bore.
- `Turns` rounds to whole windings. `Pitch` sets the axial advance per turn. Leave clearance between neighboring turns.
- `LegAngle` sets the included angle from 0° to 180°. A partial turn sets this angle after the full turns.
- `FirstLeg` and `SecondLeg` measure the straight runs before the quarter-circle bends.
- `BendRadius` measures to the wire centerline. Keep it greater than half the wire diameter.
- `TipLength` sets the straight length beyond each bend. The pins point along −Z and +Z.

To move the pins further apart along Z, increase `TipLength`. To shift the pin locations away from the winding, lengthen the arms. These are unloaded layout shapes. Spring force and material stress are outside the model.

Run `python3 tools/cad/formed_torsion.py --item bent-leg-torsion-spring` to regenerate the presets and check the geometry.
