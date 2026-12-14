# Slotted spring pin · DIN 7346

The [default pin](model.sc) fits a nominal 6 mm bore. The model starts at Z = 0 mm and extends 20 mm along +Z. The slot opens toward +X. The [size list](item.yml) gives the corresponding nominal bore and wall thickness.

These light-duty spring steel pins come in nominal diameters of 4, 5, 6, 8 and 10 mm.

`Diameter` represents the installed diameter. `Height` sets the overall length and `Wall` sets the radial wall thickness. The editable `Slot` defaults to 80% of the wall thickness. The gap and end tapers are illustrative. The design omits free-state expansion and spring deformation.

Rebuild and check the native files with `python3 tools/cad/fasteners.py slotted-spring-pin`.
