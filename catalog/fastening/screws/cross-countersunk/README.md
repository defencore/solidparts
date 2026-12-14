# ISO 7046-1 · Cross recessed countersunk screw

The flat top lies at Z = 0. A 90° cone under the head seats the screw flush with the panel. The native model includes a helical metric coarse thread and a tapered type H cross recess.

## Edit in SolidCraft

Choose the size in **Config Table** before making manual changes. Each row updates the thread, head, drive and any included seat tool together. Reapplying a preset resets those dimensions.

In **Parameters → Named → Key Parameters**, edit the **Expression** column.

- `Length` measures the distance from the tip to the top face, including the head.
- Set `FullThread` to `1` for a thread along the entire straight shank. This tracks changes to `Length`.
- Set `FullThread` to `0` and enter `ThreadLength` in millimeters for a fixed extent from the tip. For example, enter `12 mm` on the M6 × 20 preset. `ThreadExtent` limits the result to the available shank.

The cone and rim share `HeadHeight`. Keep the height greater than half the difference between `HeadDiameter` and `Nominal`. `RecessSpan`, `RecessDepth` and `WingWidth` control the cross profile. The recess uses a simplified loft for assembly layout. Verify drive fit and tolerances against the actual fastener.

## Mounting

The seat tool combines a clearance hole and a 90° countersink. `SinkDiameter` measures the cone at the panel surface, beyond the cylindrical head rim. In the kit, reveal **CUT TOOL - Mounting seat**. Set `ThroughDepth` to suit the host and use **Combine → Cut** with the tool as the cutter. A separate tool is available for each nominal diameter.

Regenerate this family with `python3 tools/cad/cross_screws.py cross-countersunk` and refresh the card with `python3 tools/render.py cross-countersunk`.
