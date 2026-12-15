# <img src="public/solidparts.svg" width="33" height="36" alt=""> SolidParts

Browse metric hardware, motion components and assemblies, choose a size and download an editable SolidCraft `.sc` file. Each 3D preview comes from the native model for that size. The models use nominal dimensions. Check fit and tolerances against the relevant drawings before manufacture.

## Edit a catalog model in SolidCraft

GitHub Pages serves a static catalog at https://solidparts.io. **Download .sc** and **Open in SolidCraft** use the same file for the chosen size and optional seat tool. SolidCraft opens its URL via `?open=`. Each model carries its own dimensions and feature history.

1. Pick a starting size. If the file has a **Config Table**, choose a row first. Activating a row can overwrite manual changes.
2. Open **Parameters → Named** and edit the **Expression** column. For a screw, look under **Key Parameters**. Set `Length` in millimeters. Use `FullThread = 1` to thread the entire straight shank or `FullThread = 0` to specify `ThreadLength` from the tip. For a planetary stage, choose a supported `Ratio` and adjust `Module`, `FaceWidth`, `SunBore` and `PlanetBore`.
3. Save a copy in SolidCraft. The catalog link continues to open the selected starting size.

For example, the ISO 4762 M6 × 30 row starts with 24 mm of thread. To extend it to the neck, set `FullThread` to `1`. Switch back to `0` and enter `12 mm` in `ThreadLength` for a fixed 12 mm thread. The calculated `ThreadExtent` stays within the straight shank. Full mode remembers the last partial length.

Search by standard and size, for example `ISO 4014 M6x30`. The ISO 4014 bolt starts with 18 mm of thread in that size. For ISO 7379 shoulder screws, adjust `ShoulderLength` for the moving parts and `ThreadLength` for the reduced end. The shoulder always stays smooth. On ISO 4026–4029 set screws, choose the point shape first. Full thread covers the straight section between the point and the socket bevel.

For a self-tapping screw, choose the diameter and under-head length. Print the matching test strip to compare three pilot holes in the intended material. On a screw with **Include pilot tool**, set `Grip` to the cover thickness and edit `PilotDiameter` after testing. Check `PilotDepth` before subtracting the hidden cutter. Export a new STL if you edit the strip.

## Run locally

Use Node.js 24 with npm and the SolidCraft CLI. Put `solidcraft-cli` on your `PATH` or set `SOLIDCRAFT_CLI` to the executable's full path. On macOS the build also checks `/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli`.

```sh
npm ci
npm run dev
```

`npm run dev` prepares `public/data/` from [catalog/index.yml](catalog/index.yml). After editing catalog files, run `npm run catalog` and reload the development page. For deployment, `npm run build` writes the catalog directly to `dist/data/` so a clean build needs only one copy of the site. The first run exports meshes with SolidCraft. Set `MESH_WORKERS=1` for serial exports when temporary space is limited. Later runs reuse matching files in `.cache/geometry/`. The preview exporter stores coordinate and triangle index differences before compression and checks that decoding restores the OBJ exactly. The viewer also accepts older plain OBJ exports. Successful catalog builds remove obsolete preview hashes. Temporary OBJ and MTL exports are discarded even when conversion fails.

### Local model generation

Run the site with Python 3.12 or later and the SolidCraft CLI available to Vite. Both the development server and the local preview handle model generation. The static catalog works independently.

1. Open a screw, a gear or a drive. Select **Custom**, change the dimensions and press **Generate model**.
2. Check the preview, actual speed ratio and specifications. A planetary stage can choose its sun and planet tooth counts automatically. The target can differ from the achievable ratio. Fractional ratios such as `15:7` retain the exact tooth relationship.
3. Use **Copy link**, bookmark the result, download its editable `.sc` file or use **Open in SolidCraft**. Changing the dimensions hides the old download until the new design is built.

For example, `#part=socket-head-cap&size=v1_4mo_sqq_dp2_0` selects an ISO 4762 M6 screw with a 37.25 mm length and a 17.75 mm thread. `#part=planetary-gear-set&size=v1_127_30c_76w_7ps_5eg_0` selects a module of 1.375 mm, a target of 3.9:1, a 9.32 mm face and 10 and 7 mm bores.

The optional local editor can open new designs over loopback HTTP. To prepare it and refresh links to previously published sizes, run these commands in the repository root.

```sh
npm run editor
npm run published
npm run build
npm run preview -- --host 127.0.0.1 --port 4173 --strictPort
```

The first command downloads SolidCraft Web and checks its assets against the release manifest. Its files stay outside the static build. The second reads the public catalog into a local cache. The preview links to the public editor for matching model paths and preview hashes. For local designs it opens the editor at `/solidcraft/?open=…` with a same-origin file path. Without a local editor, use **Download .sc** and **File → Open**. The two setup commands are optional for generation.

### Local configuration links

The item ID and versioned size encode the entire configuration. The field order and units are defined in [recipes.ts](src/recipes.ts). Version 1 stores the values as base-36 integers in thousandths. These identifiers are reproducible and readable by anyone with the link. Keep existing field order, numeric codes and units stable. Use a new version when changing the encoding.

The generator accepts `GET` and `HEAD` requests for `/api/designs/<item>/<size>/` followed by `config.json`, `model.sc` or `preview.bin`. The screw families also supply `kit.sc` and `seat.sc`. A direct model request works with an empty cache. The worker validates numeric inputs, constructs a native design, checks the solids and exports the 3D preview from the same file. Temporary files are removed after generation. The server retains up to 16 results in memory and combines simultaneous requests for the same design.

## Check the site

```sh
npm test
npm run build
npx playwright install chromium --only-shell
npm run test:ui
```

`npm test` checks catalog records and native files without running SolidCraft. The build type-checks the app and writes the static site to `dist/`. Playwright checks every drive size, custom links, mounting tools and invalid input. With the optional editor installed, it also loads native files in SolidCraft Web. Playwright starts a preview of that build at `http://127.0.0.1:4173/`. Set `TEST_BASE_URL` to test an existing deployment instead.

For a native build and preview check across all configurable families, run `npm run test:generator` with the preview running. Pass one or more family IDs after `--` to limit the check. This command targets loopback only.

## Adding a part

1. Create a part folder under its functional group and subgroup, such as `catalog/sealing/rotary/rotary-shaft-seal`. Its name becomes the global part ID. Use lowercase letters and digits separated by single hyphens.
2. Add `model.sc`, a nonempty `README.md` explaining placement and dimensions, and `item.yml`. Include `render.webp`, `render.png` or `render.jpg` for the catalog card, or let the CLI generate a snapshot.
3. List the relative path to `item.yml` in the parent index's `items` list. For example, the [washers index](catalog/fastening/washers/index.yml) lists `flat-washer/item.yml`. Register new categories under `groups` in their parent index. Each index needs a name and description.
4. Run the checks above and open each size. Commit the catalog sources, including the native files. The build regenerates the site assets.

This abbreviated [flat washer record](catalog/fastening/washers/flat-washer/item.yml) offers two sizes.

```yaml
name: Flat washer
description: A normal-series steel washer with a plain clearance bore.
standard: ISO 7089
source: Purchased
variants:
  - id: m6
    options: {Screw size: M6}
    specs: {Bore: 6.4 mm, Thickness: 1.6 mm, Material: Steel}
    seat: {Radial clearance: 0.2 mm}
  - id: m8
    options: {Screw size: M8}
    specs: {Bore: 8.4 mm, Thickness: 1.6 mm, Material: Steel}
    seat: {Radial clearance: 0.2 mm}
```

The first variant uses `model.sc`. The second uses `variants/m8.sc`. Override either path with the variant's `model` field. All model paths are relative to the part folder and must stay inside it. Omit `variants` for a single default model. The default `source` is `Custom`.

Use a unique ID and a unique combination of `options` for each variant. Keep option names consistent and list them in selection order, such as `Thread` followed by `Length`. Use `specs` for read-only dimensions and `seat` for mounting and fit data.

### Groups and subgroups

Each part belongs in the most specific subgroup that describes its function. For example, [Sealing](catalog/sealing/index.yml) includes [Static seals](catalog/sealing/static/index.yml) and [Rotary seals](catalog/sealing/rotary/index.yml). A part is listed once in its subgroup. The parent group automatically includes all its parts. Keep existing part and size IDs stable when moving folders so bookmarks and direct links continue to work.

The [fastener](tools/cad/fasteners.py), [bearing](tools/cad/bearings.py), [shaft](tools/cad/shafts.py) and [seal](tools/cad/seals.py) generators build and check the native files from the dimension tables. Run the relevant script with Python 3.12 or later from the project root, then regenerate the affected card images.

### Seat tools

The [M6 × 20 socket head screw](catalog/fastening/screws/socket-head-cap/item.yml) uses `seatModel: seats/m6.sc` for the separate cutter and `kitModel: kits/m6-20.sc` for the screw with a hidden cutter. The **Include seat tool** checkbox switches both the download and **Open in SolidCraft** to the kit. Supply the corresponding native files with the part.

### Nested assemblies

Set `source: Assembly` and list direct children in `bom`. Each row needs an existing part ID, a designation unique within that list and a positive integer quantity. The [pivot lever](catalog/mechanisms/levers/pivot-lever/README.md) includes this subassembly.

```yaml
bom:
  - item: pivot-rotor
    code: PIVOT.01.00.010
    quantity: 1
```

The [rotor](catalog/mechanisms/levers/pivot-rotor/item.yml) lists its own arm and bushing. Keep shared dimensions identical across levels so the project tree can select matching sizes, such as `Eye pitch: 80 mm`. Cycles fail validation. Provide the complete assembly in its native file, since the tree only links to component downloads.

## Publishing and direct links

[GitHub Actions](.github/workflows/pages.yml) validates the source catalog, exports previews with SolidCraft 0.63.0, builds the frontend and runs Chromium tests. Pull requests stop after testing. A push to `main` or a manual run on `main` also deploys the static `dist/` artifact to GitHub Pages. The repository's Pages source must be **GitHub Actions**. The custom domain is `solidparts.io`. Keep the repository Pages domain setting and [CNAME](public/CNAME) in sync.

The browser passes the encoded absolute HTTPS file URL to SolidCraft. The local preview and `npm run published` read the production hostname from [CNAME](public/CNAME). After deployment the workflow checks the homepage, the catalog and a native archive with cross-origin access for SolidCraft. The optional local editor can open files on its own HTTP origin.

Hash links preserve the chosen variant, including the optional `&kit=yes` flag. A copy in SolidCraft retains its native parameters. The catalog offers checked sizes. Use the file's native parameters to customize a published model.

## Maintaining the catalog

- The groups and subgroups are directories with an `index.yml`. Each index can contain `groups`, `items` or both. The optional root `order` and `featured` arrays reference item IDs. An item outside those arrays still appears in the catalog and search.
- Add `keywords`, `application` and `principle` to the item record. Use `family: screw` and a unique `head` label to offer another screw style in the shared configurator.
- The native generators live in [tools/cad](tools/cad). To test a cut and check the resulting assembly for each of the four M6 screw heads, run `python3 tools/cad/screws.py --check-fit`. See the [lever example](catalog/mechanisms/levers/pivot-lever/README.md) for a complete host plate and working joint.
- Source images are renders of the original geometry. To update a high-resolution card after editing a model, run `python3 tools/render.py socket-head-cap` with the SolidCraft CLI, a C++20 compiler and ImageMagick 7. Omit the ID to rebuild all images. If the folder has no image, the regular site build uses a transparent SolidCraft snapshot.
- The site loads the catalog once and filters locally. It fetches a compressed mesh only for the selected configuration. The mesh contains exported normals and appearance colors. Manufacturing data and feature history stay in the native file.

## Bearings and bushings

Search by designation (`608-2RS`, `NU 206`, `AXK 1528`, `LM8UU`) or by shaft diameter × outside diameter × overall width in millimeters. For drawn cups the first dimension is the shaft envelope inside the needles. Use the thumbnails or **Bearing type** to compare families at the current bore. Check the displayed dimensions after switching, since each family has its own list of sizes.

**Flanged bearings** filters the group to three mounting styles. For F608ZZ and LMF8UU, the outside diameter fits the housing and the pocket depth excludes the flange. The LMF sleeve tool leaves mounting holes to the designer. On UCFL204 the outside diameter belongs to the insert. Check the housing footprint separately and use the three-hole cutter for the plate.

Choose a row in **Config Table** before editing `Bore`, `OuterDiameter` or `Width`. For a tapered bearing, `Width` is the total assembly width and `CupWidth` is the outer ring width. Select the same number in the housing tool and set `DiameterAllowance` once across the diameter. The thrust families use flat axial seats. The internal profiles and rolling elements are representative, with no load or service life calculations.

| Family | Generator under `tools/cad/` |
| --- | --- |
| Open, miniature, thin-section, sealed and shielded ball bearings | `radial_balls.py` |
| F series with flanged outer rings | `flanged_balls.py` |
| LMF round-flange linear bearings | `flanged_linear.py` |
| UCFL two-bolt flange units | `flange_units.py` |
| Angular contact and self-aligning ball bearings | `angular_bearings.py` |
| Cylindrical rollers and drawn cups | `radial_rollers.py` |
| Tapered rollers | `tapered_rollers.py` |
| Linear ball bushings and spherical plain bearings | `special_bearings.py` |
| Ball and needle thrust bearings | `thrust_series.py` |

## Retaining rings

Choose **Fastening & joining → Retaining rings**. For an external DIN 471 or DIN 7993 A ring select the nominal shaft diameter. For an internal DIN 472 or DIN 7993 B ring select the bore. The circlips show the seated shape with simplified lugs. The round wire rings have an editable `Installed` value (0 for free, 1 for seated). Their listed groove width is the opening of the round groove.

For an E-clip, choose DIN 6799 or JIS B 2804 and a ring size. The shaft range and groove dimensions are shown beside the controls. Recheck the groove after changing the standard. The outline and reliefs represent the nominal envelope.

Run `python3 tools/cad/circlips.py`, `python3 tools/cad/e_clips.py` or `python3 tools/cad/wire_rings.py` for the three pairs of families.

## Springs

Choose **Power transmission → Springs**. Each dimensional choice selects a complete preset. To change dimensions independently, open the .sc file, pick a starting row in **Config Table**, then use **Parameters → Named**. The models show unloaded geometry. They do not calculate forces, working travel or fatigue life.

| Type | Main controls | Generator in tools/cad |
| --- | --- | --- |
| Compression, extension and torsion | Wire and mean diameters, turns, free length or pitch, eye diameter or arm lengths and angle | coil_springs.py |
| Bent-leg and hook-end torsion | Bend radius, tip length and arm angle | formed_torsion.py |
| Double torsion, straight or with eyes | Turns per coil, spacing between inner wire centers, bridge length, arm length and optional eye diameter | double_torsion.py |
| Conical and flat spiral | End diameters, turns, wire or strip section | shaped_springs.py |
| Flat spiral with tab and return hook | Inner tab length from the axis, opening and length of the outer hook | hooked_spiral.py |
| Disc, curved washer and leaf | Bore, thickness, free height or chord length and camber | flat_springs.py |

## Power transmission and linear motion

The [TR8×2 two-hole nut](catalog/motion/lead-screws/t8-two-hole-nut/README.md) fits a 27 × 12.6 mm flange with two 3 mm holes on 18 mm centers. Open the [screw and nut assembly](catalog/motion/lead-screws/t8-two-hole-drive/README.md) and play **One turn and return**. One full turn advances the nut 2 mm. Use `HoleSpacing` for the mounting centers and `Position` for the starting offset. Both files are generated by `tools/cad/cnc_screws.py`.

- **Differentials** include two- and four-pinion open bevel layouts. `SideBore` sets both coaxial outputs. Select a module, then use `CarrierAngle` and `SplitAngle` to adjust the output angles to the sum and difference of these two values. The housing, bearings, retainers and half shafts are omitted.
- **Shaft couplings** include rigid, split clamp, slit beam and Oldham couplings. Select both bore sizes for a stepped coupling. The Oldham hubs also support the shaft profiles below.
- **Shaft adapters** include reducing sleeves, four-hole flanged hubs and socket extensions. The last two accept a custom shaft profile. The split sleeve has a circular bore.
- **Linear guides** include miniature MGN C and H rails, supported round shafts, twin rods and a dovetail slide. Set `Length` before moving the carriage with `Position` from its midpoint. The slides are simplified layouts.

Run `python3 tools/cad/differentials.py`, `python3 tools/cad/couplings.py` or `python3 tools/cad/linear_guides.py` to regenerate the corresponding families. The original rigid coupling remains in `tools/cad/motion.py`.

## Motors, supports and enclosure parts

Select a NEMA 11, 14, 17 or 23 stepper by frame, body length and shaft diameter. **Matching stepper motor bracket** follows the frame. In SolidCraft, play **One shaft turn** or set `ShaftAngle` to 1.8° for one step. The shaft projection starts at the mounting face. The motors omit wiring and windings.

Use SK or SHF clamps for stationary round guides. Choose KP pillow blocks or KFL flange bearings for rotating shafts. The matching links preserve the bore in either direction. Set `ShaftAngle` to move the inner ring and orbit the balls. The compact bearings omit insert tilt, individual ball spin, set screws and the cage.

Under **Enclosures & frames**, set `Length` on tubes, angles, channels, flat bars and slotted DIN rails. The rail centers the slot pattern after a length change. Filter panel components by hole diameter. Use the clip cutout for a retained LED and check that the leads extend beyond its sleeve. For the momentary switch, vary `Press` from zero to `Travel` to seat the contact bridge.

Choose a grommet by cable diameter, panel hole and thickness. Tie mounts link to a strap that clears the slot in both directions. Feet, isolators and clips show their unloaded shape. Check the nominal dimensions against the specific part before machining a panel or frame.

## Fixture, cooling and equipment layouts

Start with the nearest size in **Config Table**. Edit the independent dimensions under **Parameters → Named**. Switching to a different row restores that row's inputs. Each part page lists the relevant controls and dimensions.

- Try `fan 80x80x25` or `blower 5015`. Axial fan accessories match the frame width, hole spacing and hole diameter. Play **One impeller turn** in SolidCraft to rotate the wheel on its joint.
- Choose an encoder disk by bore or slot count. For one slot interval set `ShaftAngle` to `360 deg / Slots`. Handwheels, cranks, dial knobs and encoder disks also support **Shaft mounting**.
- Search for `SMD 0603`, `PCB 85x56` or `індуктивний датчик M18` to open a specific size. Match headers by pitch and check the socket depth. Use the sensor bracket's panel hole to locate the sensor.
- Use **Hose ID** for barbed ends and **Tube OD** for socket fittings. The tank and its cover share a fixing pattern. Check actual tolerances and seals separately.

These are nominal mechanical layouts. Electronics represent physical envelopes and contact locations. Fluid and cooling parts provide geometry without pressure, flow or thermal ratings.

The generators in `tools/cad/` use `component.py` to write each selected size with its editable table. Run a generator from the project root with Python 3. For example, `python3 tools/cad/cooling_parts.py axial-fan` regenerates the axial fans and checks the motion study.

| Parts | Generator |
| --- | --- |
| Locators, jigs, tooling and clamps | `fixture_parts.py` |
| Sensors and encoder disks | `sensor_parts.py` |
| Knobs, levers, handwheels and cranks | `operator_parts.py` |
| Fans, brackets and duct adapters | `cooling_parts.py` |
| Frame plates, corners, caps and ventilation | `frame_hardware.py` |
| Rivets, nuts, washers and board supports | `shop_fasteners.py` |
| Boards, packages, connectors and heat sinks | `electronic_parts.py` |
| Cable entry, terminals, ducts and busbars | `wiring_parts.py` |
| Hose ends, pipe sockets, flanges and tanks | `fluid_parts.py` |

## Shafts and hub profiles

In **Shaft mounting** choose a position and one of up to three stock sizes at or below the nominal bore. Both key options start at 6 mm.

| Profile | Matching stock and editing |
| --- | --- |
| Round | Plain shaft of the chosen diameter |
| D-hole | D shaft with one flat, controlled by `ShaftFlatDepth` |
| Hex-hole | Hex bar sized between opposite flats. The native bore dimension and the shaft's `Diameter` both measure this width. |
| Internal key hole | Slots in the hub and shaft accept a separate parallel key. |
| External key hole | An integral hub key projects into the external groove of the shaft. |

The key controls set the width and radial depth of the hub slot or projection. The separate matching shaft page also lets you pick the length. Check clearances, torque capacity and axial retention for your application.

The static build writes each supported choice to `data/<part>/mounts/<size>/<position>-<profile>-<diameter>.sc`. The download and editor use this same native file. The selector changes one position at a time, including both members of a shared intermediate shaft. Other positions retain their catalog sizes. Saved links keep the selection. Changing the base size restores the catalog bore.

The main preview uses the original mesh so motion playback remains available. The dimensioned section shows the actual selected bore. In SolidCraft use the named bore parameter and `ShaftFlatDepth` or `ShaftKeyWidth` and `ShaftKeyDepth`. A table row change may reset the shaft diameter. Recheck the key and hub dimensions after any edit.

Run `python3 tools/cad/shafts.py` to regenerate shaft stock. The build combines the stock sizes with the local wheel axes from `tools/shaft-targets.mjs` and native cuts in `tools/shaft-profile.mjs`. Only files under the build target contain the derived mechanism combinations.

## Gears, belts and chains

Browse [individual gears](catalog/motion/gears/index.yml), [gear drives](catalog/motion/gear-drives/index.yml), [belt drives](catalog/motion/belt-drives/index.yml) and [chain drives](catalog/motion/chain-drives/index.yml). Use **Drive type** to compare assemblies at the same input speed. The configurator keeps compatible settings across families. The ring and planetary drives synchronize the ratio and tooth count selectors. Every selection resolves to a complete native assembly.

Search by module, tooth count, pitch or ratio. Try `m1.5 z24`, `рейкова передача м2 z24`, `timing belt p5` or `ланцюгова передача 12,7 2:1`. Each folder's README describes the editable parameters and checks.

| Geometry | Generator under `tools/cad/` |
| --- | --- |
| Spur gears with keyed hubs | `motion.py --item spur-gear` |
| Helical and herringbone gears | `helical.py` |
| Sectors | `sectors.py` |
| Internal gears and pairs | `ring_gears.py` |
| Bevel gears and right-angle pairs | `bevel.py` |
| Single and compound spur drives | `gear_trains.py` |
| Racks and rack drives | `racks.py` |
| Planetary sets with fixed ring | `planetary.py` |
| Additional face widths for spur, compound, internal, planetary and rack drives | `drive_widths.py` |
| Helical and herringbone pairs | `helical_drives.py` |
| Straight and spiral bevel reductions | `cone_drives.py` |
| Hypoid pairs with offset shafts | `hypoid.py` |
| Worm and wheel drives | `worm_drives.py` |
| Flat, V-belt and timing drives | `belt_drives.py` |
| Single and duplex roller chain drives | `chain_drives.py` |

Run generators with Python from the repository root. After rebuilding a family with extra face widths, run `python3 tools/cad/drive_widths.py --item <family-id>`. Run the matching configuration script after rebuilding a family. The scripts under `tools/cad/` are `configure_pairs.py` for cylindrical gears and pairs, `configure_planetary.py` for planetary stages, `configure_remaining.py` for the other gear drives, `configure_belts.py` for belts and pulleys, and `configure_chains.py` for chains. Re-render the affected cards after changing a default geometry. Keep body names in sync with [drive.ts](src/drive.ts), which uses the named meshes from each native export to preview motion. Chain previews reuse the exported inner and outer links with the occurrence transforms from the native file.

Use the slider for a specific input angle or Play for a slow sweep. The independent speed calculator accepts input rpm and gives ideal output rpm or linear rack speed in mm/s. Belt and chain speed is in m/s. Timing belts and chains advance by one pitch per input tooth. Flat and V-belt calculations assume no slip.

In SolidCraft, edit `LinkAdvance` to move the single or duplex chain by a whole number of pitches. Use `1` for one tooth forward, `-1` for one tooth back and `0` for the saved pose. Each link returns to its original location after 36 or 40 pitches, depending on the selected loop.

## Fasteners

| Family | Generator under `tools/cad/` |
| --- | --- |
| Base screw models and kits | `screws.py` followed by `configure_screws.py` |
| Slotted and flanged screws | `iso_screws.py` |
| Cross recessed screws ISO 7045, 7046-1 and 7047 | `cross_screws.py` |
| Partially threaded bolts ISO 4014 | `hex_bolts.py` |
| Shoulder screws ISO 7379 | `shoulder_screws.py` |
| Set screws ISO 4026, 4027, 4028 and 4029 | `set_screws.py` |
| Washers ISO 7090, 7091, 7092, 7093-2 and 7094 | `iso_washers.py` |
| Type B clevis pins ISO 2340 and 2341, dowel pins ISO 8734 and spring pins ISO 8752 | `iso_pins.py` |
| Nuts ISO 4033, 4034, 4036, 7040 and 10511 | `iso_nuts.py` |
| Printed-part fasteners and pilot strips | `plastic_screws.py` and `pilot_test_strip.py` |

Run `python3 tools/cad/check_threads.py` to verify full and partial threads in metric and self-tapping screw kits using the native CAD kernel.

### Screw dimensions

The local **Custom** form offers M3, M4, M5, M6, M8 and M10 for ISO 4762, DIN 912, DIN 7984, ISO 7380-1, ISO 10642, DIN 7991, ISO 4017, DIN 933 and DIN 931. ISO 4014 also offers M12, M14, M16 and M20. ISO 1207, 1580, 2009, 7380-2, 7045, 7046-1 and 7047 cover M3 to M6.

Measure from the underside of the head for protruding heads and from the top face for flat countersunk heads. For ISO 7047 measure from the rim, excluding the raised crown. Custom length and thread length use 0.01 mm increments. Blank thread length selects the automatic extent. M3 modeled threads are limited to 95 mm in this version of the CAD kernel. A selected head standard describes the reference geometry. An arbitrary custom length or thread extent may fall outside the standard product series.

## Model scope

Catalog images and parametric models are generated locally. Standard names describe nominal families. Bearing internals are illustrative and the custom timing pulley needs a matching belt profile.

Gear models are for layout and kinematic checks. The straight bevel flanks approximate back-cone involutes. The planetary set uses a virtual carrier, leaving its plates and pins to the host design. Verify tooth contact, tolerances, clearances and loads separately. For the configurable gears and gear pairs, use **Parameters** or **Config Table** to keep the matching profiles synchronized.

Spiral bevel and hypoid models use approximate flanks. The worm wheel uses a cylindrical helical profile. The timing belt teeth move continuously in the browser. In the native file the teeth stay fixed and the pulley grooves realign in 22.5° increments. The chain animation uses average speed and omits sag and individual roller spin.
