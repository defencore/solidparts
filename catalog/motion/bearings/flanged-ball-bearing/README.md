# Flanged ball bearing · F series ZZ

The outer ring has a flange at its +Z end. The cylindrical part locates the bearing in the housing, and the underside of the flange rests against the housing face. Two steel shields cover the balls and cage.

## Choose a size

Select a bearing number in **Config Table** before editing. Each row sets the shaft bore, housing diameter, overall width, flange diameter and flange thickness. Selecting another row replaces manual changes.

For the default F608ZZ, the shaft is 8 mm and the housing bore is 22 mm. The flange measures 25 mm across and takes up 1.5 mm of the 7 mm total width. The part extends 5.5 mm into a housing with the flange resting on the surface.

## Adjust the geometry

In **Parameters → Named → Key Parameters**, edit the **Expression** fields in millimeters. Keep `Bore` below `OuterDiameter` and `FlangeDiameter` above it. Keep `FlangeThickness` below `Width`. The flange stays aligned with the upper face when the width changes.

## Cut the housing

Select the same row in the separate seat tool. The model and tool share the +Z axis and the lower face at z = 0. The pocket ends at the underside of the flange. After manual edits, set `SeatDiameter` to the new `OuterDiameter` and `SeatDepth` to `Width` minus `FlangeThickness`. The cutter adds `DiameterAllowance` once across the diameter. Subtract the cutter from the housing and provide a separate shaft opening.

Check the actual flange dimensions and fit before manufacture. These nominal dimensions can vary by supplier. Internal profiles, clearances and ball counts are illustrative.

## Regenerate

Run `python3 tools/cad/flanged_balls.py` and `python3 tools/render.py flanged-ball-bearing` from the repository root.
