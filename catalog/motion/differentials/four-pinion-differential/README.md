# Four-pinion bevel differential

The flanged carrier drives two perpendicular cross pins. Four 16-tooth bevel pinions, spaced 90° apart, mesh with both 24-tooth side gears. The outputs share the Z axis and the pitch cones meet at the origin.

## Editing in SolidCraft

Choose M1, M1.5 or M2 in Config Table to resize the gears, bores and flange together. For custom dimensions, set `Module` and adjust `FaceWidth`, `SideBore` and `PinBore` together. The presets use four, six and three times the module respectively. Both half shafts use `SideBore`. All four journals follow `PinBore` with a diametral clearance of 0.08 times the module.

Edit `CarrierAngle` to turn the input. Viewed from +Z, the two outputs turn by `CarrierAngle + SplitAngle` and `CarrierAngle - SplitAngle`. With the carrier held still, a 20° split rotates the outputs by +20° and −20°. Each pinion rolls by −30° relative to the carrier, measured about its outward axis.

This layout uses approximate straight bevel teeth and an integral carrier with a simplified spider. The housing, output bearings, retainers and half shafts are omitted. Check tooth contact, assembly clearances and loads before manufacture.

Run `python3 tools/cad/differentials.py` to regenerate both families and check for interference at each preset and across one tooth pitch at M2.
