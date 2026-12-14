# Drawn cup needle bearing · HK

This open-ended shell contains a caged row of needles. It has no inner ring. The lower face of the pressed cup lies at Z = 0 and the axis runs along +Z.

## Edit in SolidCraft

Select the HK code in **Config Table** first. For example, HK1212 has a 12 mm shaft envelope, 18 mm housing diameter and 12 mm width. Selecting a row resets those dimensions.

In **Parameters → Named → Key Parameters**, edit the **Expression** column in millimeters.

- `Bore` sets Fw, the diameter tangent to the insides of the needles. If the design includes a separate inner ring, use its raceway diameter.
- `OuterDiameter` sets the outside diameter of the drawn cup.
- `Width` sets the cup length, including both retaining lips.

Keep the outside diameter larger than the shaft envelope and check the section after custom changes. The needle diameter, pattern, windows and lips follow the three dimensions. The internal geometry and count are illustrative. Compare the shaft raceway, installed dimensions and housing fit with the purchased bearing before manufacture.

## Housing

The separate seat tool represents the outside of the cup. Select the same row, adjust `SeatDepth` for the housing and set `DiameterAllowance` for the diametral adjustment. Position the tool on the bearing axis, subtract it from the housing and provide the shaft opening separately.

Rebuild with `python3 tools/cad/radial_rollers.py drawn-cup-needle-bearing` and refresh the card with `python3 tools/render.py drawn-cup-needle-bearing`.
