# Herringbone gear pair

The 20-tooth input pinion and 20- or 30-tooth output wheel each have two mirrored rows, with no center gap. On the pinion the lower row has a right-hand helix. The wheel has the opposite hands. Under equal loading the rows produce opposing axial reactions. The transverse pressure angle is 20°.

## Placement and motion

Both shaft axes run along +Z. The pinion is centered at the origin. The wheel is displaced along +X by half the sum of the pitch diameters. The lower faces are at Z = 0 mm and both midplanes align at half the face width. Both gears are steel. The pinion has a gold-colored finish for identification.

Drive the **Input pinion** joint in SolidCraft or play **One pinion turn**. The two shafts turn in opposite directions. At a 1:1 ratio they have equal speed.

## Parameters

The `Module` parameter sets transverse module and controls both tooth profiles and the center distance. `FaceWidth` spans both rows. `HelixAngle` adjusts the pitch-circle helix magnitude on both rows. The path twist uses half the face width for each row. Set `InputBore` and `OutputBore` to change the plain bores independently. Tooth thickness at the pitch circle is reduced by 0.03 times the module on each gear. The motion link is ideal and omits backlash.

Open **Parameters** in SolidCraft. Enter 1 or 1.5 for the unitless `Ratio` or select a complete size in the **Configuration Table**. The 20-tooth pinion stays in place. The selected output profile, shaft spacing, half-pitch phase and joint ratio update together. Change `Module` to scale both tooth profiles and their spacing. The bore and face width remain independent. Check shaft and web clearances after edits.

## Verification

Run `python3 tools/cad/helical_drives.py --item herringbone-gear-pair` from the repository root. The generator checks both closed gears, bores, shaft spacing and linked rotation with clearance samples across a tooth interval. It repeats the checks after changing the dimensions and helix angle. Verify root fillets, clearances, fit and strength for manufacturing.

Run `python3 tools/cad/configure_pairs.py --item herringbone-gear-pair --check` to rebuild the configuration tables and check a ratio change, joint motion and another complete size.
