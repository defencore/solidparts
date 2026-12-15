# Conical compression spring

The default spring has 1.6 mm wire, five turns and a nominal free length of 24 mm. The broad end sits at Z = 0. The coil narrows toward +Z. Its 20 mm base and 10 mm tip are mean diameters. The outside diameter at the base is 21.6 mm and the opening at the tip is 8.4 mm.

## Editing the spring

Choose a row in **Config Table** first. Each of the seven rows sets all five dimensions. To change an individual value, open **Parameters → Named → Key Parameters** and edit the **Expression** cell.

- `WireDiameter` sets the circular section.
- `LargeDiameter` and `SmallDiameter` set the two end diameters at the wire centerline. Keep the smaller diameter larger than the wire.
- `FreeLength` sets the nominal overall length along the Z axis.
- `Turns` is unitless and accepts fractional turns. A quarter turn changes the direction of the tip by 90°.

Check the free pitch with `(FreeLength - WireDiameter) / Turns`. Leave clearance between consecutive turns. Confirm with **OK** and save a copy. If a large change exceeds the native curve fitting limit, reduce the number of turns or the size.

## Geometry and scope

A 3D equation curve sets the radius and height continuously. A circular sweep follows it with plain open ends. The curve fit uses a 0.03 mm tolerance. The spring represents its unloaded layout. Ground ends, compressed height, spring rate and fatigue life require separate design work.

Run `python3 tools/cad/shaped_springs.py` to build and verify both shaped spring families. Refresh this thumbnail with `python3 tools/render.py conical-spring`.
