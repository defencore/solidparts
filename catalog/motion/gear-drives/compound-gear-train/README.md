# Compound gear train

The input, intermediate and output shaft axes are parallel to +Z. The input starts at X = 0. The intermediate shaft is at `FirstCenter` and the output shaft is at `FirstCenter + SecondCenter`. The lower mesh starts at Z = 0 and the upper mesh starts at `FaceWidth + StageGap`. The assembly contains four wheels. The shafts and their supports belong to the host assembly.

Drive the **Input pinion** joint in SolidCraft. The first mesh reverses rotation at a 2:1 reduction. A 1:1 motion link couples the **Intermediate wheel** and **Intermediate pinion** on the same shaft. The second mesh reverses rotation again. The **Output wheel** turns in the input direction. For the default 4:1 reduction, a 90° input turns the output by 22.5°. The motion links model ideal ratios without lost motion.

All four gears use the same module and a 20° pressure angle. Each has a tooth-thinning allowance of 0.03 times the module. The default two 20/40 pairs use module 1.5 mm and shaft spacings of 45 mm each.

- `FaceWidth` adjusts all four gears and their through cuts. `StageGap` sets the space between stages.
- `InputBore` and `OutputBore` set the outer shaft fits. `MiddleBore` affects both gears on the intermediate shaft.
- `MiddleWindow` and `OutputWindow` set the diameters of the six openings in each driven wheel. Keep clear of the bore and tooth roots.

Open **Parameters** in SolidCraft. Enter 3, 4 or 5 for the unitless `Ratio` or select a complete size in the **Configuration Table**. The first mesh stays at 2:1. The second mesh sets the total reduction. The selected output profile, shaft spacing, half-pitch phase and joint ratio update together. Change `Module` to scale both tooth profiles and their spacing. The bore and face width remain independent. Check shaft and web clearances after edits.

After regenerating the base assemblies, run `python3 tools/cad/drive_widths.py --item compound-gear-train`. Run `python3 tools/cad/configure_pairs.py --item compound-gear-train --check` to rebuild the configuration tables and check a ratio change, joint motion and another complete size.
