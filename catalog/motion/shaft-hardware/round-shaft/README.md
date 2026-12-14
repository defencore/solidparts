# Round shaft

The default shaft has a 12 mm diameter and is 50 mm long. It starts at the origin and runs along +X. Both ends have a lead-in chamfer.

Choose a diameter and length in **Config Table**. For example, `d8-100` gives Ø8 × 100 mm. Open **Parameters → Named → Key Parameters** and change the **Expression** for `Diameter` or `Length` to make a custom size. `EdgeBreak` sets both chamfers and defaults to `Diameter / 40`.

Use the nominal diameter for a round hub bore. The model leaves the fit, clamping method and axial stops to the assembly.

Run `python3 tools/cad/shafts.py --item round-shaft` to rebuild the shaft files and check the dimensions.
