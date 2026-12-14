# ISO 4028 · Dog point set screw

A socket set screw with a reduced cylindrical point below a tapered shoulder. Use the dog point in a matching hole or groove when the shaft and hub need positive location. The cylindrical point engages the recess. Check its diameter, depth and running clearance independently of the thread.

## Edit in SolidCraft

Choose the starting thread and length in **Config Table**. Each row matches the socket and point dimensions to the metric coarse thread. Switching rows restores the values in that row. Open **Parameters → Named → Key Parameters** and edit the **Expression** column.

- `Length` is the overall distance in millimeters from the contact end at Z = 0 to the socket face.
- Use `FullThread = 1` for the whole straight shank between the point shoulder and socket bevel.
- Use `FullThread = 0` and set `ThreadLength` to fix the threaded length from the shoulder toward the socket. Try `4 mm` on M6 × 12. The model clips the thread to the available shank.
- Set `DogLength` to change the length of the cylindrical projection and `PointDiameter` to fit the mating recess.

Use `SocketWidth` and `SocketDepth` under **Named** for a custom drive. Leave material between the socket floor and the contact end. Check the fit and thread engagement against the actual hardware before manufacture. These models represent nominal layouts.

Run `python3 tools/cad/set_screws.py dog-point-set-screw` to regenerate this family.
