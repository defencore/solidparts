# Headless clevis pin · ISO 2340

The type B pin has two parallel holes for separate split pins. The pin extends from Z = 0 to Z = `Length`. Both holes run parallel to X. The model uses nominal dimensions and omits the small edge breaks around the holes.

## Set the size in SolidCraft

Choose a row in **Config Table** before adjusting the dimensions. Changing rows replaces manual settings. In **Parameters → Named → Key Parameters**, edit the **Expression** column in millimeters.

- `Diameter` sets the pin diameter and `Length` measures the full end-to-end length.
- `HoleDiameter` changes both split pin holes together.
- `EndDistance` measures from each end face to the nearest hole center. Keep at least the value specified by the matching size row.
- `Lead` sets the axial length of each 30° taper. Keep it shorter than `EndDistance - HoleDiameter / 2` so both holes stay on the cylindrical surface.

The spacing between hole centers is `Length - 2 * EndDistance`. At Ø6 × 20 mm, both holes are Ø1.6 mm and sit 3.2 mm from the ends. Their centers are 13.6 mm apart. Set `Length` to 24 mm to increase the spacing to 17.6 mm. Allow room for both retainers and any washers before saving a copy.

## Seat tool

The separate cutter creates the coaxial pivot bore in the fork and link. Set `ThroughDepth` to the desired cutting length and `Allowance` to the total change in bore diameter. Check fit and rotation against the actual pin.

Regenerate with `python3 tools/cad/iso_pins.py headless-clevis-pin` and `python3 tools/render.py headless-clevis-pin`.
