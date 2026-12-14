# Nylon shoulder washer

The [M6 model](model.sc) has a 6.1 mm bore, an 8 mm sleeve and a 12.2 mm flange. Seat the flange against the panel at Z = 0 mm. The sleeve extends 4 mm along +Z, and the flange extends 2 mm toward −Z.

The flat-edge sleeve washers fit M3, M4, M5, M6 and M8 screws.

Edit `Bore`, `SleeveOD`, `Height`, `FlangeOD` and `Flange` in millimetres. The overall length is the sleeve height plus flange thickness. The [size list](item.yml) records both. The revolved profile has square corners and omits mold draft, tooling radii and compression.

Rebuild and check the native files with `python3 tools/cad/fasteners.py shoulder-washer`.
