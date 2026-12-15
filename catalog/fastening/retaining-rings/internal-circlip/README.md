# Internal circlip · DIN 472

Choose the nominal bore diameter, measured beside the groove. For a 20 mm housing bore, the ring is 1 mm thick and sits on a 21 mm diameter in a groove 1.1 mm wide. The ring is modeled in the installed position, with its outer edge concentric to Z. Align Z = 0 with the first groove face. The model splits the nominal axial clearance equally between both sides.

## Editing in SolidCraft

Select a row in **Config Table** to update all dimensions together. Each file includes 48 sizes from 8 to 140 mm. In **Parameters**, edit `GrooveDiameter` for the contact diameter, `GrooveWidth` for the distance between groove faces and `Thickness` for the axial ring section. Keep the groove diameter above `BoreDiameter` and the thickness below the groove width.

`BandWidth` controls the width opposite the split. `LugHeight` and `PlierHole` control the ears. The eccentric strip, opening and inward-facing ears are approximations. Check clearances for the lugs and the supplier profile and tolerances before detailing the assembly.

Run `python3 tools/cad/circlips.py` to regenerate and check both circlip families.
