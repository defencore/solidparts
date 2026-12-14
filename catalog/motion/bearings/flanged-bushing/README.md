# Flanged bushing · Metric

Machined bronze sleeve with a thrust flange, a radial oil port and an internal distribution groove. Guide a shaft through a plate where the sleeve also needs an axial stop.

The bore supports sliding contact. The flange bears against the housing face while the internal groove distributes lubricant.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

Seat the underside of the flange on the housing face. Align the oil passage with the feed on the +X side of the sleeve. The bronze density of 8.8 g/cm³ is a modeling assumption. The sleeve OD and shaft size are nominal. Allow for the intended housing fit and running clearance.

## Housing seat tool

Use `seats/<id>.sc` for the matching solid cutter. Place it on the same axis and
origin as the part and subtract it from the housing only. The default
`DiameterAllowance` is zero. Set this diametral offset to the required fit before
subtracting. Adjust `SeatDepth` to match the housing. The cutter creates a flush flange recess above the sleeve seat. For an exposed flange, suppress the flange pocket and reduce the cutter to the sleeve only.

## Variants and verification

The default [model.sc](model.sc) uses bore 12 mm. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `Length` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item flanged-bushing` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `Length` after reopening each native document.
