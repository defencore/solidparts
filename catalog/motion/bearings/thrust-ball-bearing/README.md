# Thrust ball bearing

Align the shaft with +Z. The bottom steel washer starts at Z = 0 and the upper washer ends at Z = `Width`. The bronze cage and its balls are separate solid bodies. Hide the upper washer to inspect the ball pockets and raceways.

## Nominal sizes

| Shaft × outside diameter × thickness (mm) | Native file |
| --- | --- |
| 8 × 16 × 5 | [Default](model.sc) |
| 5 × 12 × 4 | [5 mm shaft](variants/d5.sc) |
| 6 × 14 × 5 | [6 mm shaft](variants/d6.sc) |
| 7 × 17 × 6 | [7 mm shaft](variants/d7.sc) |
| 9 × 20 × 7 | [9 mm shaft](variants/d9.sc) |

This original model uses nominal `Bore`, `Outside` and `Width` dimensions. The ball count, internal geometry, race profiles, chamfers and clearances illustrate the mechanism. Confirm individual washer fits against the engineering drawing. The file contains no joints or load ratings.

Rebuild and check all five sizes with `python3 tools/cad/bearings.py thrust-ball-bearing`.
