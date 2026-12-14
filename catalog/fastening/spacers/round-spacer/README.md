# Round spacer · Metric

A turned aluminum sleeve with a straight clearance bore and deburred ends. Maintain a fixed distance between two plates on a shared screw.

A through screw passes freely through the sleeve. The annular end faces set the spacing.

## Placement and parameters

The default `model.sc` is M6 × 12 mm. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Bore`, `Outer`, `Height`, `EdgeBreak`. The revolved section controls both the outside diameter and the bore. Keep `EdgeBreak` below half the axial thickness and half the radial wall.

The catalog uses generic metric sizes. Check the supplier drawing before ordering.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py round-spacer` with SolidCraft CLI installed.
