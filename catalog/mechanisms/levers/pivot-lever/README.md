# Pivot lever · PIVOT.01.00.000

A rotary lever on a four-hole pedestal with a retained steel pin and a replaceable brass bearing. The base holds the pin still. The arm and bearing turn together around the pin while the bearing flange bears on the pedestal.

## Placement and parameters

Open the **One revolution** study or drive the **Pivot** joint. The origin is the center of the thrust face. At 0° the output eye is on +X. The mounting face lies at Z = −12 mm. Four M5 counterbores lie at X = ±20 mm, Y = ±14 mm.

The model has one rotational degree of freedom, a 0.10 mm diametral running clearance and 0.20 mm end float. Each published arm length was checked at 73 poses in 5° increments. Specify pin retention, lubrication, tolerances and load limits for the host machine.

The default [SolidCraft model](model.sc) sets `eyePitch` to 60 mm. Other sizes include [50 mm](variants/50mm.sc), [80 mm](variants/80mm.sc), [100 mm](variants/100mm.sc).

## Included components

- 1 × [PIVOT.01.00.001 Pivot base](../../lever-parts/pivot-base/README.md)
- 1 × [PIVOT.01.00.002 Headed pivot pin](../../lever-parts/pivot-pin/README.md)
- 1 × [PIVOT.01.00.010 Bushed lever](../../levers/pivot-rotor/README.md)

The assembly embeds editable geometry for every component. Use matching eye pitches for replacement parts.

[Rebuild and verify this family](../../../../tools/cad/assembly.py) with `python3 tools/cad/assembly.py` from the repository root.

## Example host assembly

Run this example from the directory containing this README. It creates an 80 × 60 × 10 mm host plate and transfers the four Ø5.5 mm mounting holes to it. The command inserts the default lever with its pedestal on the top face and turns the output arm 90°.

```sh
solidcraft-cli run mount.json --results --save mounted.sc
```

The [command script](mount.json) sets `structure` and `flexible` so the linked assembly keeps its nested bill of materials and working joints. Keep the source file alongside the example for future link updates. The final checks should report four two-layer mounting hole stacks, no overlapping bodies and an output eye centered at X = 0 mm, Y = 60 mm.
