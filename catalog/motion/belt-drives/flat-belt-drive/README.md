# Flat belt drive

Two parallel Z axes run through the origin and the point at `CenterDistance` on +X. The belt mid-plane is Z = 0. The upper hubs extend 4 mm beyond the faces.

Select an input pitch diameter and a ratio. The output pitch diameter is their product. Each flat pulley radius leaves room for half the belt thickness and 0.04 mm running clearance. Two common external tangents join the circular wraps. The open belt turns the shafts in the same direction.

Choose any of the 16 starting sizes in SolidCraft's **Config Table**. In **Parameters**, change `InputDiameter`, `Ratio`, `CenterDistance`, `BeltWidth`, `Thickness`, `InputBore` and `OutputBore`. The loop and shaft spacing follow the edit. Check `PitchLength` for the ideal loop length after changes. Choose dimensions that leave clear space behind the web openings and between the pulleys.

Play **Pulley rotation** to inspect the linked shafts. The belt represents its stationary running envelope. The ideal linkage omits tension, tracking, slip, stretch and power limits.

Regenerate and check the nominal and resized models with `python3 tools/cad/belt_drives.py --item flat-belt-drive`.
Then run `python3 tools/cad/configure_belts.py --item flat-belt-drive` to embed the size table.
