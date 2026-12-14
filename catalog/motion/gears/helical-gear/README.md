# Helical gear

The editable SolidCraft gear component has an involute profile and a plain concentric bore. Its axis is +Z and its lower face is at Z = 0. A positive 25° helix is right-handed. A negative 25° helix is left-handed.

Open **Parameters** in SolidCraft to change `Module`, `FaceWidth` and `Bore`. Enter 20 or 28 for `Teeth`. The **Configuration Table** restores complete sizes from this family. A positive `HelixAngle` specifies a right-hand start at Z = 0. Enter a negative angle for a left-hand start. The twist follows the tooth count, module and face width.

## Pairing

Match transverse module, 20° transverse pressure angle and absolute helix angle. For parallel shafts, choose opposite hands. Align the faces and phase a tooth with the mating tooth space. A module 2 wheel with 20 teeth has a 40 mm pitch diameter. Its 28-tooth mate has a 56 mm pitch diameter, so the nominal shaft spacing is 48 mm.

The tooth thickness at the pitch circle is reduced by 0.02 times the module on each wheel. Check backlash, bearing thrust capacity and shaft retention for the intended installation.

## Verification

From the repository root, run `python3 tools/cad/helical.py --item helical-gear` to regenerate the native files and size records. Each file is reopened, measured and tested with changes to tooth count, module, face width, bore and hand.

After generating the original wheels, run `python3 tools/cad/configure_pairs.py --item helical-gear --check` to add the native configuration tables and verify tooth count and size changes.
