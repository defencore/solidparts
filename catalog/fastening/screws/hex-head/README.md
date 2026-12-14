# Hex head bolts · ISO 4017

An external wrench engages the six flats. A conical cut trims the upper corners and a circular land bears on the host. Leave space around the head for the tool.

## Geometry and dimensions

All dimensions are in millimeters. The screw axis is Z and the tip points along −Z. Z = 0 is the underside of the bearing land. Place it on the outer face of the host. The seat tool creates a straight clearance hole.

The native model uses steel and a right-hand, single-start ISO metric coarse thread, with a modeled helix, runout and tip chamfer.

## Native configuration

Each file opens at the downloaded size. The table covers M3 to M10. The second row demonstrates a shorter, fixed thread. ISO 4017 and DIN 933 rows have full threads. ISO 4014 and DIN 931 rows use partial threads where the shank allows. The M10 wrench size is 16 mm for the ISO rows and 17 mm for the DIN rows.

Choose a size in **Config Table** first. Activating a row resets the dimensions and thread settings to that row’s values. Then open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` measures the distance from the bearing face under the head to the tip in millimeters.
- Set `FullThread` to `1` to thread the entire available straight shank. The thread follows changes to `Length`.
- Set `FullThread` to `0` for a partial thread. Enter `ThreadLength` in millimeters, measured from the tip toward the head. For example, enter `10 mm` for a 10 mm thread on a 20 mm screw. SolidCraft limits the modeled thread to the available straight shank.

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
