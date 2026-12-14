# Herringbone gear

The two helical rows meet in a continuous chevron at half the face width. The axis is +Z. **Starting hand** identifies the tooth row from Z = 0 to the midplane. The second row always has the opposite hand. The nominal helix magnitude is 30° on each side.

Open **Parameters** in SolidCraft to change `Module`, `FaceWidth` and `Bore`. Enter 20 or 28 for `Teeth`. The **Configuration Table** restores complete sizes from this family. A positive `HelixAngle` specifies a right-hand start at Z = 0. Enter a negative angle for a left-hand start. The twist follows the tooth count, module and face width.

## Pairing

Choose an opposite starting hand with the same transverse module, transverse pressure angle, absolute helix angle and face width. Align the two midplanes and phase a tooth with the mating tooth space. For module 1.5, 20 and 28 teeth give a nominal center distance of 36 mm. The pitch-circle tooth thickness is reduced by 0.03 mm on each of those wheels.

The model has a plain through bore and no center relief groove. Check shaft retention, center alignment, backlash and tooling access for the intended installation.

## Verification

From the repository root, run `python3 tools/cad/helical.py --item herringbone-gear` to regenerate the native files and size records. Checks cover both rows, the shaft bore, the axial envelope and changes to tooth count, module, face width, bore and hand through **Edit Gear**.

After generating the original wheels, run `python3 tools/cad/configure_pairs.py --item herringbone-gear --check` to add the native configuration tables and verify tooth count and size changes.
