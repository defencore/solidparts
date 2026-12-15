# Two-pinion bevel differential

The flanged carrier turns a single cross pin around Z. Two 16-tooth pinions on the cross pin mesh with the 24-tooth side gears. The outputs share the Z axis and face opposite directions. The origin is the common pitch apex.

## Editing in SolidCraft

Choose M1, M1.5 or M2 in Config Table to resize the gears, bores and flange together. For other sizes, set `Module` and adjust `FaceWidth`, `SideBore` and `PinBore` together. The presets use four, six and three times the module respectively. Both half shafts use `SideBore`. The cross pin follows `PinBore` with a diametral clearance of 0.08 times the module.

Edit `CarrierAngle` to turn the input. Set `SplitAngle` to zero for equal output travel. Viewed from +Z, the near side angle is `CarrierAngle + SplitAngle` and the far side angle is `CarrierAngle - SplitAngle`. Setting both controls to 30° turns the near output by 60° while the far output stays still.

This layout uses approximate straight bevel teeth and an integral carrier with a simplified cross pin. The housing, output bearings, retainers and half shafts are omitted. Check tooth contact, assembly clearances and loads before manufacture.

Run `python3 tools/cad/differentials.py` to regenerate both families and check for interference at each preset and across one tooth pitch at M2.
