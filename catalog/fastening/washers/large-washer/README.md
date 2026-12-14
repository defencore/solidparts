# Large flat washer · ISO 7093-1

A large-series stainless washer with a wide contact face. Cover a slot in a bracket or distribute a fastener load on a thin panel.

The large outside diameter increases the contact area while retaining a standard clearance bore.

## Placement and parameters

The default `model.sc` is M6. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Bore`, `Outer`, `Height`, `EdgeBreak`. The revolved section controls both the outside diameter and the bore. Keep `EdgeBreak` below half the axial thickness and half the radial wall.

Nominal dimensions are for CAD layout. Check the supplier drawing for limits, material grade and finish.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py large-washer` with SolidCraft CLI installed.
