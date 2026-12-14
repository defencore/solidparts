# Hex head bolts · ISO 4017

An external wrench engages the six flats. A conical cut trims the upper corners and a circular land bears on the host. Leave space around the head for the tool.

## Geometry and dimensions

All dimensions are in millimeters. The screw axis is Z and the tip points along −Z. Z = 0 is the underside of the bearing land. Place it on the outer face of the host. The seat tool creates a straight clearance hole.

The native model uses steel and a right-hand, single-start ISO metric coarse thread, with a modeled helix, runout and tip chamfer. The thread runs up to the head with a short runout.

## Native configuration

Open **Display Configuration Table** in SolidCraft to select a size from M3 to M10. Each file starts on the downloaded size. The second row demonstrates a shorter, fixed thread. ISO 4017 and DIN 933 rows have full threads. ISO 4014 and DIN 931 rows use partial threads where the shank allows. The M10 wrench size is 16 mm for the ISO rows and 17 mm for the DIN rows.

In **Change Parameters**, the favorites `Length` and `ThreadLength` accept millimeters. `Length` measures the screw from the underside of the head. The thread starts at the tip. Replace the `ThreadLength` expression with a value such as `10 mm` to keep that length fixed when editing `Length`. The modeled thread ends at the available cylindrical shank. Activate a standard row to restore automatic sizing.

Use a table row to change diameter so the head, drive and seat resize together. Confirm tolerances, thread fit and bearing conditions against supplier drawings before manufacture.

## Reuse in a project

- `model.sc` is the M6 × 20 default. Each other screw is in `variants/`.
- `seats/m6.sc` is the M6 seat tool alone. Each thread size has its own tool, with a default through depth of 40 mm.
- `kits/m6-20.sc` combines the screw and its hidden seat tool in one file. The tool follows `Length` by default. Kits use the same size IDs as the variant list in `item.yml`.

1. Open the kit and position both bodies together on the hole axis. Show **CUT TOOL - Mounting seat** in the browser.
2. Ensure `ThroughDepth` reaches through the intended host. Change this parameter independently if required.
3. Use **Combine → Cut** with the host as the target and the seat tool as the only cutter. Retain the screw. The tool creates clearance geometry only. Create threads in the receiving part separately.
4. Consume the tool or exclude it from mass, interference and manufacturing exports. Its overlap with the screw is intentional.

After rebuilding the [native models](../../../../tools/cad/screws.py), run `python3 tools/cad/configure_screws.py` from the repository root to restore the [configuration tables](../../../../tools/cad/configure_screws.py).
