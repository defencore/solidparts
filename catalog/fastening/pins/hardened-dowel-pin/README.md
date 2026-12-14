# Hardened dowel pin · ISO 8734

Type A through-hardened steel pin with a nominal m6 cylindrical land and two plain 15° leads. The layout uses the nominal diameter. Choose the hole fits for the actual mating parts.

## Size and placement

Choose an outside diameter and overall length in **Config Table** before manual edits. A new row replaces the previous pin dimensions. In **Parameters → Named → Key Parameters**, edit the **Expression** fields in millimeters.

- `Diameter` controls the straight locating land.
- `Length` measures the entire pin from Z = 0 toward +Z.
- `Lead` measures each tapered end along the axis. The straight land is `Length - 2 * Lead`.

The default Ø6 × 20 mm pin has two 1.2 mm leads and a 17.6 mm land. The optional crowned and dimpled ends are omitted.

## Seat tool

Position the separate cutter on the bore axis. Set `ThroughDepth` to the required cut length along +Z. `Allowance` changes the entire bore diameter, with zero as the nominal starting value. Subtract the cutter from the host and save a copy.

Regenerate with `python3 tools/cad/iso_pins.py hardened-dowel-pin`.
