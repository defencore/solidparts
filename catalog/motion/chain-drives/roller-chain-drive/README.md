# Roller chain drive

The input shaft runs through the origin and the output shaft sits on +X. Both axes point along +Z. The chain is centered on the XY plane. The pitch-circle radius for each sprocket is `Pitch / (2 * sin(π / teeth))`. Each pair of adjacent pin centers is one pitch apart. The two wrap counts fix the contact points, and the remaining links form equal straight runs. Increasing the total link count moves the shafts farther apart.

## Editing

Choose the tooth ratio and link count before insertion. Edit `Pitch` in SolidCraft to resize the wheels, roller chain and placement of each link together. Edit `InputBore` and `OutputBore` for the two shafts. `InsideWidth`, `PlateThickness`, `ToothWidth`, `PinDiameter` and `HubWidth` control the chain and sprocket cross sections. Keep tooth width below the chain inside width and leave enough material between each hub, window and roller pocket.

## Scope

Each inner link is a rigid component with integral roller envelopes. Each outer link includes its two pins. The CAD file preserves the assembled position. In the browser each link follows the pitch-circle wraps and straight runs at a uniform average speed. This preview approximates the transition between the two paths, without chain sag, tensioning, chordal speed variation or independent roller rotation.

The sprockets use simplified circular seats. These are layout dimensions for a matched set. Confirm tooth profiles, roller clearance, chain size and installation allowance before manufacture.

## Regeneration

Run `python3 tools/cad/chain_drives.py` to regenerate all eight configurations. The checks cover pin spacing, bore diameters, roller pocket counts, closed solids and interference both before and after changing pitch and bore parameters.
