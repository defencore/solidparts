# Roller chain drive

The input shaft runs through the origin and the output shaft sits on +X. Both axes point along +Z. The chain is centered on the XY plane. The pitch-circle radius for each sprocket is `Pitch / (2 * sin(π / teeth))`. Each pair of adjacent pin centers is one pitch apart. The two wrap counts fix the contact points, and the remaining links form equal straight runs. Increasing the total link count moves the shafts farther apart.

## Editing

Choose 36 or 40 links before opening the file. In SolidCraft, **Config Table** offers both pitches (9.525 and 12.7 mm) at both reductions (1.5:1 and 2:1). Each row also sets the two shaft diameters.

For a custom fit, select a row first, then edit the favorites in **Parameters**.

- Set `Ratio` to `1.5` or `2` to switch between 18 and 24 driven teeth. The input keeps 12 teeth. The shafts and links move together to preserve the closed loop.
- Set `Pitch` in mm to resize the sprockets, links and spacing together.
- Set `InputBore` and `OutputBore` independently for the two shafts.

`InsideWidth`, `PlateThickness`, `ToothWidth`, `PinDiameter` and `HubWidth` control the chain and sprocket cross sections. Keep tooth width below the chain inside width and leave enough material between each hub, window and roller pocket.

## Scope

Each inner link is a rigid component with integral roller envelopes. Each outer link includes its two pins. The CAD file preserves the assembled position. In the browser each link follows the pitch-circle wraps and straight runs at a uniform average speed. This preview approximates the transition between the two paths, without chain sag, tensioning, chordal speed variation or independent roller rotation.

The sprockets use simplified circular seats. These are layout dimensions for a matched set. Confirm tooth profiles, roller clearance, chain size and installation allowance before manufacture.

## Regeneration

Run `python3 tools/cad/chain_drives.py` followed by `python3 tools/cad/configure_chains.py`. The second command adds the native configuration tables and checks pin spacing, bore diameters, pocket counts, closed solids and interference before and after switching ratios and editing dimensions.
