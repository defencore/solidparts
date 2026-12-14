# Bronze sleeve bearing

Use this oil-impregnated SAE 841 bushing to lay out a shaft and a cylindrical housing. Align the bore with the Z axis. The lower end is at Z = 0. The `Bore` and `Outside` parameters represent the nominal shaft and housing sizes. `Width` controls the length.

## Nominal sizes

| Shaft × housing × length (mm) | Native file |
| --- | --- |
| 8 × 12 × 12 | [Default](model.sc) |
| 8 × 12 × 20 | [Long](variants/d8-20.sc) |
| 10 × 14 × 10 | [Short](variants/d10-10.sc) |
| 10 × 14 × 16 | [Long](variants/d10-16.sc) |
| 12 × 16 × 20 | [20 mm](variants/d12-20.sc) |

This original layout model omits operating clearance, press-fit allowance and porosity. Edge breaks are illustrative. Confirm final fits against the engineering drawing.

Rebuild and check all five sizes with `python3 tools/cad/bearings.py bronze-sleeve-bearing`.
