# Split spring washer · DIN 127 B

A split ring with a rectangular section and two raised ends, shown in the free state. Use to check space around a fastener in existing assemblies that specify this washer.

The shallow helix flattens as the joint closes. The model records both free and flat heights.

## Placement and parameters

The default `model.sc` is M6. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Bore`, `Thickness`, `Band`, `Height`. The section follows 0.975 of a turn in the free state. Edit `Height` to check compression. Use the section thickness for the fully flat stack. The model does not calculate spring force or resistance to loosening.

Nominal dimensions are for CAD layout. Check the supplier drawing for limits, material grade and finish.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py spring-washer` with SolidCraft CLI installed.
