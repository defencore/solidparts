# Duplex chain drive

The center plane between the two rows is XY. The 12-tooth input sprocket sits at the origin, with the driven shaft on +X. Both shafts point along +Z. Each sprocket has two identical tooth rows on one hub. Each pair of outer pins spans both rows and holds the middle plate. Separate inner links ride on either side of that plate.

Choose 36 or 40 links before opening the file. The link count is the number of pitches in one closed loop. The two rows share the same pitches. For the same pitch, ratio and link count, the [single-strand assembly](../roller-chain-drive/README.md) has the same shaft spacing.

## Editing in SolidCraft

**Config Table** offers both pitches (9.525 and 12.7 mm) at both reductions (1.5:1 and 2:1). Each row also sets the two shaft diameters. Select a row first, then customize the fit in **Parameters**.

- Set `Ratio` to `1.5` or `2` to switch between 18 and 24 driven teeth. The input keeps 12 teeth. The shafts and both rows of links move together to preserve the closed loop.
- `Pitch` sets the tooth spacing, recalculates shaft spacing and moves both rows of links.
- `InputBore` and `OutputBore` set the shaft fits independently.
- `RowPitch` sets the distance between the two sprocket rows and lengthens the pins. Leave room for the roller width, three plate thicknesses and axial clearance.
- Set `LinkAdvance` to `1` or `2` to advance both rows together by one or two pitches. Use negative values to reverse and `0` to return home. SolidCraft rounds fractions to the nearest whole pitch. A size change preserves this setting.
- `InsideWidth`, `PlateThickness`, `ToothWidth`, `PinDiameter` and `HubWidth` control the cross sections. Keep the sprocket face narrower than the opening in a link.

## Scope and checks

SolidCraft indexes the chain in discrete steps. Every step turns the driver 30° and the driven sprocket 20° (18 teeth) or 15° (24 teeth). Each link returns to its starting position after 36 or 40 steps. The browser preview moves continuously and approximates the transition between straight runs and sprocket wraps. The sleeves are integral with the inner links. Both models omit independent roller spin, tensioning, sag and chordal speed variation. Check actual tooth forms and running clearances before manufacture.

Run `python3 tools/cad/chain_drives.py --item duplex-chain-drive` followed by `python3 tools/cad/configure_chains.py`. The second command adds native configuration tables and indexing. It checks closed bodies, interference, both pin positions on every link, sprocket rotation, both bores and row positions across multiple steps and size changes.
