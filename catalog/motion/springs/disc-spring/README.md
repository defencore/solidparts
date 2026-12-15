# Disc spring · DIN 2093 series B

The D20 Belleville spring has a 20 mm outside diameter, a 10.2 mm bore and 0.8 mm stock thickness. Its lower outer edge sits at Z = 0. The upper edge of the bore sits 1.35 mm above the seating plane.

## Set the dimensions in SolidCraft

Choose a row in **Config Table** to load one of 12 nominal sizes from D8 to D100. For a custom disc, open **Parameters → Named → Key Parameters** and edit the **Expression** values in millimeters.

- `OuterDiameter` sets the rim diameter. Keep the positive `Bore` diameter smaller than the rim.
- `Thickness` measures the material perpendicular to the conical faces.
- `FreeHeight` sets the overall unloaded height along Z. Keep it greater than `Thickness` to preserve the cone.

The model calculates `Rise` and `AxialWall` from these dimensions. Confirm changes with **OK** and save a copy.

The revolved profile uses sharp rims. Check the actual seating surfaces and guide clearances before stacking discs. This unloaded model does not predict spring force, working travel or fatigue life.

Run `python3 -B tools/cad/flat_springs.py disc-spring` to regenerate and verify the models. Run `python3 -B tools/render.py disc-spring` to render the catalog image.
