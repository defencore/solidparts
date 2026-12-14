# Linear ball bearing · LM series

The default LM8UU has an 8 mm shaft opening, a 15 mm sleeve OD and a 24 mm overall length. The shaft runs along Z, with the front sleeve face at Z = 0. Use a closed bushing where the full circumference of the shaft is accessible.

## Set the dimensions in SolidCraft

Choose a bearing number in **Config Table** first. Each row resets the main dimensions and both retaining grooves together. Open **Parameters → Named → Key Parameters** to edit the **Expression** values in millimeters.

- `Bore` gives the nominal shaft diameter at the wipers and the inner tangent of the loaded balls.
- `OuterDiameter` gives the cylindrical housing fit. `Width` is the full axial length.
- `GrooveSpacing` spans the outer flanks of the two retaining grooves. The first groove starts at `(Width - GrooveSpacing) / 2`. Each groove extends inward by `GrooveWidth`. Keep the spacing greater than twice the groove width and smaller than the sleeve length.
- `GrooveDiameter` sets the root diameter of both grooves. Keep it between the inner sleeve diameter `2 * TrackRadius` and `OuterDiameter`.

For LM8UU, the grooves start 3.25 mm from each end and are 1.1 mm wide. The diameter at the roots is 14.3 mm. After changing dimensions, confirm with **OK** and save a copy.

## Mounting and model scope

Use the corresponding seat tool on the same axis. Adjust `SeatDepth` for the housing and `DiameterAllowance` for the required diametral fit. The tool cuts a cylindrical pocket. Add any retaining hardware and shaft openings separately.

The two wipers, four windows and six balls per loaded track illustrate the linear construction. The ball counts, guide and seal profiles are simplified. Return channels, retainers and motion constraints are omitted. Check the selected component drawing for actual groove positions, bearing fits and shaft specifications.

Run `python3 tools/cad/special_bearings.py linear-ball-bearing` to regenerate the editable models and housing tools. Run `python3 tools/render.py linear-ball-bearing` for the card image.
