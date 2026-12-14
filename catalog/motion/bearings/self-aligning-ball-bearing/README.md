# Self-aligning ball bearing · 12 series

The default 1204 model measures 20 × 47 × 14 mm. Fifteen presets cover cylindrical shaft diameters from 10 to 100 mm.

## Placement

Align the shaft with Z and place the lower ring faces at Z = 0. The two staggered rows follow individual inner grooves and share one spherical outer track. The track center lies on the axis at half the bearing width. The assembly opens in the aligned position. Check the clearances to nearby parts separately at the required tilt.

## Change the size

1. Choose a bearing number in **Config Table** before making manual changes. Each row updates the rings, both ball rows and the cage together.
2. Open **Parameters → Named → Key Parameters**. In the **Expression** column, set `Bore` for the shaft, `OuterDiameter` for the housing and `Width` for the overall axial space. The row spacing and spherical track diameter follow these dimensions. Keep the proportions close to a preset to preserve the ring walls and ball clearances.
3. Confirm the changes and save a copy. Switching to another preset replaces the edited dimensions.

Use the separate seat tool on the same origin as the bearing. Set `SeatDiameter` to the outer ring diameter and `SeatDepth` to the desired shoulder position. A positive `DiameterAllowance` increases the pocket diameter by that amount.

The model uses fourteen balls per row and a steel cage for layout. Confirm actual fits, operating clearance and permitted angular displacement against the chosen bearing drawing.

## Rebuild

Run `python3 tools/cad/angular_bearings.py self-aligning-ball-bearing` from the repository root. Then run `python3 tools/render.py self-aligning-ball-bearing` to refresh the card.
