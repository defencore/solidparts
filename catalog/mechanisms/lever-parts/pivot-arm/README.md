# Slotted lever arm · PIVOT.01.00.011

A machined aluminum link with a deep pivot hub, a relieved web and a raised output eye. The offset between the two bores sets the lever radius. The central slot follows that distance as the eye moves.

## Placement and parameters

Set `eyePitch` to change the pivot-to-eye distance. The lightening slot and output boss follow that parameter. The hub starts at Z = 2 mm to accommodate the bearing flange. A 14.12 mm seat accepts a 14 mm bushing with a nominal 0.06 mm radial gap for retaining compound.

The default [SolidCraft model](model.sc) sets `eyePitch` to 60 mm. Other sizes include [50 mm](variants/50mm.sc), [80 mm](variants/80mm.sc), [100 mm](variants/100mm.sc).

[Rebuild and verify this family](../../../../tools/cad/assembly.py) with `python3 tools/cad/assembly.py` from the repository root.
