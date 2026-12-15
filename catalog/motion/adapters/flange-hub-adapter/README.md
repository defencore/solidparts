# Flange hub adapter

The default hub has an 8 mm through bore and a 40 mm flange. Four 4.5 mm clearance holes lie on a 30 mm bolt circle. The flat mounting face lies at Z = 0. The raised hub extends along +Z with an M4 set-screw hole facing +Y.

## Adjust the fit in SolidCraft

Select a shaft size in **Config Table**. Open **Document Settings → Parameters** to change `Bore`, the hub diameter `Outside` or `Length`. The latter includes `FlangeThickness`.

`BoltCircle` places the hole centers midway between the hub and the outer rim. Replace that expression with a fixed diameter to match a wheel. After adjusting `BoltHole` or `FlangeDiameter`, check clearance for the screw heads against the raised hub. The model omits fasteners.

## Regenerate

Run `python3 tools/cad/couplings.py flange-hub-adapter` from the project root to rebuild and check the native files.
