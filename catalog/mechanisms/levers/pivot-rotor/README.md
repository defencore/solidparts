# Bushed lever · PIVOT.01.00.010

A lightened link and a flanged plain bearing combined into one rigid, reusable rotor. The bearing is held in the hub. Its flange provides a thrust face below the arm and its bore guides rotation on the shaft.

## Placement and parameters

The lower face of the bearing is at Z = 0 mm. The output eye is centered at Z = 8 mm. The two child components are rigidly joined. When using the rotor alone, define the external revolute joint at the origin along +Z. Allow for a retaining film of 0.06 mm radially in the arm seat.

The default [SolidCraft model](model.sc) sets `eyePitch` to 60 mm. Other sizes include [50 mm](variants/50mm.sc), [80 mm](variants/80mm.sc), [100 mm](variants/100mm.sc).

## Included components

- 1 × [PIVOT.01.00.011 Slotted lever arm](../../lever-parts/pivot-arm/README.md)
- 1 × [PIVOT.01.00.012 Flanged pivot bushing](../../lever-parts/pivot-bushing/README.md)

The assembly embeds editable geometry for every component. Use matching eye pitches for replacement parts.

[Rebuild and verify this family](../../../../tools/cad/assembly.py) with `python3 tools/cad/assembly.py` from the repository root.
