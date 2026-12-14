# Hex socket shoulder screw · ISO 7379

Use the ground shoulder as a bearing surface for a pivot, roller or sliding link. The support receives the smaller threaded end. The underside of the head is at Z = 0. The tip points down the Z axis.

## Choose a size

The first field selects the thread in the support. The second field selects the shoulder length. For the default M6 × 20 model, the shoulder is 8 mm in diameter and 20 mm long. The reduced end projects another 11 mm. Its length includes the unthreaded relief at the shoulder stop.

## Edit in SolidCraft

Choose a row in **Config Table** first to set the thread, shoulder, head and socket together. Activating another row replaces the dimensions you edited. Open **Parameters → Named → Key Parameters** and enter millimeters in the **Expression** column.

- `ShoulderLength` measures from the underside of the head to the stop face. Leave sufficient clearance above the moving stack and keep the shoulder longer than the 2 mm relief under the head.
- `ShoulderDiameter` sets the nominal journal diameter. Keep it larger than the reduced thread and leave room for the root radius.
- `ThreadLength` controls the projection from the stop face to the tip. The thread always stays on this reduced end so the journal remains smooth. Keep the length greater than `ReliefLength` and allow enough turns for engagement.

The calculated `ThreadExtent` shows the threaded land after subtracting the relief. `UnderHeadLength` includes both the shoulder and the projection. Confirm with **OK** and save a copy.

The model uses nominal journal diameters and a plain head. The relief profiles and edge breaks are simplified. Check actual fits, end play and tap depth against the purchased screw before manufacturing.

## Regenerate

Run `python3 tools/cad/shoulder_screws.py` followed by `python3 tools/render.py shoulder-screw` from the repository root.
