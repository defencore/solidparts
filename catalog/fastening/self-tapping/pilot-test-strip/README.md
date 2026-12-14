# Pilot hole test strip

Print the strip in the same material and at the same layer height, wall count and orientation as the intended bosses. The supplied STL uses millimetres. Place its flat base on the print bed with the three open holes facing up.

Choose **Diameter** by measuring across the crests of the self-tapping screw. Start counting at the clipped corner. The bore diameters increase from **80%** to **82.5%** and **85%** of the screw diameter. Each hole has a 45° lead-in and a closed floor. The boss outside diameter is 2.25 times the screw diameter.

| Screw Ø (mm) | Clipped end (mm) | Centre (mm) | Far end (mm) | Hole depth (mm) |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 1.6 | 1.65 | 1.7 | 8 |
| 2.5 | 2 | 2.0625 | 2.125 | 10 |
| 3 | 2.4 | 2.475 | 2.55 | 12 |
| 3.5 | 2.8 | 2.8875 | 2.975 | 14 |
| 4 | 3.2 | 3.3 | 3.4 | 16 |

Check that the tip has room below the intended engagement. If needed, use a spacer matching the clamped part. Try the largest hole first with a fresh screw and turn by hand. Inspect the boss for cracking or splitting. Compare how each pilot grips and check the result on a sample of the actual part before use. Printer compensation can change or erase the difference between adjacent hole sizes.

## Change the test in SolidCraft

Choose a screw diameter in **Config Table** first. Under **Parameters**, adjust these dimensions in mm.

- `Nominal` sets the screw outside diameter and the footprint scale.
- `Depth` sets the blind hole depth including its entry chamfer. Each preset starts at four times the screw diameter.
- `Floor` sets the common base thickness. The default is 1.6 mm.
- `HoleOffset` shifts all three pilot diameters equally. Keep the bores above zero and below `Nominal`. A value of 0.05 mm increases each diameter by 0.05 mm.

Export an STL from the edited model to print your changes. The catalog STL keeps the original dimensions for its selected size.

## Regenerate

From the repository root, run `python3 tools/cad/pilot_test_strip.py` and `python3 tools/render.py pilot-test-strip`. The generator checks all three bores after switching configurations and editing parameters. It verifies that each binary STL has a closed mesh.
