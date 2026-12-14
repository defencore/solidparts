# Pivot base · PIVOT.01.00.001

A steel pedestal with a raised thrust face, central pin seat and four recessed mounting holes. A through bore locates the pivot pin. A circular land carries the flanged bearing, with the base secured by M5 socket screws.

## Placement and parameters

The bearing land is at Z = 0 mm. Mount the underside at Z = −12 mm. The pattern uses a single counterbore and a 2 × 2 feature pattern. Set `plateLength`, `plateWidth` and `holeInset` to move the holes parametrically. Specify a compatible pin-retention fit before manufacture.

The default [SolidCraft model](model.sc) sets `pinDiameter` to 10 mm. Other sizes include [8 mm](variants/8mm.sc), [12 mm](variants/12mm.sc).

[Rebuild and verify this family](../../../../tools/cad/assembly.py) with `python3 tools/cad/assembly.py` from the repository root.
