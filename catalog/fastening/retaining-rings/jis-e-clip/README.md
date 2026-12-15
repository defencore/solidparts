# E-type retaining ring · JIS B 2804

The 17 sizes follow JIS B 2804:2010, table 20. The clip is sized by the free contact diameter d. Use the separate groove bottom diameter d2 for the shaft. The default E8 has an 8 mm contact diameter and a 0.8 mm thickness. Its groove is 8.10 mm in diameter and 0.90 mm wide. The recommended shaft diameter exceeds 9 mm and is at most 12 mm. Leave a 1.8 mm minimum end margin.

## Placement and editing

Align the shaft with Z. The back face lies on Z = 0 and the mouth opens toward +X. Select a nominal E size in SolidCraft **Config Table**. Open **Document Settings → Parameters** to fine-tune the following dimensions.

- `RingSize` controls the three contact arcs of the free clip.
- `Opening` sets the tip gap H. Keep it below `RingSize`.
- `Outside` sets the outer diameter D.
- `Thickness` sets the stock thickness t.
- `WebWidth` sets the approximate radial width b above the reliefs.

E15 and E19 use the base thickness 1.5 mm and groove width 1.65 mm. The relief transitions and corner blends are simplified. The free clip overlaps the groove floor by design. Elastic deformation during installation is omitted.

## Regenerate

Run `python3 tools/cad/e_clips.py jis-e-clip` from the project root to recreate and check the native models. The checks measure the three contact arcs, tip gap, overall diameter and thickness, then switch configurations and edit the thickness.
