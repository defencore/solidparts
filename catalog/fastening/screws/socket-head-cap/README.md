# Socket head cap screws · ISO 4762

A hex key drives a cylindrical head with a beveled rim, a socket lead-in and an under-head fillet.

## Geometry and dimensions

All dimensions are in millimeters. The screw axis is Z and the tip points along −Z. Z = 0 is the flat underside of the head. For a recessed installation, place the top of the host at Z = `BoreDepth`. The screw seats on the counterbore floor. For an M6 seat the head sits 0.4 mm below the top of the host.

The native model uses steel and a right-hand, single-start ISO metric coarse thread, with a modeled helix, runout and tip chamfer. The nominal thread length is capped at twice the nominal diameter plus 12 mm and trimmed to the available shank.

Change `Length` in SolidCraft to move the tip relative to the bearing face. To change thread size, load a matching variant so the head, drive and seating dimensions stay consistent. The nominal geometry serves assembly design. Confirm tolerances, thread fit and bearing conditions against supplier drawings before manufacture.

## Reuse in a project

- `model.sc` is the M6 × 20 default. Each other screw is in `variants/`.
- `seats/m6.sc` is the M6 seat tool alone. Each thread size has its own tool, with a default through depth of 40 mm.
- `kits/m6-20.sc` combines the screw and its hidden seat tool in one file. The tool follows `Length` by default. Kits use the same size IDs as the variant list in `item.yml`.

1. Open the kit and position both bodies together on the hole axis. Show **CUT TOOL - Mounting seat** in the browser.
2. Ensure `ThroughDepth` reaches through the intended host. Change this parameter independently if required.
3. Use **Combine → Cut** with the host as the target and the seat tool as the only cutter. Retain the screw. The tool creates clearance geometry only. Create threads in the receiving part separately.
4. Consume the tool or exclude it from mass, interference and manufacturing exports. Its overlap with the screw is intentional.

See the [native generator](../../../../tools/cad/screws.py) for the dimension tables and model checks.
