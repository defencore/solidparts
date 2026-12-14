# Headed clevis pin · ISO 2341

This type B pin has a transverse hole for a separate split pin. The underside of the head lies at Z = 0. The shank extends along +Z and the cross hole runs parallel to X. The layout uses nominal dimensions and omits the optional neck radius and small edge breaks at the hole.

## Size and placement

Choose a shank diameter and under-head length in **Config Table** before manual edits. Switching rows replaces the previous pin dimensions. In **Parameters → Named → Key Parameters**, edit the **Expression** fields in millimeters.

- `Diameter` sets the shank diameter. `Length` measures from the underside of the head to the tip.
- `HeadDiameter` and `HeadHeight` control the head envelope. Overall height is `Length + HeadHeight`.
- `HoleDiameter` sets the transverse hole. `EndDistance` measures from the tip to its center. Keep at least the end distance in the matching size row.
- `Lead` sets the axial length of the 30° tip taper. `HeadChamfer` sets the leg length of the 45° head bevel.

At Ø6 × 20 mm, the hole diameter is 1.6 mm and its center is 3.2 mm from the tip. The hole center is therefore 16.8 mm from the bearing face. Increasing `Length` moves the cross hole with the tip.

## Seat tool

Use the separate cutter for the coaxial pivot bores in the fork and link. Set `ThroughDepth` to the cut length and `Allowance` to the desired total diametral adjustment. Check the fit and free movement of the joint, then save a copy.

Regenerate with `python3 tools/cad/iso_pins.py clevis-pin`.
