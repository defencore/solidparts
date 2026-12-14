# Thin hex nut · ISO 4035

A low-profile steel nut for short thread projections and narrow gaps. Allow room for adjustment on threaded rods or for a second nut in a jam pair.

The thinner body accepts the same wrench as a regular nut but engages fewer threads.

## Placement and parameters

The default `model.sc` is M6. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Width`, `Height`, `Nominal`. The model includes the 6H helical thread, a lead-in at both ends and turned end chamfers. Edit `Height` for length and `Width` for wrench flats. When editing `Nominal` manually, also change the thread designation. Each listed configuration already matches the two.

Nominal dimensions are for CAD layout. Check the supplier drawing for limits, material grade and finish.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py thin-hex-nut` with SolidCraft CLI installed.

## Recessed installation

The optional `seats/` file is a negative tool for a hexagonal pocket and a concentric clearance hole. Its XY plane is the pocket floor. The nut shares its axis and wrench-flat orientation.

1. Place the tool with its upper face flush with the host surface. Set `ThroughDepth` long enough to cross the host below the pocket.
2. Adjust `PocketWidth` and `PocketDepth` for the manufacturing process. The defaults add 0.30 mm across the flats and 0.20 mm in depth. They are editable design allowances.
3. Use **Combine → Cut** with the host as target and **CUT TOOL - Mounting seat** as cutter. Place the matching nut at the tool origin and exclude the cutter from production exports.

The recess has sharp internal corners. Allow for tool radii or corner relief when machining.
