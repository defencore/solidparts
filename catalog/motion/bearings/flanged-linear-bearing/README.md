# Flanged linear ball bearing · LMF series

The default LMF8UU fits an 8 mm shaft. Its 15 mm sleeve fits a 19 mm deep pocket, with a 32 mm diameter flange resting on the face. The shaft follows Z. The unflanged sleeve end starts at Z = 0 and the counterbores face +Z.

## Set the dimensions in SolidCraft

Choose the bearing number in **Config Table** to load the sleeve, flange and mounting dimensions together. In **Parameters → Named → Key Parameters**, edit the **Expression** values in millimeters.

- `Bore` sets the nominal shaft diameter and `OuterDiameter` sets the cylindrical housing bore.
- `Width` is the overall length, including `FlangeThickness`. The sleeve projects `Width - FlangeThickness` behind the mounting face.
- `FlangeDiameter` sets the outside of the round flange. `BoltCircle` is the diameter through the centers of four mounting holes, spaced 90° apart.
- `HoleDiameter` sets the through clearance. `CounterboreDiameter` and `CounterboreDepth` set the recess for each screw head. Keep each recess inside the flange rim, outside the sleeve and shallower than the flange.

For LMF8UU the four 3.4 mm holes lie on a 24 mm circle. Each recess is 6.5 mm across and 3.3 mm deep. Confirm changes with **OK** and save a copy.

## Housing and scope

Choose the same number in the housing tool and align its origin with the bearing. `SeatDepth` excludes the flange. Adjust `DiameterAllowance` once across the diameter for the required fit. Add the shaft opening and matching fastener holes to the carriage separately.

The four ball tracks and wipers illustrate linear guidance. The ball counts and internal profiles are simplified and omit return passages. Check nominal sizes, mounting clearances and fits against the purchased part.

Run `python3 tools/cad/flanged_linear.py` to regenerate all bearing and housing models. Run `python3 tools/render.py flanged-linear-bearing` to render the catalog image.
