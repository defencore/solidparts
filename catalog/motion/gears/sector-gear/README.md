# Sector gear

The shaft axis is +Z. The web starts at Z = 0. The teeth run counterclockwise from +X over one quarter or one half of a full wheel. Both radial ends pass through the middle of a tooth gap.

Select the equivalent full wheel and arc before insertion. A quarter of a 32-tooth wheel has eight teeth and uses the pitch diameter of the full wheel. The sector angle describes the blank. Actual travel depends on the mating pinion and end stops.

Edit `Module` to scale the pitch and the lightening pattern. `FaceWidth`, `Bore` and `HubHeight` control the axial size and shaft seat independently. The generated 20° involute uses 0.04 mm of tooth thinning at the selected module, which scales with any subsequent module change.

Regenerate the checked configurations with `python3 tools/cad/sectors.py`.
