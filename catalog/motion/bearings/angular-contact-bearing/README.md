# Angular contact ball bearing · 72 series

The default 7204 model measures 20 × 47 × 14 mm. The 15 presets cover shaft diameters from 10 to 100 mm. Each number identifies a nominal bore, outside diameter and width.

## Placement

Place the shaft on the Z axis. Both lower ring faces lie at Z = 0. The inner ring has its high shoulder at the lower face. The outer ring has the opposing high shoulder at the upper face. The opposed grooves illustrate a 40° contact line. For an opposed pair, check the mounting orientation of the second bearing.

## Change the size

1. Select a bearing number in **Config Table** to update both rings, the cage and the rolling elements together. Switching rows resets the preset dimensions.
2. In **Parameters → Named → Key Parameters** edit the **Expression** column. `Bore` fits the shaft, `OuterDiameter` fits the housing and `Width` controls the axial space. Keep these proportions close to those of a preset so the raceways stay inside the rings.
3. Confirm the new dimensions and save a copy.

For a pocket, open the matching seat tool and align it with the same axis and origin. Set `SeatDepth` and the diametral `DiameterAllowance` before subtracting it from the housing. A positive allowance enlarges the pocket. The cutter and the bearing are separate documents.

The ten balls, bronze cage, groove radii and clearances are illustrative. Verify the actual bearing angle, shoulder heights, fits and preload against the selected bearing drawing.

## Rebuild

Run `python3 tools/cad/angular_bearings.py angular-contact-bearing` from the repository root. Then run `python3 tools/render.py angular-contact-bearing` to refresh the card.
