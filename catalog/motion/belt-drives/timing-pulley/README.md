# Timing pulley · 3 mm pitch

Aluminum timing pulley with two guide flanges, round tooth pockets and a threaded hub. Route a 9 mm belt around a shaft in a custom synchronous drive.

Round pockets index the matching belt teeth. Side flanges guide the belt and a radial M3 set screw locks the hub to a shaft.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

The nominal pitch diameter is tooth count times pitch divided by π. The custom drum diameter is 0.72 mm below the pitch diameter. Each round pocket has a 0.9 mm radius. This illustrative custom profile requires a matching belt. Verify the belt tooth geometry before fabrication. The set screw is omitted. Align the M3 × 0.5 tap with a flat on the shaft.

## Variants and verification

The default [model.sc](model.sc) uses teeth 20, bore 5 mm. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. SolidCraft's **Config Table** provides all four sizes in every file.
Use **Parameters** to set `Teeth`, `Bore`, `Pitch`, `BeltWidth`, `HubDiameter` and `HubHeight`.
The pocket count and pitch diameter follow `Teeth`. Allow room for the hub, bore and locking screw.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item timing-pulley` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `BeltWidth` after reopening each native document.
Then run `python3 tools/cad/configure_belts.py --item timing-pulley` to embed the size table and tooth count control.
