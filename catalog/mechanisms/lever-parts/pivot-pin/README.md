# Headed pivot pin · PIVOT.01.00.002

A stainless steel pivot pin with a broad retaining head, a cylindrical journal and a chamfered lead. The lower journal seats in the fixed base. The head limits lift and the plain bearing rotates on the upper journal.

## Placement and parameters

The tip is at Z = −11.7 mm. The underside of the head is at Z = 14.2 mm. The head position follows `flangeThickness`, `bearingLength` and `endPlay`. Select the same nominal diameter for the base and bearing. This model represents the nominal journal. Specify the retention process separately.

The default [SolidCraft model](model.sc) sets `pinDiameter` to 10 mm. Other sizes include [8 mm](variants/8mm.sc), [12 mm](variants/12mm.sc).

[Rebuild and verify this family](../../../../tools/cad/assembly.py) with `python3 tools/cad/assembly.py` from the repository root.
