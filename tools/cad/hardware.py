"""Regenerate nuts, washers, pins and spacers from SolidCraft command scripts.

Usage: python3 tools/cad/hardware.py [hex-nut ...]
The .sc files are served as static assets. Only maintainers need the CLI.
"""

import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

CATALOG = Path(__file__).resolve().parents[2] / "catalog" / "fastening"
CLI = (os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli")
       or "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")

# Nominal millimetres. The first entry in each table is the default size.
# Thread: pitch, across flats, regular height, thin height (ISO 4032 / 4035)
NUTS = {
    6: (1, 10, 5.2, 3.2), 3: (0.5, 5.5, 2.4, 1.8), 4: (0.7, 7, 3.2, 2.2),
    5: (0.8, 8, 4.7, 2.7), 8: (1.25, 13, 6.8, 4), 10: (1.5, 16, 8.4, 5),
}
# Screw: bore, OD and thickness (ISO 7089), OD and thickness (ISO 7093-1)
WASHERS = {
    6: (6.4, 12, 1.6, 18, 1.6), 3: (3.2, 7, 0.5, 9, 0.8), 4: (4.3, 9, 0.8, 12, 1),
    5: (5.3, 10, 1, 15, 1), 8: (8.4, 16, 1.6, 24, 2), 10: (10.5, 20, 2, 30, 2.5),
}
# Screw: bore, radial section width, section thickness (DIN 127 B)
SPLIT = {
    6: (6.1, 2.5, 1.6), 3: (3.1, 1.3, 0.8), 4: (4.1, 1.5, 0.9),
    5: (5.1, 1.8, 1.2), 8: (8.1, 3, 2), 10: (10.2, 3.5, 2.2),
}
# Pin diameter: axial chamfer length (ISO 2338)
PINS = {6: 1.2, 3: 0.5, 4: 0.63, 5: 0.8, 8: 1.6, 10: 2}
# Preferred catalog sizes for generic spacers
STANDOFFS = {3: 5.5, 4: 7, 5: 8, 6: 10}
SLEEVES = {6: (6.6, 10), 3: (3.4, 6), 4: (4.5, 8), 5: (5.5, 9), 8: (9, 14), 10: (11, 16)}


def mm(value):
    return f"{value:g} mm"


def command(tag, **params):
    return {"command": tag, "params": params}


def profile(name, points, plane="XZ", offset=0):
    # The XZ sketch's positive y axis points along negative world Z.
    return [
        command("sketch.create", name=name, plane=plane, offset=offset),
        command("sketch.line", points=points, closed=True),
        command("sketch.solve"),
        command("sketch.finish"),
    ]


def obround_profile(name, first, last, width):
    """Horizontal slot specified by its two arc centers and full width."""
    # Pin the arc centers directly. An overall-length slot can switch tangent
    # solutions when a saved configuration shrinks by more than a radius.
    radius = width + '/2'
    return [
        command('sketch.create', name=name, plane='XY'),
        command('sketch.arc.center_point', center=[last, 0],
                start=[last, '-' + radius], end=[last, radius]),
        command('sketch.line', points=['a1.end', [first, radius]], infer=False),
        command('sketch.arc.center_point', center=[first, 0], start='l1.end', end=[first, '-' + radius]),
        command('sketch.line', points=['a2.end', 'a1.start'], infer=False),
        command('sketch.solve'),
        command('sketch.finish'),
    ]


def hexagon(name, width, offset=0):
    r = f"{width}/sqrt(3)"
    h = f"{width}/2"
    return profile(name, [
        [r, "0"], [r+"/2", h], ["-"+r+"/2", h], ["-"+r, "0"],
        ["-"+r+"/2", "-"+h], [r+"/2", "-"+h],
    ], "XY", offset)


def threaded(body, p):
    # Turn circular ends on the blank, then mill wrench flats. A planar
    # chamfer on six edges would lose the curved boundary on each flat.
    d = p["Nominal"]
    return [
        *profile("Blank section", [
            ["Nominal/2", "0"], ["Width*0.475", "0"],
            ["Width*0.6", "-Width/8/sqrt(3)"],
            ["Width*0.6", "Width/8/sqrt(3)-Height"],
            ["Width*0.475", "-Height"], ["Nominal/2", "-Height"],
        ]),
        command("solid.revolve", name="Turn both chamfers", axis="Z", body_name=body),
        *hexagon("Wrench flats", "Width", "-Height"),
        command("solid.extrude", name="Mill six flats", distance="Height*3", operation="intersect"),
        command("solid.thread", name=f"M{d} tapped through", face=[d / 2, 0, p["Height"] / 5],
                designation=f"M{d}", modeled=True, tip="both", **{"class": "6H"}),
    ]


def round_body(body, p):
    # Small deburred rims on both the bore and outside diameter.
    return [
        *profile("Annular section", [
            ["Bore/2+EdgeBreak", "0"], ["Outer/2-EdgeBreak", "0"],
            ["Outer/2", "-EdgeBreak"], ["Outer/2", "EdgeBreak-Height"],
            ["Outer/2-EdgeBreak", "-Height"], ["Bore/2+EdgeBreak", "-Height"],
            ["Bore/2", "EdgeBreak-Height"], ["Bore/2", "-EdgeBreak"],
        ]),
        command("solid.revolve", name="Turn ring and break edges", axis="Z", body_name=body),
    ]


def split_ring(body, p):
    return [
        *profile("Wire section", [
            ["Bore/2", "0"], ["Bore/2+Band", "0"],
            ["Bore/2+Band", "-Thickness"], ["Bore/2", "-Thickness"],
        ]),
        command("solid.coil", name="Helical split", sketch="Wire section", axis="Z",
                turns=0.975, height="Height-Thickness", body_name=body),
        command("browser.visibility", items=["Wire section"], visible=False),
    ]


def pin(body, p):
    end = "Diameter/2-Lead*tan(15 deg)"
    return [
        *profile("Pin section", [
            ["0", "0"], [end, "0"], ["Diameter/2", "-Lead"],
            ["Diameter/2", "Lead-Height"], [end, "-Height"], ["0", "-Height"],
        ]),
        command("solid.revolve", name="Turn pin and lead-ins", axis="Z", body_name=body),
    ]


COMMENTS = {
    "Nominal": "Choose the matching designation in the Thread feature when changing size.",
    "Width": "Distance between opposing wrench flats.",
    "Height": "Overall axial distance from the XY plane.",
    "Bore": "Inside diameter on the common Z axis.",
    "Outer": "Outside diameter on the common Z axis.",
    "EdgeBreak": "Equal legs of the 45 degree rim chamfers.",
    "Diameter": "Nominal diameter of the cylindrical locating surface.",
    "Lead": "Axial length of each end chamfer.",
    "Band": "Radial width of the rectangular spring section.",
    "Thickness": "Axial thickness of the spring section.",
}


def script(item, p):
    body = item["name"]
    return {"commands": [
        *(command("parameters.add", name=k, expression=mm(v), favorite=True,
                  comment=COMMENTS[k]) for k, v in p.items()),
        *item["build"](body, p),
        command("material.assign", bodies=[body], material=item["material"]),
        command("appearance.assign", bodies=[body], color=item["color"],
                pbr=dict(metallic=1, roughness=0.32, dielectric_ior=1.5)),
    ]}


def validate(report, p, item):
    assert report["body_count"] == 1, report
    body = report["bodies"][0]
    assert body["closed"] and body["material"] == item["material"], body
    assert all(not entry["error"] and not entry["warning"] for entry in report["timeline"]), report
    assert all(s["dof"] == 0 and s["profiles"] == 1 and s["wires_ok"] for s in report["sketches"]), report
    assert {a["name"]: a["value"] for a in report["params"]} == p, report
    if "Width" in p:
        # Verify the flats and corners, both thread mouths and helical faces.
        w = p["Width"]
        x, y = w / math.sqrt(3), w / 2
        assert body["face_types"]["cone"] >= 4 and body["face_types"]["other"] >= 2, body
    elif "Band" in p:
        x = y = p["Bore"] / 2 + p["Band"]
        assert body["face_types"]["other"] >= 2, body
    elif "Outer" in p:
        x = y = p["Outer"] / 2
        assert body["face_types"]["cone"] == 4 and body["face_types"]["cylinder"] == 2, body
    else:
        x = y = p["Diameter"] / 2
        assert body["face_types"]["cone"] == 2 and body["face_types"]["cylinder"] == 1, body
    expected = [-x, -y, 0, x, y, p["Height"]]
    actual = body["bbox"]["min"] + body["bbox"]["max"]
    assert all(abs(a-b) < 0.001 for a, b in zip(actual, expected)), (actual, expected)


def title(item, config):
    sizes = " x ".join(config["options"].values())
    standard = "" if item["standard"] == "Metric" else " - " + item["standard"]
    return f"{item['name']} {sizes}{standard}"


def build(temp, label, steps):
    native = temp / (label + ".sc")
    data = temp / "steps.json"
    data.write_text(json.dumps(steps))
    subprocess.run([CLI, "run", data, "--save", native,
                    "--param-check", "strict", "--quiet"], check=True)
    # Keep the editable native document. SolidCraft reconstructs caches on open.
    model = temp / "part.sc"
    with ZipFile(native) as src, ZipFile(model, "w") as dst:
        for f in src.infolist():
            if not f.filename.startswith("cache/"):
                dst.writestr(f, src.read(f), compress_type=ZIP_DEFLATED)
    return model


def evaluate(model, *args):
    return json.loads(subprocess.check_output([CLI, "eval", model, *args]))


def generate(item, config, params, path, default):
    with TemporaryDirectory() as temp:
        model = build(Path(temp), title(item, config), script(item, params))
        validate(evaluate(model), params, item)
        if default:
            # Confirm an edited parameter rebuilds the delivered cache-free design.
            taller = round(params["Height"] * 1.1, 5)
            report = evaluate(model, "--param", f"Height={taller}")
            validate(report, {**params, "Height": taller}, item)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(model, path)
        print(path.relative_to(CATALOG), flush=True)


# Editable defaults for CAD placement, independent of the purchased dimensions.
THROUGH = 40
PLAY = 0.30  # Total across-flats allowance
RECESS = 0.20  # Nut face below the surface


def make_seat(item, config, p, path):
    # The tool alone is for subtraction from a host. The part shares its datum
    # and angular orientation so a later insertion requires no second offset.
    is_nut = item["group"] == "nuts"
    bore = SLEEVES[p["Nominal"]][0] if is_nut else p["Diameter"]
    params = {"Bore": bore, "ThroughDepth": THROUGH}
    if is_nut:
        params.update(PocketWidth=p["Width"] + PLAY, PocketDepth=p["Height"] + RECESS)
    cmds = [command("parameters.add", name=k, expression=mm(v), favorite=True)
            for k, v in params.items()]
    name = "CUT TOOL - Mounting seat"
    if is_nut:
        cmds += [
            *hexagon("Nut trap", "PocketWidth"),
            command("solid.extrude", name="Socket envelope", distance="PocketDepth", body_name=name),
            command("solid.cylinder", name="Through clearance", diameter="Bore", height="ThroughDepth",
                    operation="join", base=[0, 0, "-ThroughDepth"]),
        ]
    else:
        cmds.append(command("solid.cylinder", name="Pin bore", diameter="Bore",
                            height="ThroughDepth", body_name=name))
    cmds.append(command("appearance.assign", bodies=[name], color="#0aa5c9", opacity=0.35))
    label = f"{item['name']} {next(iter(config['options'].values()))} - Seat tool"
    with TemporaryDirectory() as temp:
        model = build(Path(temp), label, {"commands": cmds})
        for depth in (THROUGH, 32):
            report = evaluate(model, "--param", f"ThroughDepth={depth}")
            body, = report["bodies"]
            assert body["closed"] and body["face_types"]["cylinder"] == 1
            assert all(not f["error"] and not f["warning"] for f in report["timeline"])
            assert all(s["dof"] == 0 for s in report["sketches"])
            if is_nut:
                w = params["PocketWidth"]
                x, y, low, high = w / math.sqrt(3), w / 2, -depth, params["PocketDepth"]
                assert body["face_types"]["plane"] == 9, body
            else:
                x, y, low, high = bore / 2, bore / 2, 0, depth
            expected = [-x, -y, low, x, y, high]
            actual = body["bbox"]["min"] + body["bbox"]["max"]
            assert all(abs(a-b) < 0.001 for a, b in zip(expected, actual)), (expected, actual)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(model, path)
        print(path.relative_to(CATALOG), flush=True)


def seats(key):
    item = ITEMS[key]
    if item["group"] not in ("nuts", "pins"):
        return
    folder = CATALOG / item["group"] / key
    done = set()
    for config, params in item["sizes"]:
        file = folder / config["seatModel"]
        if file not in done:
            make_seat(item, config, params, file)
            done.add(file)


def variant(key, options, params, specs, seat, tool=None):
    row = dict(id=key, options=options, specs=specs, seat=seat)
    if tool:
        row["seatModel"] = f"seats/{tool}.sc"
    return row, params


def taps(standoff=False, thin=False):
    for d in (STANDOFFS if standoff else NUTS):
        pitch, flats, regular, low = NUTS[d]
        series = [12, 8, 16, 20] if standoff else [low if thin else regular]
        for h in series:
            width = STANDOFFS[d] if standoff else flats
            key = f"m{d}"
            options = {"Thread": f"M{d}"}
            if standoff:
                key += f"-{h}"
                options["Length"] = mm(h)
            specs = {"Pitch": mm(pitch), "Across flats": mm(width),
                     "Thread class": "6H", "Thread depth": "Through"}
            if not standoff:
                specs["Height"] = mm(h)
            seat = {"Mating thread": f"M{d} × {pitch:g}", "Bearing face": mm(width*0.95),
                    "Wrench size": mm(width)}
            if not standoff:
                seat.update({"Pocket across flats": mm(width + PLAY), "Pocket depth": mm(h + RECESS),
                             "Clearance hole": mm(SLEEVES[d][0]), "Through depth": mm(THROUGH)})
            yield variant(key, options, dict(Width=width, Height=h, Nominal=d), specs, seat,
                          None if standoff else key)


def plain_washers(large=False):
    for d, (bore, outer, thickness, wide, thick) in WASHERS.items():
        if large:
            outer, thickness = wide, thick
        params = dict(Bore=bore, Outer=outer, Height=thickness, EdgeBreak=round(thickness/20, 4))
        specs = {"Bore": mm(bore), "Outside diameter": mm(outer), "Thickness": mm(thickness)}
        seat = {"Screw size": f"M{d}", "Radial clearance": mm((bore-d)/2), "Stack height": mm(thickness)}
        yield variant(f"m{d}", {"Screw size": f"M{d}"}, params, specs, seat)


def springs():
    for d, (bore, band, thickness) in SPLIT.items():
        params = dict(Bore=bore, Thickness=thickness, Band=band, Height=thickness*2)
        specs = {"Bore": mm(bore), "Outside diameter": mm(bore+2*band),
                 "Section width": mm(band), "Thickness": mm(thickness)}
        seat = {"Screw size": f"M{d}", "Free height": mm(thickness*2), "Flat height": mm(thickness)}
        yield variant(f"m{d}", {"Screw size": f"M{d}"}, params, specs, seat)


def dowels():
    for d, lead in PINS.items():
        for h in [20, 18, 24, 30]:
            params = dict(Diameter=d, Lead=lead, Height=h)
            specs = {"End angle": "15°", "Lead length": mm(lead), "Pin tolerance": "h8"}
            seat = {"Nominal bore": mm(d), "Straight land": mm(h-2*lead), "Datum": "Z axis"}
            seat["Through depth"] = mm(THROUGH)
            yield variant(f"d{d}-{h}", {"Diameter": mm(d), "Length": mm(h)}, params, specs, seat, f"d{d}")


def sleeves():
    for d, (bore, outer) in SLEEVES.items():
        lengths = [12, 8, 16, 20]
        if d == 4:
            lengths.append(10)
        for h in lengths:
            params = dict(Bore=bore, Outer=outer, Height=h, EdgeBreak=0.2)
            specs = {"Bore": mm(bore), "Outside diameter": mm(outer), "Wall": mm((outer-bore)/2)}
            seat = {"Screw size": f"M{d}", "Radial clearance": mm((bore-d)/2), "Stack height": mm(h)}
            yield variant(f"m{d}-{h}", {"Screw size": f"M{d}", "Length": mm(h)}, params, specs, seat)


ITEMS = {
    "hex-nut": dict(group="nuts", name="Hex nut", standard="ISO 4032",
                    material="Steel", color="#acb6bf", build=threaded, sizes=list(taps())),
    "thin-hex-nut": dict(group="nuts", name="Thin hex nut", standard="ISO 4035",
                         material="Steel", color="#88949f", build=threaded, sizes=list(taps(thin=True))),
    "flat-washer": dict(group="washers", name="Flat washer", standard="ISO 7089",
                        material="Steel", color="#b6c1c9", build=round_body, sizes=list(plain_washers())),
    "large-washer": dict(group="washers", name="Large flat washer", standard="ISO 7093-1",
                         material="Stainless Steel", color="#c3c9cf", build=round_body,
                         sizes=list(plain_washers(large=True))),
    "spring-washer": dict(group="washers", name="Split spring washer", standard="DIN 127 B",
                          material="Steel", color="#535c6a", build=split_ring, sizes=list(springs())),
    "dowel-pin": dict(group="pins", name="Dowel pin", standard="ISO 2338",
                      material="Steel", color="#a3b0bc", build=pin, sizes=list(dowels())),
    "hex-standoff": dict(group="spacers", name="Hex standoff", standard="Metric",
                         material="Brass", color="#d9ac5b", build=threaded, sizes=list(taps(standoff=True))),
    "round-spacer": dict(group="spacers", name="Round spacer", standard="Metric",
                         material="Aluminum", color="#c4cdd3", build=round_body, sizes=list(sleeves())),
}


def write_item(item, folder):
    # Only the sizing rows are generated. The descriptive text and contributor
    # notes are authored alongside each item in the catalog directory.
    path = folder / "item.yml"
    header, delimiter, _ = path.read_text(encoding="utf-8").partition("\nvariants:\n")
    if not delimiter:
        raise ValueError(f"{path}: expected a variants section")
    lines = [header.rstrip(), "variants:"]
    for data, _ in item["sizes"]:
        lines.append(f"  - id: {data['id']}")
        for field in ("options", "specs", "seat"):
            values = data[field].copy()
            if field == "specs":
                values["Material"] = item["material"]
            lines.append(f"    {field}:")
            lines.extend(f"      {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items())
        if "seatModel" in data:
            lines.append(f"    seatModel: {data['seatModel']}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(selected):
    unknown = set(selected) - ITEMS.keys()
    if unknown:
        raise SystemExit(f"Unknown hardware items: {sorted(unknown)}")
    for key in selected or ITEMS.keys():
        item = ITEMS[key]
        folder = CATALOG / item["group"] / key
        for index, (config, params) in enumerate(item["sizes"]):
            path = folder / ("model.sc" if index == 0 else f"variants/{config['id']}.sc")
            generate(item, config, params, path, index == 0)
        seats(key)
        write_item(item, folder)


if __name__ == "__main__":
    main(sys.argv[1:])
