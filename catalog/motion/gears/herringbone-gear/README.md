# Herringbone gear

The two helical rows meet in a continuous chevron at half the face width. The axis is +Z. **Starting hand** identifies the tooth row from Z = 0 to the midplane. The second row always has the opposite hand. The nominal helix magnitude is 30° on each side.

Select the transverse module, tooth count and starting hand in the library. For another size, select **Herringbone gear** in SolidCraft and use **Edit Gear**. Keep **Double Helical** enabled. A positive angle starts with a right-hand row and a negative angle starts with a left-hand row. Reassign steel to the regenerated body if you need material properties after an edit.

## Pairing

Choose an opposite starting hand with the same transverse module, transverse pressure angle, absolute helix angle and face width. Align the two midplanes and phase a tooth with the mating tooth space. For module 1.5, 20 and 28 teeth give a nominal center distance of 36 mm. The pitch-circle tooth thickness is reduced by 0.03 mm on each of those wheels.

The model has a plain through bore and no center relief groove. Check shaft retention, center alignment, backlash and tooling access for the intended installation.

## Verification

From the repository root, run `python3 tools/cad/helical.py --item herringbone-gear` to regenerate the native files and size records. Checks cover both rows, the shaft bore, the axial envelope and changes to tooth count, module, face width, bore and hand through **Edit Gear**.
