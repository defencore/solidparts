# DIN 7993 B round wire snap ring for bores

The default B20 ring fits a 20 mm bore. Its 2 mm wire gives a 22.3 mm free outside diameter and a 22 mm seated outside diameter. The ring lies in the XY plane, with its bottom on Z = 0 and the opening toward +Y.

Choose a nominal bore size in **Config Table**. In **Parameters → Named → Key Parameters**, set the **Expression** of `Installed` to `0` for the free ring or `1` for the ring compressed into its groove. Changing the size keeps the selected state.

- `BoreDiameter` is the housing bore outside the groove.
- `WireDiameter` sets both the round wire section and axial thickness.
- `Preload` is the difference between the free outside diameter and groove diameter, in mm.
- `FreeGap` is the approximate end spacing in the free state.
- `GrooveRadius` describes the rounded housing seat. Its value affects the calculated opening width.

The nominal groove depth is half the wire diameter. `GrooveDiameter` equals `BoreDiameter + WireDiameter`. `GrooveWidth` is the calculated chord at the bore surface, where the rounded groove meets the original diameter. For B20 this opening is about 2.19 mm at a 1.1 mm groove radius.

The installed model estimates the gap by preserving the wire centerline arc length. The centerline stays circular and the end faces stay parallel. Elastic distortion, tolerances and end finishing are omitted. Use the model for layout and check the actual ring and groove before manufacture.

Run `python3 tools/cad/wire_rings.py --form B` to rebuild and check all bore sizes.
