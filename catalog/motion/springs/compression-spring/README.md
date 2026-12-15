# Compression spring

The default spring has eight turns of 1 mm wire with a 10 mm mean diameter. The outside and inside diameters are 11 and 9 mm. The free length is 24 mm.

## Edit in SolidCraft

Choose a row in **Config Table** before adjusting **Parameters → Named → Key Parameters**. Enter the following values under **Expression**.

- `WireDiameter` sets the round wire size.
- `MeanDiameter` sets the centerline diameter. Subtract one wire diameter from it for the inside diameter.
- `Turns` sets the winding count.
- `FreeLength` sets the full axial envelope, including the wire radii at both ends.

The pitch is `(FreeLength - WireDiameter) / Turns`. Leave a clear gap by keeping the pitch greater than the wire diameter. The default pitch is 2.875 mm.

The right-handed winding runs along +Z from a wire center at Z = 0. The two ends are plain, open and unground. The model represents an unloaded spring for layout. It does not calculate spring rate or permissible travel.

Run `python3 tools/cad/coil_springs.py --item compression-spring` to regenerate and check all sizes.
