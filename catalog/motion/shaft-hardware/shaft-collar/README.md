# Shaft collar · Metric

Single-split steel collar with an M4 tapped jaw, through clearance and a recessed socket head seat. Locate a bearing or a hub along a round shaft without a radial set screw.

A socket cap screw closes the split and clamps the collar around the shaft.

## Placement

The axis is +Z. The bottom face lies on Z = 0 mm.

The nominal slit opens along +X. Insert an M4 socket head screw from +Y at the indicated offset. The counterbore floor sits at Y = 4.8 mm and the 4.5 mm clearance passes through to the slit. The opposing jaw carries a modeled M4 × 0.7 thread. Fastener and deformation are omitted. Check screw engagement at the actual shaft fit before use.

## Variants and verification

The default [model.sc](model.sc) uses bore 10 mm. Other [listed sizes](item.yml)
are stored as `variants/<id>.sc`. The `Width` parameter controls the axial size.

To regenerate and check these models with SolidCraft CLI, run
`python3 tools/cad/motion.py --item shaft-collar` from the repository root.
The script checks solid bodies, the nominal envelope and bore, interference,
and a 1 mm increase in `Width` after reopening each native document.
