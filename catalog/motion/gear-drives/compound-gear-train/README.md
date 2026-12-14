# Compound gear train

The input, intermediate and output shaft axes are parallel to +Z. The input starts at X = 0. The intermediate shaft is at `FirstCenter` and the output shaft is at `FirstCenter + SecondCenter`. The lower mesh starts at Z = 0 and the upper mesh starts at `FaceWidth + StageGap`. The assembly contains four wheels. The shafts and their supports belong to the host assembly.

Drive the **Input pinion** joint in SolidCraft. The first mesh reverses rotation at a 2:1 reduction. A 1:1 motion link couples the **Intermediate wheel** and **Intermediate pinion** on the same shaft. The second mesh reverses rotation again. The **Output wheel** turns in the input direction. For the default 4:1 reduction, a 90° input turns the output by 22.5°. The motion links model ideal ratios without lost motion.

All four gears use the same module and a 20° pressure angle. Each has a tooth-thinning allowance of 0.03 times the module. The default two 20/40 pairs use module 1.5 mm and shaft spacings of 45 mm each.

- `FaceWidth` adjusts all four gears and their through cuts. `StageGap` sets the space between stages.
- `InputBore` and `OutputBore` set the outer shaft fits. `MiddleBore` affects both gears on the intermediate shaft.
- `MiddleWindow` and `OutputWindow` set the diameters of the six openings in each driven wheel. Keep clear of the bore and tooth roots.

Select a different preset for a matched ratio and shaft layout. For other counts, regenerate the train with `tools/cad/gear_trains.py`. The current half-pitch phasing assumes even tooth counts. Edit Gear on an individual component replaces its tooth and bore sketches. Recheck the motion links, phase, clearances and shaft centers after such changes.
