# SolidParts

Browse metric hardware, motion components and assemblies, choose a size and download an editable SolidCraft `.sc` file. Each 3D preview comes from the native model for that size. The models use nominal dimensions. Check fit and tolerances against the relevant drawings before manufacture.

## Run locally

Use Node.js 24 with npm and the SolidCraft CLI. Put `solidcraft-cli` on your `PATH` or set `SOLIDCRAFT_CLI` to the executable's full path. On macOS the build also checks `/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli`.

```sh
npm ci
npm run dev
```

Both `npm run dev` and `npm run build` rebuild `public/data/` from [catalog/index.yml](catalog/index.yml). The first run exports meshes with SolidCraft. Later runs reuse matching files in `.cache/geometry/`. After editing catalog files, run `npm run catalog` and reload the page.

## Check the site

```sh
npm test
npm run build
npx playwright install chromium --only-shell
npm run test:ui
```

`npm test` checks catalog records and native files without running SolidCraft. The build type-checks the app and writes the static site to `dist/`. Playwright starts a preview of that build at `http://127.0.0.1:4173/`. Set `TEST_BASE_URL` to test an existing deployment instead.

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

[GitHub Actions](.github/workflows/pages.yml) validates the source catalog, exports previews with SolidCraft 0.63.0, builds the frontend and runs Chromium tests. Pull requests stop after testing. A push to `main` or a manual run on `main` also deploys the static `dist/` artifact to GitHub Pages. The repository's Pages source must be **GitHub Actions**. The custom domain is `solidparts.defencore.com`. Keep the repository Pages domain setting and [CNAME](public/CNAME) in sync.

The browser passes the encoded absolute file URL to SolidCraft. The last deployment step checks the response from the custom domain for cross-origin access and a valid native archive. An HTTP preview on localhost supports downloading and 3D viewing. SolidCraft's hosted web application requires the files to be available over HTTPS.

Hash links preserve the chosen variant, including the optional `&kit=yes` flag. A copy in SolidCraft retains its native parameters. The site offers discrete, checked configurations. Change dimensions beyond those options in SolidCraft or generate another variant.

## Maintaining the catalog

- The groups and subgroups are directories with an `index.yml`. Each index can contain `groups`, `items` or both. The optional root `order` and `featured` arrays reference item IDs. An item outside those arrays still appears in the catalog and search.
- Add `keywords`, `application` and `principle` to the item record. Use `family: screw` and a unique `head` label to offer another screw style in the shared configurator.
- The native generators live in [tools/cad](tools/cad). To test a cut and check the resulting assembly for each of the four M6 screw heads, run `python3 tools/cad/screws.py --check-fit`. See the [lever example](catalog/mechanisms/levers/pivot-lever/README.md) for a complete host plate and working joint.
- Source images are renders of the original geometry. To update a high-resolution card after editing a model, run `python3 tools/render.py socket-head-cap` with the SolidCraft CLI, a C++20 compiler and ImageMagick 7. Omit the ID to rebuild all images. If the folder has no image, the regular site build uses a transparent SolidCraft snapshot.
- The site loads the catalog once and filters locally. It fetches a compressed mesh only for the selected configuration. The mesh contains exported normals and appearance colors. Manufacturing data and feature history stay in the native file.

## Gears and gear drives

The [gears](catalog/motion/gears/index.yml) and [gear drives](catalog/motion/gear-drives/index.yml) subgroups contain native parts and assemblies. Choose a module and the available tooth count, hand, width, shaft bore or ratio. For example, search for `m1.5 z24` or `рейкова передача м2 z24`. Individual part READMEs describe the editable parameters and checks.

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

Run generators with Python from the repository root. Re-render the affected cards after changing a default geometry. Keep body names in sync with [drive.ts](src/drive.ts), which uses the named meshes from each native export to preview motion. Use the slider for a specific input angle or Play for a slow sweep. The independent speed calculator accepts input rpm and gives output rpm or linear rack speed in mm/s.

## Model scope

Catalog images and parametric models are generated locally. Standard names describe nominal families. Bearing internals are illustrative and the custom timing pulley needs a matching belt profile.

Gear models are for layout and kinematic checks. The straight bevel flanks approximate back-cone involutes. The planetary set uses a virtual carrier, leaving its plates and pins to the host design. Verify tooth contact, tolerances, clearances and loads separately. Editing a helical or herringbone component with Edit Gear in SolidCraft 0.63.0 can reset its body material. Reassign steel after editing when material properties matter.
