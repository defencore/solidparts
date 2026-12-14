# Straight bevel gear

This steel gear has a 45° pitch cone and straight tapered teeth. Use two identical gears for a 1:1 miter drive. The model origin is the pitch apex, where the shaft axes intersect. The bore follows +Z and the hub is at the large end. For a complete assembly, choose the Miter gear pair with the same module and tooth count.

## Editing the wheel

- `Module` is the outer module in millimeters. The large-end pitch diameter equals `Module × Teeth`.
- `Teeth` controls both the circular pattern and the tooth shape. Use whole counts from 20 to 25 within the checked size range.
- `FaceWidth` runs along the sloping pitch line. Keep it below one third of the outer cone distance, which equals the pitch diameter divided by √2.
- `Bore` sets the through hole. `HubRadius` and `HubLength` control the mounting boss. Keep material between the bore and the narrow end of the teeth.

The face geometry uses planar segments sampled from a virtual 20° back-cone involute. The straight flanks taper toward the apex. Each tooth space includes 0.025 module of allowance per side at the pitch line. This approximation is for layout studies. Confirm contact, root fillets, backlash and fit before manufacture.

## Checks

Run `python3 tools/cad/bevel.py --item bevel-gear` to rebuild all sizes. The generator reopens every native model and checks the solved sketches, body closure, number of tips, bore, hub and axial dimensions. It repeats the checks after changing the module, tooth count, face width and bore.
