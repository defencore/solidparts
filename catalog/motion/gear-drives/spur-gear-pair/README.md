# Spur gear pair

The pinion axis runs through the origin along +Z. The wheel axis lies on +X at `CenterDistance`. Both front faces are at `FaceWidth`. Shafts, keys and supports are omitted so that the bores can be matched to a host assembly.

In SolidCraft, drive the **Input pinion** revolute joint. The **Output wheel** turns in reverse. The displayed ratio is input speed divided by output speed in magnitude. For example, the default 20/40 pair turns the wheel by −45° for a 90° input. The motion link models an ideal gear ratio without lost motion.

The default module is 1.5 mm. The pitch diameters are 30 and 60 mm and the center distance is 45 mm. Each gear has a 20° pressure angle and a tooth-thinning allowance of 0.03 times the module. The driven gear starts half a tooth pitch out of phase with the pinion.

Use `FaceWidth` to adjust both gears and their through cuts. `InputBore`, `OutputBore` and `OutputWindow` set the respective bore diameters and the diameter of the six openings in the driven wheel. Leave material between openings, bore and tooth roots.

Select another preset for a matched set of teeth and centers. For a custom ratio, change the tooth counts and module in `tools/cad/gear_trains.py` and regenerate the pair. Keep even tooth counts for the current phasing. Editing a single wheel directly with Edit Gear replaces its tooth and bore sketches and requires checking the motion link, phase, fit and center distance again.
