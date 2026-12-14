# Rotary shaft seal

The [default seal](model.sc) fits a 20 mm shaft in a 35 mm housing bore. The spring faces +Z. The opposite face sits on the XY plane. Edit `Bore`, `Outer` and `Height` for the nominal shaft diameter, case diameter and overall width.

The three bodies represent the coated case, Buna-N lip and spring envelope. The lip and shell sections are illustrative, the spring is a smooth torus, and the model omits interference and deformation. Check the supplier drawing before specifying an installation.

The [size table](item.yml) lists the available housing bores and minimum housing widths for 12, 15, 20, 25 and 30 mm shafts.

Run `python3 tools/cad/seals.py` to regenerate and check the models.
