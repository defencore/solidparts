# Countersunk screws · ISO 10642

A recessed hex socket drives the 90° cone into the matching seat. The modeled cylindrical rim uses the ISO maximum for M3 and M4 and twice the nominal diameter for M5 to M10.

## Geometry and dimensions

All dimensions are in millimeters. The screw axis is Z and the tip points along −Z. Z = 0 is the flush top of the screw. Place it on the outer face of the host. The matching 90° sink uses the theoretical diameter at that face. For M6, the cone extends to 13.44 mm at the face even though the modeled rim measures 12 mm.

The native model uses steel and a right-hand, single-start ISO metric coarse thread, with a modeled helix, runout and tip chamfer. The nominal thread length is capped at twice the nominal diameter plus 12 mm and trimmed to the available shank.

## Native configuration

Open **Display Configuration Table** in SolidCraft to select a size from M3 to M10. Each file starts on the downloaded size. The second row demonstrates a shorter, fixed thread. Rows cover ISO 10642 and DIN 7991. The head and socket dimensions change with the standard, and the kit updates its 90° countersink to match.

In **Change Parameters**, the favorites `Length` and `ThreadLength` accept millimeters. `Length` measures the screw including the head. The thread starts at the tip. Replace the `ThreadLength` expression with a value such as `10 mm` to keep that length fixed when editing `Length`. The modeled thread ends at the available cylindrical shank. Activate a standard row to restore automatic sizing.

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
