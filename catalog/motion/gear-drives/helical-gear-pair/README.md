# Helical gear pair

This parallel-shaft drive has opposite-hand involute teeth and a 20° transverse pressure angle. The 20-tooth right-hand pinion drives a 20- or 30-tooth left-hand wheel. Allow for axial reactions when choosing bearing arrangements.

## Placement and motion

The shaft axes run along +Z. The input center is at the origin and the output is displaced along +X by half the sum of the pitch diameters. Both gears start at Z = 0 mm. Both bores are plain. The pinion has a gold-colored finish for identification. Both wheels are steel.

In SolidCraft, drive the **Input pinion** joint or play **One pinion turn**. At 1.5:1 a positive 18° input turn gives a negative 12° output turn.

## Parameters

Choose the ratio, transverse module and face width in the library. The assembly's `Module` parameter adjusts the tooth scale and shaft spacing. `HelixAngle` is the helix magnitude at the pitch circle. `FaceWidth` adjusts the axial width of both wheels and recomputes both twists. `InputBore` and `OutputBore` set the independent shaft fits. The backlash allowance removes 0.03 times the module from each tooth at the pitch circle. The ideal motion link omits lost motion.

Open **Parameters** in SolidCraft. Enter 1 or 1.5 for the unitless `Ratio` or select a complete size in the **Configuration Table**. The 20-tooth pinion stays in place. The selected output profile, shaft spacing, half-pitch phase and joint ratio update together. Change `Module` to scale both tooth profiles and their spacing. The bore and face width remain independent. Check shaft and web clearances after edits.

## Verification

Run `python3 tools/cad/helical_drives.py --item helical-gear-pair` from the repository root. The generator checks the body shapes, bores, axis locations, rotation ratio and clearance over a tooth interval. It repeats the checks after changing the dimensions and helix angle. These are nominal layouts. Check root fillets, fit, clearances and strength before manufacture.

Run `python3 tools/cad/configure_pairs.py --item helical-gear-pair --check` to rebuild the configuration tables and check a ratio change, joint motion and another complete size.
