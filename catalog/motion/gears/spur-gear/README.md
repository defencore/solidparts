# Spur gear

Steel involute gear with a raised hub, a parallel keyseat and six lightening holes. Pair two gears of the same module and pressure angle on parallel shafts.

The teeth transfer torque through their flanks. The speed ratio follows the inverse ratio of the tooth counts.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

Open **Parameters** in SolidCraft to change `Module`, `FaceWidth` and `Bore`. Enter 20, 24, 28 or 32 for `Teeth`. The **Configuration Table** restores complete sizes from this family. Each tooth profile is a fixed involute spline with a 0.04 mm tooth-thinning allowance at its original module. This allowance scales when you edit the module. Hub and keyseat dimensions are separate parameters.

For a pair of external gears at nominal center distance, add both pitch diameters and divide by two. A 20 and 32 tooth pair at module 2 has a nominal center distance of 52 mm. Seat the key along +X.

## Variants and verification

The default [model.sc](model.sc) uses teeth 20. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `FaceWidth` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item spur-gear` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `FaceWidth` after reopening each native document.

After generating the original wheels, run `python3 tools/cad/configure_pairs.py --item spur-gear --check` to add the native configuration tables and verify tooth count and size changes.
