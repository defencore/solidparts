# Dowel pin · ISO 2338

A cylindrical steel locating pin with matching 15° lead-ins at both ends. Register mating plates, fixture blocks or removable covers.

The straight land locates the bore axes. The tapered ends guide the pin into the holes.

## Placement and parameters

The default `model.sc` is 6 mm × 20 mm. The axis is +Z and the lower end is at Z = 0 mm.
Use the variant IDs in [item.yml](item.yml) to find alternate files under `variants/`.

User parameters in millimetres are `Diameter`, `Lead`, `Height`. The nominal diameter models the h8 upper limit. Specify a mating hole tolerance for the required fit. Both 15° chamfers are included in the overall length.

Nominal dimensions are for CAD layout. Check the supplier drawing for limits, material grade and finish.

To rebuild the native files and run dimensional checks from the project root, run
`python3 tools/cad/hardware.py dowel-pin` with SolidCraft CLI installed.

## Bore placement

The optional `seats/` file is a cylindrical subtraction tool shared by all lengths of a given pin diameter. It starts at the pin origin and extends along +Z.

1. Place the tool coaxially with the pin. Its default `ThroughDepth` is 40 mm.
2. Adjust `Bore` to suit the mating fit. The default diameter is nominal and includes no extra allowance.
3. Use **Combine → Cut** with the host as target and **CUT TOOL - Mounting seat** as cutter. Exclude the cutter from production exports.
