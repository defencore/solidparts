# Woodruff key · DIN 6888

The key runs along X with its thickness centered on Y = 0. The lowest point of the circular seat is at the origin. The cylinder axis runs parallel to Y at Z = `KeywayDiameter/2`. The flat top lies at Z = `Height`.

## Sizes

The diameter refers to the circular keyway. Dimensions are in millimeters.

| Width × diameter × height | SolidCraft |
| --- | --- |
| 5 × 19 × 7.5 | [Default](model.sc) |
| 3 × 10 × 3.7 | [3 × 10](variants/w3-d10.sc) |
| 3 × 13 × 5 | [3 × 13](variants/w3-d13.sc) |
| 4 × 16 × 6.5 | [4 × 16](variants/w4-d16.sc) |
| 6 × 25 × 10 | [6 × 25](variants/w6-d25.sc) |

The original model derives its chord as `2 × sqrt(Height × (KeywayDiameter − Height))`. The displayed chord is rounded to three decimal places. The side chamfers are illustrative. Check width tolerances and the required pocket depth before machining.

Run `python3 tools/cad/shafts.py --item woodruff-key` from the project root to rebuild the files and check the circular seat and envelope before and after a 1 mm width change.
