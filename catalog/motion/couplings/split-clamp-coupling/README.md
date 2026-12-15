# Split clamp coupling

The stock model joins an 8 mm input shaft to a 10 mm output shaft. Both seats end at a 2 mm wide central stop. The split opens toward +X. The two socket head screws enter from +Y through 7.8 mm counterbores and 4.5 mm clearance holes into M4 tapped holes in the opposite jaw.

## Adjust the fit in SolidCraft

Open **Config Table** to select a bore pair. In **Document Settings → Parameters**, set `InputBore` at Z = 0 and `OutputBore` at Z = `Length`. Each seat extends `Length / 2 - 1 mm` from its end. The screw centers follow the larger bore and `Outside`. Keep enough wall between the bore, screw heads and outer rim.

The model shows the unloaded split. The holes carry thread designations. Screws and thread helices are omitted.

## Regenerate

Run `python3 tools/cad/couplings.py split-clamp-coupling` from the project root to rebuild and check the native files.
