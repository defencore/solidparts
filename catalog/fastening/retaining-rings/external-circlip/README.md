# External circlip · DIN 471

Choose the nominal shaft diameter, measured beside the groove. For a 20 mm shaft, the ring is 1.2 mm thick and sits on a 19 mm diameter in a groove 1.3 mm wide. The ring is modeled in the installed position, with its inner edge concentric to Z. Align Z = 0 with the first groove face. The model splits the nominal axial clearance equally between both sides.

## Editing in SolidCraft

Select a row in **Config Table** to update all dimensions together. Each file includes 53 sizes from 3 to 140 mm. In **Parameters**, edit `GrooveDiameter` for the contact diameter, `GrooveWidth` for the distance between groove faces and `Thickness` for the axial ring section. Keep the groove diameter below `ShaftDiameter` and the thickness below the groove width.

`BandWidth` controls the width opposite the split. `LugHeight` and `PlierHole` control the ears. The eccentric strip, opening and rounded ears are approximations. Both ears use round holes, including the small sizes for which slotted ends are also used. Check the supplier profile and tolerances before detailing the assembly.

Run `python3 tools/cad/circlips.py` to regenerate and check both circlip families.
