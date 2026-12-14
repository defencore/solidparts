# V-belt drive

The pulley axes point along Z at the origin and at `CenterDistance` on +X. Both grooves and the belt are centered on Z = 0. Each pulley has a 4 mm hub extension.

Choose the input pitch diameter, reduction ratio, shaft spacing and top width. The nominal belt is 6 mm deep and the section has a 40° included angle. The pitch line lies one third of the section depth below the outer face. A 1 mm gap under the belt and a nominal 0.04 mm clearance per side keep the solids separate. The custom section is for layout.

Choose any of the 16 starting sizes in SolidCraft's **Config Table**. In **Parameters**, edit `InputDiameter`, `Ratio`, `CenterDistance`, `BeltWidth`, `Thickness`, `InputBore` and `OutputBore`. Two common tangents and the pulley wrap arcs rebuild after edits. `PitchLength` gives the ideal open loop length. Keep the groove roots outside the web openings.

Play **Pulley rotation** to inspect the linked shafts. The belt represents its stationary running envelope. The model excludes tension, slip, elastic deflection and power limits.

Regenerate and check the nominal and resized models with `python3 tools/cad/belt_drives.py --item v-belt-drive`.
Then run `python3 tools/cad/configure_belts.py --item v-belt-drive` to embed the size table.
