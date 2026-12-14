# Planetary gear set

Drive the `Input` revolute joint in SolidCraft. The ring stays fixed as the sun rotates. Three planets spin on their own axes and orbit on a virtual carrier. The `Output` joint measures the carrier angle. For a 4:1 stage, 360° of input gives 90° of output in the same direction.

The design contains five steel gears. One shared planet definition drives all three placements. Use the carrier as a reference for the pin axes. Design the carrier plates, pins, bearings and housing separately.

## Configuration

Choose the module and sun tooth count in the library. `FaceWidth` controls all five gears. `SunBore` sets the input bore and `PlanetBore` sets all three planet bores. The first planet lies on +X. All axes are parallel to Z, with the bottom faces at Z = 0 mm.

Each planet has 18 teeth. The ring has 36 more teeth than the sun. With the ring fixed, the reduction ratio is `1 + ring teeth / sun teeth`. The three planet pins lie at 120° intervals on a circle of diameter `module × (sun teeth + 18)`. All teeth have a 20° pressure angle and a pitch-circle thickness reduction of `0.04 × module` per wheel.

## Regeneration

From the project root, run `python3 tools/cad/planetary.py` to rebuild all four models and their size records. The generator checks the envelope, bores and pin centers, then samples nine positions through one mesh cycle to verify orbital motion and check interference. It repeats the checks after increasing the face width and both bore diameters by 1 mm. Run `python3 tools/render.py planetary-gear-set` to refresh the image.

These are nominal layout models. Verify tooth geometry, clearance, supports and loading before manufacture.
