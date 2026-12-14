# Two-bolt flange bearing · UCFL series

Choose a unit in **Config Table**. The default UCFL204 has a 20 mm shaft bore and a 47 mm insert. The housing footprint is 113 × 60 mm. The two 12 mm mounting holes are 90 mm apart.

## Editing the unit

In **Parameters → Named → Key Parameters**, edit the **Expression** in millimeters. `Bore` fits the shaft and `OuterDiameter` sets the insert diameter. `Width` is the axial distance from the mounting face to the end of the collar. Check the housing footprint with `FlangeLength` and `FlangeWidth`. Change `BoltSpacing` and `HoleDiameter` together with the mounting tool.

## Cutting the plate

Choose the same number in the separate tool and align the origins. The three cutters extend behind the mounting face. Set `SeatDepth` to the plate thickness and `SeatDiameter` to the required shaft passage. The default passage is 2 mm larger than the shaft. `DiameterAllowance` adds clearance across the diameter. Subtract all three bodies from the plate.

The casting, locking details and internal geometry are simplified for layout. Check the dimensions against the purchased unit.

Run `python3 tools/cad/flange_units.py` to regenerate the units and tools. Run `python3 tools/render.py two-bolt-flange-bearing` to update the thumbnail.
