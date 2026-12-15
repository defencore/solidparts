# Shaft extension adapter

The default adapter accepts an 8 mm shaft in an 18 mm deep socket at Z = 0. Its 10 mm output journal projects 25 mm along +Z. A 3 mm shoulder closes the socket. The M4 set-screw hole faces +Y. The screw is a separate part.

## Adjust the fit in SolidCraft

Select a shaft and journal pair in **Config Table**. Open **Document Settings → Parameters** to change `Bore` for the input shaft and `Journal` for the projecting diameter. The socket depth equals `Length - JournalLength - 3 mm`. Increasing `JournalLength` while keeping the overall length fixed shortens the socket.

Leave room for screw engagement in the socket wall and for the 0.5 mm edge breaks at the shoulder.

## Regenerate

Run `python3 tools/cad/couplings.py shaft-extension-adapter` from the project root to rebuild and check the native files.
