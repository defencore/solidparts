# Slit beam coupling

The default part has 8 mm and 10 mm bores in a 30 mm diameter aluminum body. Eight alternating radial cuts form the flexure. Two M4 set-screw holes face +Y. The screws are separate parts.

## Adjust the fit in SolidCraft

Choose a bore pair in **Config Table**. Open **Document Settings → Parameters** to change `InputBore` at Z = 0 and `OutputBore` at Z = `Length`. Each shaft seat occupies one quarter of `Length`. Keep both shafts clear of the slotted center.

`Slit` follows the overall length and `Web` follows `Outside`. Inspect the remaining webs after editing either expression. The model represents undeformed geometry and provides no load or deflection rating.

## Regenerate

Run `python3 tools/cad/couplings.py slit-beam-coupling` from the project root to rebuild and check the native files.
