# Bronze thrust washer

Seat the lower face of this SAE 841 bronze ring on the XY plane. Its shaft axis points along +Z. Edit `Bore`, `Outside` and `Width` to adjust the shaft size, outside diameter and axial thickness.

## Nominal sizes

| Shaft × outside diameter × thickness (mm) | Native file |
| --- | --- |
| 8 × 16 × 1.5 | [Default](model.sc) |
| 6 × 12 × 1.5 | [6 mm shaft](variants/d6.sc) |
| 10 × 18 × 1.5 | [10 mm shaft](variants/d10.sc) |
| 12 × 24 × 2 | [12 mm shaft](variants/d12.sc) |
| 15 × 30 × 2 | [15 mm shaft](variants/d15.sc) |

The model represents the washer as a solid ring with illustrative rim breaks. Check diametral clearance and allowable thrust against the design requirements. The material's porous structure is omitted.

Rebuild and check all five sizes with `python3 tools/cad/bearings.py bronze-thrust-washer`.
