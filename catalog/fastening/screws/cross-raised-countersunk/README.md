# ISO 7047 · Cross recessed raised countersunk screw

The 90° countersunk head seats with its rim at Z = 0. The rounded crown rises above this plane. Nominal length includes the countersink and excludes the crown. The native model includes a helical metric coarse thread and a tapered type H cross recess.

## Edit in SolidCraft

Choose the size in **Config Table** before making manual changes. Each row updates the thread, head, drive and any included seat tool together. Reapplying a preset resets those dimensions.

In **Parameters → Named → Key Parameters**, edit the **Expression** column.

- `Length` measures the distance from the tip to the plane of the rim below the rounded crown.
- Set `FullThread` to `1` for a thread along the entire straight shank. This tracks changes to `Length`.
- Set `FullThread` to `0` and enter `ThreadLength` in millimeters for a fixed extent from the tip. For example, enter `12 mm` on the M6 × 20 preset. `ThreadExtent` limits the result to the available shank.

Use `CrownRise` to change the projection. `HeadHeight` is the height below the rim. Their sum gives the nominal total head height before cutting the recess. `RecessSpan`, `RecessDepth` and `WingWidth` control the cross profile. The recess uses a simplified loft for assembly layout. Verify drive fit and tolerances against the actual fastener.

## Mounting

The seat tool combines a clearance hole and a 90° countersink. `SinkDiameter` measures the cone at the panel surface. Allow room for the crown above the panel. In the kit, reveal **CUT TOOL - Mounting seat**. Set `ThroughDepth` to suit the host and use **Combine → Cut** with the tool as the cutter. A separate tool is available for each nominal diameter.

Regenerate this family with `python3 tools/cad/cross_screws.py cross-raised-countersunk` and refresh the card with `python3 tools/render.py cross-raised-countersunk`.
