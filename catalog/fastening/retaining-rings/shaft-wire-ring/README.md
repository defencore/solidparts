# DIN 7993 A round wire snap ring for shafts

The default A20 ring fits a 20 mm shaft. Its 2 mm wire gives a 17.7 mm free inside diameter and an 18 mm seated inside diameter. The ring lies in the XY plane, with its bottom on Z = 0 and the opening toward +Y.

Choose a nominal shaft size in **Config Table**. In **Parameters → Named → Key Parameters**, set the **Expression** of `Installed` to `0` for the free ring or `1` for the ring expanded into its groove. Changing the size keeps the selected state.

- `ShaftDiameter` is the shaft size outside the groove.
- `WireDiameter` sets both the round wire section and axial thickness.
- `Preload` is the difference between the groove diameter and free inside diameter, in mm.
- `FreeGap` is the approximate end spacing in the free state.
- `GrooveRadius` describes the rounded shaft seat. Its value affects the calculated opening width.

The nominal groove depth is half the wire diameter. `GrooveDiameter` equals `ShaftDiameter - WireDiameter`. `GrooveWidth` is the calculated chord at the shaft surface, where the rounded groove meets the original diameter. For A20 this opening is about 2.19 mm at a 1.1 mm groove radius.

The installed model estimates the gap by preserving the wire centerline arc length. The centerline stays circular and the end faces stay parallel. Elastic distortion, tolerances and end finishing are omitted. Use the model for layout and check the actual ring and groove before manufacture.

Run `python3 tools/cad/wire_rings.py --form A` to rebuild and check all shaft sizes.
