"""Build metric fasteners from nominal dimensions in millimetres.

Run python3 tools/cad/fasteners.py [flange-nut ...] from the project root.
The README in each part directory describes the placement and parameters.
"""
import json
import math
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from hardware import CATALOG, build, command, evaluate, hexagon, mm, profile


def nuts():
    # Thread, pitch, across flats, height, flange OD and rim thickness.
    for d, pitch, w, h, od, rim in [
        (6, 1, 10, 6, 14.2, 1.1),
        (5, .8, 8, 5, 11.8, 1),
        (8, 1.25, 13, 8, 17.9, 1.2),
        (10, 1.5, 15, 10, 21.8, 1.5),
        (12, 1.75, 18, 12, 26, 1.8),
    ]:
        yield (dict(id=f"m{d}", options={"Thread": f"M{d}"},
                    specs={"Pitch": mm(pitch), "Across flats": mm(w), "Height": mm(h),
                           "Flange diameter": mm(od), "Flange thickness": mm(rim),
                           "Class": "10", "Finish": "Zinc plated", "Material": "Steel"},
                    seat={"Wrench size": mm(w), "Mating thread": f"M{d} × {pitch:g}"}),
               dict(Nominal=d, Width=w, Height=h, FlangeOD=od, Rim=rim))


def nut(body, p):
    d = p["Nominal"]
    return [
        *profile("Crown section", [
            ["0", "-Rim/2"], ["Width*0.6", "-Rim/2"],
            ["Width*0.6", "Width*0.075-Height"], ["Width*0.47", "-Height"], ["0", "-Height"],
        ]),
        command("solid.revolve", name="Turn crown", axis="Z", body_name=body),
        *hexagon("Wrench flats", "Width", "-Height"),
        command("solid.extrude", name="Mill six flats", distance="Height*3", operation="intersect"),
        *profile("Flange section", [
            ["0", "0"], ["FlangeOD/2-Rim*0.12", "0"], ["FlangeOD/2", "-Rim*0.12"],
            ["FlangeOD/2", "-Rim"], ["Width*0.45", "-Rim*1.8"], ["0", "-Rim*1.8"],
        ]),
        command("solid.revolve", name="Plain flange", axis="Z", operation="join"),
        command("solid.cylinder", name="Bore", diameter="Nominal", height="Height+2 mm",
                operation="cut", base=[0, 0, -1]),
        command("solid.thread", name=f"M{d} through thread", face=[d/2, 0, p["Height"]/2],
                designation=f"M{d}", modeled=True, tip="both", **{"class": "6H"}),
    ]


def pins():
    # Installed diameter, wall thickness. All pins are 20 mm long.
    for d, wall in [
        (6, .75), (4, .5), (5, .5),
        (8, .75), (10, 1),
    ]:
        yield (dict(id=f"d{d}-20", options={"Diameter": mm(d), "Length": mm(20)},
                    specs={"Wall thickness": mm(wall), "Material": "Spring steel"},
                    seat={"Nominal hole": mm(d), "Installed bore": mm(d-2*wall)}),
               dict(Diameter=d, Height=20, Wall=wall, Slot=wall*.8))


def pin(body, p):
    return [
        *profile("Spring section", [
            ["Diameter/2-Wall", "0"], ["Diameter/2-Wall/2", "0"], ["Diameter/2", "-Wall"],
            ["Diameter/2", "Wall-Height"], ["Diameter/2-Wall/2", "-Height"],
            ["Diameter/2-Wall", "-Height"],
        ]),
        command("solid.revolve", name="Sleeve with tapered ends", body_name=body, axis="Z"),
        command("solid.box", name="Longitudinal slot", operation="cut", corner=[0, "-Slot/2", -1],
                length="Diameter/2+1 mm", width="Slot", height="Height+2 mm"),
        command("material.create", name="Spring steel", density_g_cm3=7.85, color="#525d6c"),
    ]


def washers():
    # Screw, sleeve length, sleeve OD, bore, flange OD, flange thickness.
    for d, h, sleeve, bore, od, flange in [
        (6, 4, 8, 6.1, 12.2, 2),
        (3, 4, 4, 3.1, 6.2, 1),
        (4, 3, 6, 4.1, 8.4, 1.5),
        (5, 3, 7, 5.1, 10.2, 2),
        (8, 4, 10, 8.1, 14.2, 2.5),
    ]:
        yield (dict(id=f"m{d}", options={"Screw size": f"M{d}"},
                    specs={"Bore": mm(bore), "Sleeve diameter": mm(sleeve), "Sleeve height": mm(h),
                           "Flange diameter": mm(od), "Flange thickness": mm(flange),
                           "Overall height": mm(h+flange), "Material": "Nylon"},
                    seat={"Sleeve projection": mm(h), "Stack height": mm(flange)}),
               dict(Bore=bore, SleeveOD=sleeve, Height=h, FlangeOD=od, Flange=flange))


def washer(body, p):
    # The flange seats at Z = 0, with the sleeve projecting into the host along +Z.
    return [
        *profile("Shoulder section", [
            ["Bore/2", "Flange"], ["FlangeOD/2", "Flange"], ["FlangeOD/2", "0"],
            ["SleeveOD/2", "0"], ["SleeveOD/2", "-Height"], ["Bore/2", "-Height"],
        ]),
        command("solid.revolve", name="Molded shoulder", body_name=body, axis="Z"),
    ]


PARTS = {
    "flange-nut": ("nuts", nuts, nut, "#b3beca"),
    "slotted-spring-pin": ("pins", pins, pin, "#525d6c"),
    "shoulder-washer": ("washers", washers, washer, "#eee8d5"),
}


def check(report, p, material):
    body, = report["bodies"]
    assert body["closed"] and body["material"] == material and body["volume_mm3"] > 0
    assert all(not f["error"] and not f["warning"] for f in report["timeline"])
    assert all(s["dof"] == 0 and s["profiles"] == 1 and s["wires_ok"] for s in report["sketches"])
    radius = (p.get("FlangeOD") or p["Diameter"]) / 2
    x_max = radius
    if "Slot" in p:
        x_max = math.sqrt(radius**2 - (p["Slot"]/2)**2)
        assert body["face_types"]["cylinder"] == 2 and body["face_types"]["cone"] == 2
    elif "Nominal" in p:
        assert body["face_types"]["other"] >= 2 and body["face_types"]["plane"] >= 8
    else:
        assert body["face_types"]["cylinder"] == 3
    expected = [-radius, -radius, -p.get("Flange", 0), x_max, radius, p["Height"]]
    actual = body["bbox"]["min"] + body["bbox"]["max"]
    assert all(abs(a-b) < .001 for a, b in zip(actual, expected)), (actual, expected)


def generate(slug):
    group, variants, geometry, color = PARTS[slug]
    folder = CATALOG / group / slug
    item = folder / "item.yml"
    header = item.read_text().partition("\nvariants:")[0].rstrip()
    body = header.splitlines()[0].removeprefix("name: ")
    lines = [header, "variants:"]
    for i, (row, p) in enumerate(variants()):
        material = row["specs"]["Material"]
        plastic = material == "Nylon"
        steps = [
            *(command("parameters.add", name=k, expression=mm(v), favorite=True) for k, v in p.items()),
            *geometry(body, p),
            command("material.assign", bodies=[body], material=material),
            command("appearance.assign", bodies=[body], color=color,
                    pbr=dict(metallic=0 if plastic else .93, roughness=.52 if plastic else .31, dielectric_ior=1.5)),
        ]
        path = folder / ("model.sc" if i == 0 else f"variants/{row['id']}.sc")
        with TemporaryDirectory() as temp:
            native = build(Path(temp), body + " " + " x ".join(row["options"].values()), {"commands": steps})
            check(evaluate(native), p, material)
            taller = p["Height"] + 1
            check(evaluate(native, "--param", f"Height={taller} mm"), dict(p, Height=taller), material)
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(native, path)
        print("Checked", path.relative_to(CATALOG), flush=True)
        lines.append(f"  - id: {row['id']}")
        for key in ("options", "specs", "seat"):
            lines.append(f"    {key}: {json.dumps(row[key], ensure_ascii=False)}")
    item.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    for key in sys.argv[1:] or PARTS:
        generate(key)
