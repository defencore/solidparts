# Spur gear

Steel involute gear with a raised hub, a parallel keyseat and six lightening holes. Pair two gears of the same module and pressure angle on parallel shafts.

The teeth transfer torque through their flanks. The speed ratio follows the inverse ratio of the tooth counts.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

Select a module, tooth count, bore and face width before insertion. The involute spline comes from the native SolidCraft gear command. Its points are fixed to preserve the profile. Edit Module, FaceWidth, Bore, HubHeight and keyseat parameters in SolidCraft. The generated tooth is 0.04 mm thinner at the pitch circle. This allowance scales with later edits to Module. Regenerate in tools/cad/motion.py for other tooth counts.

For a pair of external gears at nominal center distance, add both pitch diameters and divide by two. A 20 and 32 tooth pair at module 2 has a nominal center distance of 52 mm. Seat the key along +X.

## Variants and verification

The default [model.sc](model.sc) uses teeth 20. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `FaceWidth` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item spur-gear` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `FaceWidth` after reopening each native document.
