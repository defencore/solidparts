# ISO 7045 · Cross recessed pan head screw

The rounded pan head sits above the panel. The flat underside lies at Z = 0, with the screw tip on the negative Z axis. The native model includes a helical metric coarse thread and a tapered type H cross recess.

## Edit in SolidCraft

Choose the size in **Config Table** before making manual changes. Each row updates the thread, head, drive and any included seat tool together. Reapplying a preset resets those dimensions.

In **Parameters → Named → Key Parameters**, edit the **Expression** column.

- `Length` measures the distance from the tip to the bearing face under the head.
- Set `FullThread` to `1` for a thread along the entire straight shank. This tracks changes to `Length`.
- Set `FullThread` to `0` and enter `ThreadLength` in millimeters for a fixed extent from the tip. For example, enter `12 mm` on the M6 × 20 preset. `ThreadExtent` limits the result to the available shank.

Use `CrownRadius` to change the curvature of the top, keeping it larger than half the head diameter. `RecessSpan`, `RecessDepth` and `WingWidth` control the cross profile. The recess uses a simplified loft for assembly layout. Verify drive fit and tolerances against the actual fastener.

## Mounting

The seat tool makes a straight clearance hole. The head remains proud of the panel. In the kit, reveal **CUT TOOL - Mounting seat**. Set `ThroughDepth` to suit the host and use **Combine → Cut** with the tool as the cutter. A separate tool is available for each nominal diameter.

Regenerate this family with `python3 tools/cad/cross_screws.py cross-pan-head` and refresh the card with `python3 tools/render.py cross-pan-head`.
