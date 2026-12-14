# Hex standoff · Metric

A brass hexagonal support with a continuous female thread. Separate stacked circuit boards or mount a panel above a chassis.

Screws enter from either end. The length between the two seating faces sets the gap.

## Placement and parameters

The default `model.sc` is M3 × 12 mm. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Width`, `Height`, `Nominal`. The model includes the 6H helical thread, a lead-in at both ends and turned end chamfers. Edit `Height` for length and `Width` for wrench flats. When editing `Nominal` manually, also change the thread designation. Each listed configuration already matches the two.

The catalog uses generic metric sizes. Check the supplier drawing before ordering.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py hex-standoff` with SolidCraft CLI installed.
