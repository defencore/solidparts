# ISO 4026 · Flat point set screw

A headless socket screw with a flat circular contact face and a beveled edge. Use the flat end against a shaft flat or a pressure pad in an adjustable joint. The end face spreads the contact force over a circular area. Align the face with the mating flat.

## Edit in SolidCraft

Choose the starting thread and length in **Config Table**. Each row matches the socket and point dimensions to the metric coarse thread. Switching rows restores the values in that row. Open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` is the overall distance in millimeters from the contact end at Z = 0 to the socket face.
- Use `FullThread = 1` for the whole straight shank between the point shoulder and socket bevel.
- Use `FullThread = 0` and set `ThreadLength` to fix the threaded length from the shoulder toward the socket. Try `4 mm` on M6 × 12. The model clips the thread to the available shank.
- Set `PointDiameter` to change the width of the contact flat. The outer bevel follows the flat.

Use `SocketWidth` and `SocketDepth` under **Named** for a custom drive. Leave material between the socket floor and the contact end. Check the fit and thread engagement against the actual hardware before manufacture. These models represent nominal layouts.

Run `python3 tools/cad/set_screws.py flat-point-set-screw` to regenerate this family.
