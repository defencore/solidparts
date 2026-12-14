# Heavy-duty slotted spring pin · ISO 8752

The model represents the pin installed in a nominal H12 hole. The pin axis runs from Z = 0 toward +Z. The slot opens toward +X. The actual free diameter is larger and varies by size. This static layout omits spring deflection and contact forces.

## Size and placement

Choose the nominal diameter and length in **Config Table** before manual edits. Switching rows replaces the pin dimensions. In **Parameters → Named → Key Parameters**, edit the **Expression** fields in millimeters.

- `Diameter` sets the installed outside diameter and `Length` includes both tapered ends.
- `Wall` sets the radial wall thickness. At Ø6 mm the 1.2 mm wall leaves a 3.6 mm bore.
- `Slot` sets the installed gap. The model starts at one quarter of the wall thickness as an illustration. Use the gap measured on the actual part for clearance checks.
- `Lead` controls the axial length of both tapers. Each row uses the midpoint of the chamfer range. The model uses half the wall thickness for radial relief.

## Seat tool

Position the separate bore cutter on the pin axis. Set `ThroughDepth` for the host part and use `Allowance` for a total adjustment to the hole diameter. Check the actual hole limits before fabrication. Subtract the cutter from the host and save a copy.

Regenerate with `python3 tools/cad/iso_pins.py heavy-spring-pin`.
