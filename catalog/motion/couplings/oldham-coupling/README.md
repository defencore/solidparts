# Oldham coupling

Two aluminum hubs drive a separate acetal disc through perpendicular tongues. The default input bore is 8 mm at Z = 0. The output bore is 10 mm at the opposite end. The three bodies share the Z axis in their centered position.

## Adjust the fit in SolidCraft

Select the bore pair in **Config Table**. Open **Document Settings → Parameters** to change `InputBore`, `OutputBore`, `Outside` or `Length`. Both hubs follow the overall length. Keep the shafts out of the sliding region by limiting insertion to `HubLength - TongueHeight` from each end.

`Gap` controls the axial separation between the disc and hub faces. `SideClearance` applies to each side of each tongue. The two M4 locking holes carry thread designations. Screws and motion constraints are omitted.

## Regenerate

Run `python3 tools/cad/couplings.py oldham-coupling` from the project root to rebuild the native files and check the three bodies for interference at each catalog size.
