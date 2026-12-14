# Partially threaded hex bolt · ISO 4014

The under-head plane is Z = 0. The plain shank and threaded end extend toward negative Z. Use the shank to pass through the clamped parts. Check that the nut can tighten before reaching the thread runout.

Choose a size in **Config Table** before making edits. Each row sets the nominal diameter, head, length, thread length and any included clearance tool. The starting M6 × 30 bolt has 18 mm of thread and 12 mm between the bearing face and the nominal start of the thread.

In **Parameters → Named → Key Parameters**, edit the **Expression** column.

- `Length` measures from the bearing face to the tip in mm.
- `FullThread = 0` keeps `ThreadLength` fixed when changing the grip length. Measure thread length from the tip.
- `FullThread = 1` extends the thread to the neck fillet. This produces a custom bolt. For a stock fully threaded hex screw, select ISO 4017 in the catalog.
- `ThreadExtent` shows the calculated length. The partial setting stays available when switching modes.

In the kit, reveal **CUT TOOL - Mounting seat** and use **Combine → Cut** on the receiving part. The tool follows the bolt length. Set `ThroughDepth` explicitly for a different plate thickness. The separate clearance cutter has its own diameter table.

The presets use nominal geometry with coarse threads. Verify actual thread runout, tolerances and clearances against the chosen bolt. Regenerate with `python3 tools/cad/hex_bolts.py` after building the ISO 4017 templates.
