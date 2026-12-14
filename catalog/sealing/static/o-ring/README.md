# Buna-N O-ring

The [default ring](model.sc) is 10 mm ID × 2 mm section. The XY plane touches the bottom of the free ring. Change `Bore` for the inside diameter and `Height` for the cord diameter. The major radius adjusts to keep the bore unchanged. No squeeze or stretch is applied.

The [size table](item.yml) covers 6–20 mm inside diameters in both 1.5 and 2 mm cross sections. The material is 50A nitrile rubber.

Run `python3 tools/cad/seals.py` to regenerate the models and check the free volume and bounds.
