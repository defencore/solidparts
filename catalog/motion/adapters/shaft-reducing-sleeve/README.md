# Split shaft reducing sleeve

The default sleeve fits an 8 mm shaft into a 12 mm clamping hub. Insert the sleeve from the Z = 0 end up to the lip. Align the +X gap with the hub split before tightening the clamp.

## Adjust the fit in SolidCraft

Choose the shaft and hub diameters in **Config Table**. Open **Document Settings → Parameters** to set `Bore` for the shaft, `Outside` for the hub and `Length` for the entire part. The useful insertion depth equals `Length - LipThickness`. Keep enough wall for the 0.2 mm edge breaks.

The model shows the uncompressed shape. The surrounding hub supplies the clamping force.

## Regenerate

Run `python3 tools/cad/couplings.py shaft-reducing-sleeve` from the project root to rebuild and check the native files.
