# Needle thrust bearing

Align +Z with the shaft. The rollers sit between Z = 0 and Z = `Width`. This model includes the steel cage and individual radial rollers. Budget additional space for separate race washers when required.

## Nominal sizes

| Shaft × outside diameter × thickness (mm) | Native file |
| --- | --- |
| 15 × 28 × 2 | [Default](model.sc) |
| 10 × 24 × 2 | [10 mm shaft](variants/d10.sc) |
| 12 × 26 × 2 | [12 mm shaft](variants/d12.sc) |
| 17 × 30 × 2 | [17 mm shaft](variants/d17.sc) |
| 20 × 35 × 2 | [20 mm shaft](variants/d20.sc) |

This original model uses nominal `Bore`, `Outside` and `Width` dimensions. Roller count and length, cage windows, edge breaks and internal clearances are illustrative. The file contains no joints or load ratings. Verify fits and race surfaces against the engineering drawing.

Rebuild and check all five sizes with `python3 tools/cad/bearings.py needle-thrust-bearing`.
