# Extension spring

The default spring uses 1 mm wire, a 10 mm mean diameter and eight turns at a 1.1 mm pitch. The two 8 mm centerline eyes have a 7 mm clear inside diameter.

## Edit in SolidCraft

Choose a starting row in **Config Table**. In **Parameters → Named → Key Parameters**, change the **Expression** for `WireDiameter`, `MeanDiameter`, `Turns`, `Pitch` and `EyeDiameter`.

Keep the pitch above the wire diameter and the eye diameter smaller than the mean diameter. The number of turns rounds to a whole number so both eyes stay aligned. The axial rise equals the pitch multiplied by that count. The eye centers are separated by `Rise + EyeDiameter`. The full length spans `Rise + 2 * EyeDiameter + WireDiameter`.

The winding climbs +Z. A half-circle bend brings each end to the center axis. Both open eyes lie in the YZ plane with 300° arcs. The model has a small gap between windings for editing. The geometry represents the unloaded shape and omits initial tension and force calculations.

Run `python3 tools/cad/coil_springs.py --item extension-spring` to regenerate and check all sizes.
