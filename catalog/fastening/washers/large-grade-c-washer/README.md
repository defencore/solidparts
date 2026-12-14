# Large grade C washer · ISO 7093-2

The washer sits on its lower face at Z = 0 with the bore along the Z axis. The M6 preset has an 18 mm outside diameter and a 6.6 mm hole. The 0.3 mm radial clearance lets the washer move slightly relative to the screw. Check that the rim still covers the slot at the ends of travel.

## Change the size in SolidCraft

Choose a screw size from M3 to M36 in **Config Table** before making custom edits. Selecting another row resets all three dimensions. Go to **Parameters → Named → Key Parameters** and edit the **Expression** column in millimeters.

- `Bore` sets the clearance hole diameter. For a centered screw, the clearance on each side is half the difference between the bore and the screw diameter.
- `Outer` sets the outside diameter. Keep it larger than `Bore` and check clearance to nearby features.
- `Height` sets the washer thickness. It starts at 1.6 mm for M6 and adds that amount to the clamped stack.

Save a copy after editing. The model uses nominal dimensions and plain edges. Check the purchased washer for actual dimensions, edge condition and finish.

Run `python3 tools/cad/iso_washers.py large-grade-c-washer` to regenerate and verify this series.
