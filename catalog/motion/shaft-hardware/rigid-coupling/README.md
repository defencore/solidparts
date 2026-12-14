# Rigid shaft coupling · Metric

Aluminum sleeve with matching shaft seats, a central stop and four tapped locking holes. Join two coaxial shafts of equal diameter where angular and radial alignment are fixed.

Each shaft seats against an internal shoulder. Two radial M4 set screws per side resist relative rotation.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

Insert the shafts from opposite ends, each to its stated seat depth. A 2 mm central land separates the seats. Two outside grooves mark the ends of that land. Align the flats with the +X and +Y taps. The M4 × 0.7 set screws are separate components. No elastic misalignment compensation is modeled.

## Variants and verification

The default [model.sc](model.sc) uses bore 8 mm. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `Length` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item rigid-coupling` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `Length` after reopening each native document.
