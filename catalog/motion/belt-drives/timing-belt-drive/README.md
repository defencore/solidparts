# Timing belt drive

The input shaft runs along Z through the origin. The output shaft is parallel, offset by `CenterDistance` along +X. The pitch diameter of each pulley equals its tooth count times `Pitch` divided by π.

Choose a ratio before insertion. Each preset has an even tooth count on both pulleys and an even number of belt teeth. The exact open loop pitch length sets the center distance. Opposite pitch stations align with the leftmost driver groove and the rightmost driven groove.

Edit `Pitch`, `BeltWidth`, `InputBore` and `OutputBore` in SolidCraft. The center distance follows pitch. Keep the pulleys large enough to clear the hubs and web openings. Select a different ratio from the library so the complementary pockets and belt length match.

The custom trapezoidal profile is for clearance studies. Individual teeth are separate solids with a small root gap to support animation. In the native file the pulley joints rotate while the belt teeth remain fixed. Step the input in 22.5° increments to realign the repeating pattern. Use the library preview for continuous motion around the loop. Verify production tooth profiles, tension and strength separately.

Regenerate and check the nominal and resized models with `python3 tools/cad/belt_drives.py --item timing-belt-drive`.
