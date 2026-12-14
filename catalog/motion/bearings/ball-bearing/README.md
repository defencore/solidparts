# Ball bearing · 60 series

Open, single-row deep groove bearing with two steel races, steel balls and a bronze crown cage. Support a rotating shaft in a bored housing. Leave room for both rings to seat against their shoulders.

The balls roll between two curved tracks. A cage keeps them evenly spaced around the pitch circle.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

Use the inner ring bore for the shaft and the outer cylindrical face for the housing. Align the outside of each ring against its own shoulder. The rolling elements, crown cage, race grooves and running clearances are illustrative. The design represents a single purchased component with multiple independent solids. It has no motion constraints or load rating.

Check the actual envelope, fits and tolerances against the bearing drawing.

## Housing seat tool

Use `seats/<id>.sc` for the matching solid cutter. Place it on the same axis and
origin as the part and subtract it from the housing only. The default
`DiameterAllowance` is zero. Set this diametral offset to the required fit before
subtracting. Adjust `SeatDepth` to match the housing. The cutter removes a pocket matching the outer race. Provide a separate shaft opening and leave a shoulder for the outer race.

## Variants and verification

The default [model.sc](model.sc) uses bearing number 608. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `Width` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item ball-bearing` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `Width` after reopening each native document.
