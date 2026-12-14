# Flat washer · ISO 7089

A normal-series steel washer with a plain clearance bore. Place under a screw head or nut to protect the bearing surface.

The annular face spreads the load. Its thickness adds to the clamped stack.

## Placement and parameters

The default `model.sc` is M6. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Bore`, `Outer`, `Height`, `EdgeBreak`. The revolved section controls both the outside diameter and the bore. Keep `EdgeBreak` below half the axial thickness and half the radial wall.

Nominal dimensions are for CAD layout. Check the supplier drawing for limits, material grade and finish.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py flat-washer` with SolidCraft CLI installed.
