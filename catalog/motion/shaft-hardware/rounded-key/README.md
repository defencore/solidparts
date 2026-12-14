# Rounded machine key · DIN 6885

The key runs along X, centered on X = 0 and Y = 0. Its bottom sits at Z = 0. The plan is a constrained slot with end radii of half the width. The default height follows `Width`. To position the key in a [keyed shaft](../keyed-shaft/README.md), align its base with the keyway floor.

## Sizes

Each model contains one carbon steel key. Dimensions are nominal and given in millimeters.

| Width × height × length | SolidCraft |
| --- | --- |
| 6 × 6 × 22 | [Default](model.sc) |
| 3 × 3 × 20 | [3 × 20](variants/w3-20.sc) |
| 4 × 4 × 18 | [4 × 18](variants/w4-18.sc) |
| 5 × 5 × 22 | [5 × 22](variants/w5-22.sc) |
| 6 × 6 × 32 | [6 × 32](variants/w6-32.sc) |

These original models use an editable rim chamfer. The actual width and height may fall below nominal within the specified tolerance. Confirm keyway fit against the current drawings.

Run `python3 tools/cad/shafts.py --item rounded-key` from the project root to rebuild the files and check both round ends, the sketch constraints and the envelope before and after a 1 mm length change.
