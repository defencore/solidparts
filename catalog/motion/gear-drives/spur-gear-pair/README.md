# Spur gear pair

The pinion axis runs through the origin along +Z. The wheel axis lies on +X at `CenterDistance`. Both front faces are at `FaceWidth`. Shafts, keys and supports are omitted so that the bores can be matched to a host assembly.

In SolidCraft, drive the **Input pinion** revolute joint. The **Output wheel** turns in reverse. The displayed ratio is input speed divided by output speed in magnitude. For example, the default 20/40 pair turns the wheel by −45° for a 90° input. The motion link models an ideal gear ratio without lost motion.

The default module is 1.5 mm. The pitch diameters are 30 and 60 mm and the center distance is 45 mm. Each gear has a 20° pressure angle and a tooth-thinning allowance of 0.03 times the module. The driven gear starts half a tooth pitch out of phase with the pinion.

Use `FaceWidth` to adjust both gears and their through cuts. `InputBore`, `OutputBore` and `OutputWindow` set the respective bore diameters and the diameter of the six openings in the driven wheel. Leave material between openings, bore and tooth roots.

Open **Parameters** in SolidCraft. Enter 1.5, 2 or 2.5 for the unitless `Ratio` or select a complete size in the **Configuration Table**. The 20-tooth pinion stays in place. The selected output profile, shaft spacing, half-pitch phase and joint ratio update together. Change `Module` to scale both tooth profiles and their spacing. The bore and face width remain independent. Check shaft and web clearances after edits.

After regenerating the base assemblies, run `python3 tools/cad/drive_widths.py --item spur-gear-pair`. Run `python3 tools/cad/configure_pairs.py --item spur-gear-pair --check` to rebuild the configuration tables and check a ratio change, joint motion and another complete size.
