# Ball bearing · 60 / 62 / 63 series

An open single-row deep groove ball bearing with two grooved races and a bronze crown cage. Use the matching shaft and housing diameters for rollers, motors and rotating shafts.

## Edit the model

Choose a bearing number in **Config Table** before editing. Each row sets the shaft bore, housing diameter and axial width together. Activating a different row replaces the dimensions you entered.

In **Parameters → Named → Key Parameters**, edit the **Expression** fields in millimeters. `Bore` sets the shaft diameter, `OuterDiameter` sets the housing diameter and `Width` sets the axial envelope. Keep the bore smaller than the outside diameter. Use a nearby preset as a starting point. The ring profiles, pitch circle, rolling elements and retainer follow the envelope. Save a copy after editing.

## Housing seat

The bearing and its separate seat tool share the +Z axis and the z = 0 mounting face. Choose the same number in both files. Edit `SeatDepth` to leave the required shoulder and set `DiameterAllowance` for the intended fit. The tool adds this allowance once across the diameter. Subtract the tool from the housing and provide a separate shaft opening.

The catalog gives nominal mounting dimensions. The rolling elements, contact profiles and clearances are illustrative. Check actual fits and tolerances separately.

## Regenerate

Run `python3 tools/cad/radial_balls.py ball-bearing` and `python3 tools/render.py ball-bearing` from the repository root.
