# Worm gear drive

The worm axis runs along +X through (0, −center distance, 0). The wheel axis runs along +Z through the origin. Drive the Input joint in SolidCraft or play the **One worm turn** motion study. A positive turn about +X produces a negative output rotation about +Z. The ratio is wheel teeth divided by worm starts.

## Geometry and edits

The selected module is axial on the worm and transverse on the wheel. The worm has a trapezoidal axial section with 20° flanks. Its pitch diameter is ten modules. Lead equals π times module times starts. The wheel uses a matching right-hand helical involute with a helix angle equal to the worm lead angle.

Edit `Module` for a linked change to the pitch, worm diameter, wheel envelope, wheel face width and shaft offset. `Bore`, `HubLength`, `Journal` and `JournalLength` set the mating dimensions independently. Change the ratio by choosing another preset. Editing the wheel alone can invalidate the linkage and its alignment.

These are nominal layout and motion models. The cylindrical wheel approximates the tooth engagement. Check the hobbed throat, clearance, bearing loads and contact pattern for the intended application before manufacture.

## Validation

Run `python3 tools/cad/worm_drives.py` from the repository root. It verifies closed bodies, shaft positions, journal seats, wheel bore, linkage ratio and interference at 13 positions over a turn. It repeats the checks with a different module, shaft and hub dimensions. Sampled interference checks do not establish continuous loaded contact.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose a wheel face width of four or five modules. The `FaceWidth` favorite lets you change the width independently. Sweep twist follows width to maintain the helix angle. The output joint adjusts rotation and axial position to keep the middle tooth gap aligned with the worm. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item worm-gear-drive` to restore the native controls and table. Run this step after regenerating the models.
