# Flange nut · DIN 6923

The default [M6 model](model.sc) has a 10 mm hex and a 14.2 mm plain flange. Align the Z axis with the screw and seat the flange on the XY plane. Each [size](item.yml) includes its own modeled coarse thread.

The zinc-plated Class 10 series covers M5, M6, M8, M10 and M12.

The editable parameters are `Nominal`, `Width`, `Height`, `FlangeOD` and `Rim`. If you change the nominal diameter, also select the corresponding thread designation. The model uses a 6H internal thread and simplified transitions at the rim, crown and wrench flats. Coating thickness and markings are omitted.

Rebuild and check the native files with `python3 tools/cad/fasteners.py flange-nut`.
