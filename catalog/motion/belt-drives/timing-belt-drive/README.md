# Timing belt drive

The input shaft runs along Z through the origin. The output shaft is parallel, offset by `CenterDistance` along +X. The pitch diameter of each pulley equals its tooth count times `Pitch` divided by π.

Choose a starting size in SolidCraft's **Config Table**. Every file includes 68 combinations of pitch, ratio and belt width. The 16-tooth driver and 56-tooth belt stay fixed. Changing the ratio adjusts the driven pulley diameter, groove count, shaft spacing and shaft motion together.

In **Parameters**, enter `Ratio` from 1 to 3 in steps of 0.125. This gives 16 to 48 driven teeth in even counts so opposite pitch stations align with the outermost pulley grooves. Edit `Pitch`, `BeltWidth`, `InputBore` and `OutputBore` as needed. Keep the pulleys large enough to clear the hubs and web openings. The model calculates `CenterDistance` to close the loop.

The custom trapezoidal profile is for clearance studies. Individual teeth are separate solids with a small root gap to support animation. In the native file the pulley joints rotate while the belt teeth remain fixed. Step the input in 22.5° increments to realign the repeating pattern. Use the library preview for continuous motion around the loop. Verify production tooth profiles, tension and strength separately.

Regenerate and check the nominal and resized models with `python3 tools/cad/belt_drives.py --item timing-belt-drive`.
Then run `python3 tools/cad/configure_belts.py --item timing-belt-drive --verify-timing` to embed the size table and check all 17 ratios.
