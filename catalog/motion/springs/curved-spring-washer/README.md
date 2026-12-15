# Curved spring washer · DIN 137 form A

The M6 washer has a 6.4 mm clearance hole, an 11 mm outside diameter and 0.5 mm stock thickness. Its two lower edges sit at Z = 0. The crown reaches 2.2 mm above this plane. Each preset uses the upper limit of the free height range.

## Set the dimensions in SolidCraft

Choose a screw size in **Config Table** to load one of ten presets from M2 to M10. For a custom washer, open **Parameters → Named → Key Parameters** and edit the **Expression** values in millimeters.

- `Bore` sets the hole diameter along Z. Keep it positive and smaller than `OuterDiameter`, the outside diameter in plan view.
- `Thickness` measures the material perpendicular to the curved faces.
- `FreeHeight` sets the total unloaded height. The model subtracts `Thickness` to calculate `Camber`. Keep the result positive and smaller than half the outside diameter.

The washer bends around an axis parallel to Y. Confirm changes with **OK** and save a copy.

The model uses circular outlines in plan view and sharp edges. Check the contact points and unloaded envelope against the purchased washer. Determine preload, working travel and fatigue life separately.

Run `python3 -B tools/cad/flat_springs.py curved-spring-washer` to regenerate and verify the models. Run `python3 -B tools/render.py curved-spring-washer` to render the catalog image.
