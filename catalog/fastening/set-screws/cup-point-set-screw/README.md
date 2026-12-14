# ISO 4029 · Cup point set screw

A headless socket screw with a recessed conical cup and a circular contact edge. Use on a pulley or shaft collar where a small circular indentation on the shaft is acceptable. The 120° recess leaves a contact rim. PointDiameter sets the outside diameter of that rim.

## Edit in SolidCraft

Choose the starting thread and length in **Config Table**. Each row matches the socket and point dimensions to the metric coarse thread. Switching rows restores the values in that row. Open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` is the overall distance in millimeters from the cup rim at Z = 0 to the socket face.
- Use `FullThread = 1` for the whole straight shank between the point shoulder and socket bevel.
- Use `FullThread = 0` and set `ThreadLength` to fix the threaded length from the shoulder toward the socket. Try `4 mm` on M6 × 12. The model clips the thread to the available shank.
- Set `PointDiameter` to change the cup rim. The 120° recess changes depth with the diameter.

Use `SocketWidth` and `SocketDepth` under **Named** for a custom drive. Leave material between the socket floor and the contact end. Check the fit and thread engagement against the actual hardware before manufacture. These models represent nominal layouts.

Run `python3 tools/cad/set_screws.py cup-point-set-screw` to regenerate this family.
