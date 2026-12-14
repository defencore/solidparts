# Tapered roller bearing · 302 series

Choose a number from 30203 through 30220 for shafts from 17 to 100 mm. The initial 30205 assembly has a 25 mm bore, 52 mm outside diameter and 16.25 mm overall width. The cone is 15 mm wide and the cup is 13 mm wide.

## Edit in SolidCraft

Choose the bearing number in **Config Table** before editing. Applying a row restores its five boundary dimensions. In **Parameters → Named → Key Parameters**, edit the **Expression** field in millimeters.

- `Bore` sets shaft diameter d. `OuterDiameter` sets housing diameter D.
- `Width` sets the assembled width T from the cup datum at Z = 0 to the large face of the cone.
- `ConeWidth` sets B. The inner ring spans Z = T − B through Z = T.
- `CupWidth` sets C. The outer ring spans Z = 0 through Z = C.

Keep the ring widths in proportion to T so both tapered tracks overlap the rollers. Use **OK** and save a copy after edits. Check for interference if moving outside the table.

## Housing

The separate seat tool uses the same origin and axis. Choose the same bearing number on the tool. The initial `SeatDepth` equals C. Adjust `DiameterAllowance` for diametral fit and subtract the tool from the housing. Provide a separate opening for the shaft and clearance for the cone.

The cup, cone, cage and fourteen tilted rollers are independent solids. The internal contact angles, cage windows, edge breaks and gaps are illustrative. Use the actual bearing drawing for tolerances, shoulder geometry and assembly settings.

## Rebuild

From the project root, run `python3 tools/cad/tapered_rollers.py` and then `python3 tools/render.py tapered-roller-bearing`.
