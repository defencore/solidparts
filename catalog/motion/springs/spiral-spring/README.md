# Flat spiral spring

The default spiral has five turns of 0.5 × 6 mm steel strip. It starts at a nominal 10 mm inside diameter and winds outward to a 30 mm outside diameter. The strip spans 6 mm along Z. Its inner end lies on the +X side.

## Editing the spring

Choose a row in **Config Table**. Each of the seven rows resets the five dimensions. For custom values use **Parameters → Named → Key Parameters** and edit the **Expression** cell.

- `StripThickness` sets the radial thickness and `StripWidth` sets the axial width.
- `InnerDiameter` sets the inner opening and `OuterDiameter` sets the outside envelope.
- `Turns` is unitless and accepts fractional values. Vary it to position the outer end relative to the inner end.

The radial pitch is `((OuterDiameter - InnerDiameter) / 2 - StripThickness) / Turns`. Keep it larger than the strip thickness. For the default size this gives 1.9 mm pitch and 1.4 mm radial clearance. Confirm with **OK** and save a copy.

## Geometry and scope

An Archimedean equation curve guides the rectangular sweep. The curve fit uses a 0.03 mm tolerance. The model shows the free strip for layout. Design the end anchors, barrel clearances and preload separately. Large changes may require fewer turns to stay within the native curve fitting limit.

Run `python3 tools/cad/shaped_springs.py` to build and verify both shaped spring families. Refresh this thumbnail with `python3 tools/render.py spiral-spring`.
