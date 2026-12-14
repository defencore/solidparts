# ISO 2009 · Slotted countersunk screw

A slotted screw with a 90° countersunk head. The overall length includes the head. Use in panels that need a flush outer face and access with a flat blade.

The model uses a right-hand metric coarse thread. Each size updates the thread, head, drive and any included seat together.

## Native configuration

Choose a size in **Config Table** first. Activating a row resets the dimensions and thread settings to that row’s values. Then open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` measures the distance from the top of the head to the tip in millimeters.
- Set `FullThread` to `1` to thread the entire available straight shank. The thread follows changes to `Length`.
- Set `FullThread` to `0` for a partial thread. Enter `ThreadLength` in millimeters, measured from the tip toward the head. For example, enter `10 mm` for a 10 mm thread on a 20 mm screw. SolidCraft limits the modeled thread to the available straight shank.

## Mounting

The top of the head is at Z = 0 and the tip points down the Z axis. The seat tool extends the bearing cone to the flush face. Its theoretical diameter exceeds the actual head diameter. The kit includes a hidden `CUT TOOL - Mounting seat` body. Reveal it, set `ThroughDepth` for the host, then subtract only the tool from the host. A separate .sc cutter is also available for each diameter.

These are nominal CAD dimensions. Check tolerances, driver fit and load limits for the actual fastener. Custom thread lengths and head edits can depart from the standard.

Run `python3 tools/cad/iso_screws.py slotted-countersunk` to regenerate the files. Run `python3 tools/render.py slotted-countersunk` after changing the default appearance.
