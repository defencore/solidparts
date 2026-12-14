# Spherical plain bearing · GE series

The default GE20ES has a 20 mm bore, a 35 mm outer diameter and a 16 mm inner ring width. The inner and outer rings are separate solids with concentric spherical surfaces. Their axes coincide along Z. The inner ring starts at Z = 0.

## Set the dimensions in SolidCraft

Choose a bearing number in **Config Table** first. Switching rows replaces the five dimensions. Open **Parameters → Named → Key Parameters** and edit the **Expression** column in millimeters.

- `Bore` sets the pin diameter. `OuterDiameter` sets the housing diameter.
- `Width` sets the full axial span of the inner ring. `RingWidth` sets the width of the outer ring, which stays centered. For GE20ES the 12 mm outer ring sits 2 mm in from each end.
- `SphereDiameter` is the diameter of the inner ring’s convex surface. The mating surface follows with a small illustrative radial gap. Leave room for the bore and its chamfers at both ends of the sphere, and for the outer ring wall around the equator.

Confirm with **OK** and save a copy. Check the mating geometry after manual edits.

## Mounting and model scope

The seat tool uses `RingWidth` as the initial `SeatDepth`. Align the tool’s base with the outer ring face, offset by `(Width - RingWidth) / 2` from the inner ring face. Set `DiameterAllowance` for the required fit. Provide separate clearance for the pin and inner ring through the intended angular travel.

These layout models represent an aligned steel sliding pair. The gap, edge breaks and finish are illustrative. Ring splits, seals, lubrication grooves, oil holes and motion constraints are omitted. Verify clearances, fits and permissible tilt on the selected component drawing.

Run `python3 tools/cad/special_bearings.py spherical-plain-bearing` to regenerate the editable models and housing tools. Run `python3 tools/render.py spherical-plain-bearing` for the card image.
