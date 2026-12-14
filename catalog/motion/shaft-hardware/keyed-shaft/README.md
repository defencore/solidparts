# Keyed rotary shaft

The shaft runs from the origin along +X. The keyway faces +Z and extends the entire length. To place a [rounded machine key](../rounded-key/README.md), translate its base to Z = `Diameter/2 - KeyDepth` and its midpoint to the chosen X position.

## Stock sizes

Dimensions are in millimeters. The keyway depth is measured from the nominal outside diameter.

| Shaft diameter × length | Keyway width × depth | SolidCraft |
| --- | --- | --- |
| 22 × 200 | 6 × 3.5 | [Default](model.sc) |
| 10 × 300 | 3 × 1.8 | [10 mm](variants/d10-300.sc) |
| 12 × 300 | 4 × 2.5 | [12 mm](variants/d12-300.sc) |
| 14 × 200 | 5 × 3 | [14 mm](variants/d14-200.sc) |
| 18 × 200 | 6 × 3.5 | [18 mm](variants/d18-200.sc) |

These original layout models assume a straight axis and a square-bottom slot. The end chamfers are editable modeling allowances. Check the engineering drawing for tolerances and corner radii. Change `Length` to represent a cut piece.

Run `python3 tools/cad/shafts.py --item keyed-shaft` from the project root to rebuild the files and check the envelope, slot floor and side faces before and after a 1 mm length change.
