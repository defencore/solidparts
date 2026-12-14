# Internal gear pair

The 20-tooth pinion turns on a shaft parallel to the ring axis. Both rear faces lie at Z = 0. Place the output on the Z axis and the input along +X by half the difference in pitch diameters. For module 2 mm and 60 ring teeth, the center distance is 40 mm.

Play **One pinion turn** in SolidCraft or drive **Input** manually. The revolute joints are linked with an internal gear relation. A full turn of the pinion advances a 40-tooth ring by 180° and a 60-tooth ring by 120°, in the same direction.

Choose module and ring tooth count in the catalog. In the downloaded file, changing `Module` updates both tooth profiles and the input axis position. Set `FaceWidth` for both gears, `Bore` for the pinion and `Rim` and `BoltHole` for the ring. Changing the tooth counts independently requires updating the shaft spacing and motion link. These are nominal layouts with a small allowance for backlash.

## Native configurations

The SolidCraft configuration table includes seven modules from 1 to 3 mm. Choose a face width of six or eight modules. The scaled rows resize the rim and mounting holes with the module. Adjust the hole diameter or shaft fit in Favorites. Select **Catalog size** to restore the original dimensions.

Use `python3 tools/cad/configure_remaining.py --item internal-gear-pair` to restore the native controls and table. Run this step after regenerating both the base models and the wider variants.
