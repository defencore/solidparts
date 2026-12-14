# Rack and pinion

The pinion turns about +Z through the origin. The rack slides along X with its pitch line at Y = −m × z / 2, where m is the module and z the pinion tooth count. Both bodies start at Z = 0. Align the shaft with the plain bore. Four through holes locate the rack on a moving carriage.

## Motion and fit

Drive the `Rotation` joint or play the `Rack stroke` study. A positive pinion rotation moves the rack toward +X. For an angle θ in radians, the displacement is θ × m × z / 2. The default 20-tooth module 2 model advances 31.416 mm over a quarter turn. The study swings from center to +90°, to −90° and back to center. A full revolution specifies the transmission rate. Check the available travel in each direction before driving the joint beyond the study.

Both profiles use a 20° pressure angle. The nominal tip clearance is 0.25 modules. Each member is thinned by 0.02 modules at pitch. The motion link represents ideal rolling and ignores backlash. Root fillets and production tolerances require a separate check.

## Editing

Select the pinion tooth count before downloading. Change `Module` to resize the wheel, teeth, rack offset and motion link together. The pinion's original sketch stays fixed and the scaling feature preserves the involute. Change `ToothPairs` by whole numbers to resize the rack symmetrically. The supplied rack has 14 pairs. Keep enough teeth engaged throughout the selected stroke. `FaceWidth` controls both bodies, `Bore` the pinion shaft, and `BackHeight` and `MountBore` the rack mounting bar.

Run `python3 tools/cad/racks.py --item rack-and-pinion` from the project root to regenerate and verify the parts and linkage. The checks sample tooth engagement over one pitch and at both ends of the study, including a rebuild with changed dimensions.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose a rack of 24, 28, 40 or 60 teeth. The four mounting holes follow the rack length. Use Favorites for custom dimensions. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item rack-and-pinion` to restore the native controls and table. Run this step after regenerating both the base models and the wider variants.
