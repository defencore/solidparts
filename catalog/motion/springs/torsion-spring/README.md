# Torsion spring

The default spring has a 10 mm mean diameter, 1 mm wire, six full turns, 1.1 mm pitch and 90° between its two straight legs.

## Edit in SolidCraft

Choose a row in **Config Table**. Use **Parameters → Named → Key Parameters** to edit the **Expression** column.

- `WireDiameter` and `MeanDiameter` set the wire section and winding centerline. Subtract the wire diameter from the mean diameter for the opening around a hinge pin.
- `Pitch` sets the axial advance per turn. Leave clearance between the turns.
- `Turns` rounds to full turns. `LegAngle` adds the partial turn needed to position the second leg.
- `FirstLeg` and `SecondLeg` set the free lengths from the winding tangent to each tip.

Use a leg angle between 0° and 180°. At 0° the arms run parallel. At 180° they point in opposite directions. The total winding count is the rounded whole-turn count plus `(180 deg - LegAngle) / 360 deg`.

The axis is +Z. The first leg points along −Y. The model represents an unloaded layout and omits stress, torque and service-life calculations.

Run `python3 tools/cad/coil_springs.py --item torsion-spring` to regenerate and check all sizes.
