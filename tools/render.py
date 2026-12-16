"""Render transparent catalog images from the default native SolidCraft files.

Run python3 tools/render.py [item-name ...] from the checkout.
Requires SolidCraft CLI, a C++20 compiler and ImageMagick 7.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = os.getenv("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli") or (
    "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
)
# Camera angles are azimuth, elevation and clockwise roll, in degrees.
ANGLES = {
    "wire-edm": (-64, 18, 0),
    "edm-wire-feed": (-78, 15, 0),
    **{s: (-68, 26, 0) for s in ("edm-tool-lower-plate", "edm-tool-upper-plate", "edm-tool-jig",
                                "edm-tool-sheave", "edm-take-reel", "edm-take-pinion", "edm-tool-lever")},
    **{s: (32, -56, 0) for s in ('edm-guide','edm-guide-sleeve','edm-die-retainer',
                                  'edm-contact-adapter','edm-guide-adapter')},
    "printer-enclosed-mini": (-68, 16, 0),
    "printer-enclosed-large": (-85, 17, 0),
    "inductive-sensor": (42, 27, -38),
    "temperature-cartridge": (40, -30, -40),
    "optical-fork": (-66, 30, 0),
    "bar-load-cell": (-70, 33, 0),
    "sensor-angle-bracket": (30, 62, 0),
    "spray-bar": (40, 35, -46),
    "qfn-16-package": (48, -58, 0),
    "jumper-shunt": (58, -40, 0),
    "u-channel-heatsink": (-58, 35, 0),
    "box-header": (-67, 48, 0),
    "axial-resistor": (11, 11, 0),
    **{s: (65, 28, 0) for s in ('strap-clamp','fork-clamp','gooseneck-clamp','toe-clamp',
                                'machinist-parallel','soft-vise-jaw','step-block','vee-block')},
    **{s: (35, 60, 0) for s in ('indexing-plate','faceplate','fixture-grid-plate','drill-gauge-plate',
                                'slip-renewable-bushing')},
    **{s: (38, 24, -44) for s in ('dead-center','collet-block')},
    **{s: (45, 62, 0) for s in ('spoke-handwheel','dish-handwheel','perforated-handwheel',
                                'star-knob','dial-knob','axial-fan','radial-blower','encoder-disc')},
    "single-crank": (-68, 36, 0),
    "tapered-grip": (30, -24, -45),
    **{s: (34, 25, -48) for s in ('round-head-rivet', 'flat-head-rivet', 'countersunk-rivet', 'blind-rivet')},
    **{s: (34, -30, -48) for s in ('semi-tubular-rivet', 'split-rivet')},
    "barrel-nut": (24, 34, -35),
    **{s: (20, 46, 0) for s in ('straight-splice-plate','double-splice-plate','slotted-splice-plate')},
    **{s: (25, 63, 0) for s in ('elbow-joining-plate','tee-joining-plate','cross-joining-plate',
                               'triangular-joining-plate','gantry-end-plate')},
    **{s: (17, 64, 0) for s in ('fan-ring-grille','fan-slat-grille','fan-spacer','fan-gasket',
                               'rectangular-vent','round-vent')},
    **{s: (68, 57, 180) for s in ('sk-shaft-support', 'shf-shaft-support', 'kp-pillow-block', 'kfl-flange-unit')},
    **{s: (47, 57, -39) for s in ('square-tube', 'rectangular-tube', 'round-tube',
                                  'aluminum-angle', 'u-channel', 'flat-bar')},
    "din-rail": (65, 48, -45),
    **{f"profile-{section}": (32, 69, -36) for section in (2020, 2040, 2060, 2080, 3030, 4040)},
    "v-slot-carriage": (34, 36, -33),
    "t8-lead-screw": (24, 21, -54),
    "t8-screw-drive": (28, 18, -52),
    "t8-two-hole-nut": (-69, -42, -8),
    "t8-two-hole-drive": (-68, -21, -48),
    "geneva-drive": (28, 62, 0),
    "ratchet-drive": (35, 66, 0),
    "cam-follower": (45, 62, 5),
    "slider-crank": (35, 55, 0),
    "friction-wheel-pair": (42, 48, 0),
    "disc-variator": (50, 32, -5),
    "push-bar": (56, 32, -12),
    "plate-grip": (45, 47, 0),
    "packing-driver": (-48, 35, -25),
    "endless-web-sling": (40, 40, -35),
    "tread-wheel": (32, 42, -24),
    "floor-lock": (55, 24, 8),
    "beam-clamp": (61, 30, -12),
    "clevis-hitch": (39, 37, 12),
    "swivel-hoist-ring": (55, 55, -36),
    "tool-balancer": (30, 65, -55),
    "magnetic-pickup-head": (35, -23, -22),
    "cross-pin-pinion": (68, 34, -22),
    "slotted-channel": (64, 75, -5),
    "cable-carrier-link": (20, 21, -10),
    "pipe-saddle": (58, 24, 15),
    "fixed-caster": (32, 15, 6),
    "closed-eye-bolt": (65, 58, -40),
    "round-u-bolt": (70, 55, -40),
    "grooved-pin": (18, 30, -42),
    "blind-rivet-nut": (45, 40, -20),
    "threaded-rod": (30, 24, -54),
    "double-ended-stud": (30, 24, -54),
    "thumb-screw": (25, 32, -54),
    "male-female-standoff": (44, 30, -32),
    "butt-hinge": (30, 56, 15),
    "magnetic-contact": (65, 58, -20),
    "magnetic-catch": (50, 28, 8),
    "quarter-turn-latch": (60, -30, 20),
    "bridge-handle": (64, 30, 3),
    "slide-bolt": (55, 43, -11),
    "drawer-slide": (58, 40, -20),
    "linear-shaft": (32, 24, -48),
    "linear-actuator": (32, 24, -48),
    "shock-absorber": (32, 24, -48),
    "acme-lead-screw": (32, 24, -48),
    "tr-lead-screw": (32, 24, -48),
    "rod-end": (42, 42, 15),
    "linear-bearing-block": (52, 36, 16),
    "universal-joint": (65, 27, -40),
    "jaw-coupling": (46, 25, 34),
    "two-piece-shaft-collar": (64, 40, -18),
    "flat-belt-pulley": (32, 35, -25),
    "round-belt-pulley": (32, 35, -25),
    "v-groove-pulley": (32, 35, -25),
    "roller-chain-sprocket": (32, 53, -25),
    "chain-connecting-link": (68, 31, -15),
    "chain-pitch-gauge": (75, 48, 20),
    "chain-tensioner": (65, 54, 22),
    "flat-belt": (90, 45, 20),
    "round-belt": (90, 45, 20),
    "v-belt": (90, 45, 20),
    "edge-trim": (35, -22, 30),
    "seal-cord": (34, 24, -14),
    "bulb-seal": (34, 24, -14),
    "cover-gasket": (55, 44, 5),
    "door-track-hanger": (30, 23, -10),
    "slotted-lid-stay": (65, 55, -18),
    "hydraulic-door-closer": (-60, 32, -12),
    "hinged-hasp": (56, 43, -5),
    "draw-latch": (64, 44, -5),
    "window-handle": (24, 34, 12),
    "inline-speed-reducer": (40, 28, -42),
    "right-angle-reducer": (73, 12, 0),
    "mal-air-cylinder": (28, 27, -45),
    "sc-air-cylinder": (22, 27, -45),
    "pneumatic-tube": (32, 56, 45),
    "barrel-spring": (42, 12, -22),
    "hourglass-spring": (42, 12, -22),
    "eye-turnbuckle": (25, 52, -22),
    "wire-lanyard": (55, 55, 2),
    "s-hook": (27, 55, -20),
    "link-chain": (35, 28, -14),
    "wire-rope": (35, 26, -18),
    "twisted-cord": (32, 24, -45),
    "cable-tie": (52, 33, -12),
    "heat-set-insert": (34, 42, -30),
    "press-in-insert": (34, 42, -30),
    "flanged-threaded-insert": (34, 42, -30),
    "helical-thread-insert": (34, 42, -30),
    "spur-gear": (33, 41, -29),
    "internal-gear": (38, 42, -25),
    "internal-gear-pair": (114, 52, 18),
    "compound-gear-train": (127, 46, -4),
    "bevel-gear": (42, -32, -32),
    "miter-gear-pair": (115, -30, 24),
    "helical-gear-pair": (121, 30, 10),
    "herringbone-gear-pair": (-137, 23, -14),
    "worm-gear-drive": (-64, 48, 6),
    "bevel-gear-pair": (116, -28, 17),
    "spiral-bevel-gear-pair": (138, -35, -23),
    "hypoid-gear-pair": (135, -5, -160),
    "flat-belt-drive": (122, 47, 5),
    "timing-belt-drive": (58, 37, -15),
    "duplex-chain-drive": (124, 28, 14),
    "v-belt-drive": (73, 43, 46),
    "ball-bearing": (38, 55, 21),
    "miniature-ball-bearing": (35, 46, -18),
    "thin-section-bearing": (28, 44, 14),
    "sealed-ball-bearing": (24, 42, 18),
    "shielded-ball-bearing": (30, 38, -20),
    "flanged-ball-bearing": (30, -29, 26),
    "flanged-linear-bearing": (34, 39, -40),
    "two-bolt-flange-bearing": (62, 48, 5),
    "angular-contact-bearing": (34, 42, 24),
    "self-aligning-ball-bearing": (30, 47, -15),
    "cylindrical-roller-bearing": (36, 44, 23),
    "drawn-cup-needle-bearing": (35, 42, -19),
    "tapered-roller-bearing": (32, 38, 19),
    "linear-ball-bearing": (34, 40, -48),
    "spherical-plain-bearing": (22, 40, -18),
    "needle-thrust-bearing": (24, 42, -20),
    "thrust-ball-bearing": (31, 48, 14),
    "pivot-lever": (-56, 41, 0),
    "socket-head-cap": (12, 35, -54),
    "button-head": (20, 34, -51),
    "countersunk": (17, 32, -52),
    "hex-head": (27, 31, -55),
    "hex-bolt": (26, 32, -56),
    "shoulder-screw": (18, 33, -53),
    "cross-pan-head": (28, 36, -51),
    "cross-countersunk": (28, 36, -51),
    "cross-raised-countersunk": (28, 36, -51),
    "flat-point-set-screw": (21, 30, -54),
    "cone-point-set-screw": (21, -20, -54),
    "dog-point-set-screw": (21, -18, -54),
    "cup-point-set-screw": (21, -34, -54),
    "hardened-dowel-pin": (20, 28, 53),
    "heavy-spring-pin": (17, 31, -51),
    "clevis-pin": (24, 26, -54),
    "headless-clevis-pin": (24, 26, -54),
    "chamfered-washer": (30, 38, -20),
    "grade-c-washer": (23, 42, -28),
    "small-washer": (36, 44, 21),
    "extra-large-washer": (35, 40, 23),
    "slotted-cheese-head": (26, 35, -53),
    "slotted-pan-head": (26, 35, -53),
    "slotted-countersunk": (26, 35, -53),
    "flanged-button-head": (25, 34, -53),
    "plastic-pan-head": (21, 33, -53),
    "plastic-washer-head": (22, 34, -53),
    "pilot-test-strip": (-124, 50, 0),
    "disc-spring": (38, 28, 0),
    "leaf-spring": (12, 23, -18),
    "curved-spring-washer": (16, 30, -20),
    "double-torsion-spring": (27, 30, -46),
    "hooked-double-torsion-spring": (27, 30, -46),
    "hooked-spiral-spring": (-65, 77, -25),
    "bent-leg-torsion-spring": (45, 32, 15),
    "hook-end-torsion-spring": (45, 32, 15),
    "compression-spring": (40, 20, -31),
    "extension-spring": (40, 20, -31),
    "torsion-spring": (47, 38, 22),
    "conical-spring": (32, 20, 10),
    "spiral-spring": (22, 55, 25),
    "e-clip": (-50, 60, 25),
    "jis-e-clip": (-50, 60, 25),
    "external-circlip": (-50, 57, 22),
    "internal-circlip": (-50, 57, 22),
    "shaft-wire-ring": (-50, 50, 23),
    "bore-wire-ring": (-50, 50, 23),
    "hex-nut": (40, 40, 0),
    "grade-c-hex-nut": (40, 40, 0),
    "thin-hex-nut": (42, 42, 0),
    "flat-washer": (30, 40, -20),
    "large-washer": (38, 44, 25),
    "large-grade-c-washer": (38, 44, 25),
    "spring-washer": (41, 44, -12),
    "hex-standoff": (43, 33, 32),
    "dowel-pin": (12, 27, 55),
    "slotted-spring-pin": (16, 30, -50),
    "o-ring": (35, 44, -24),
    "copper-sealing-washer": (40, 39, 26),
    "rotary-shaft-seal": (36, 49, -23),
    "shoulder-washer": (38, 34, 23),
    "round-spacer": (28, 33, -36),
    "timing-pulley": (24, 32, -29),
    "rigid-coupling": (39, 30, 36),
    "shaft-collar": (46, 37, 0),
    "round-shaft": (20, 20, -18),
    "d-shaft": (20, 20, -18),
    "hex-shaft": (20, 20, -18),
    "two-pinion-differential": (55, 34, 15),
    "four-pinion-differential": (28, 35, 0),
    "split-clamp-coupling": (44, 32, 28),
    "slit-beam-coupling": (42, 27, -25),
    "oldham-coupling": (44, 24, -23),
    "shaft-reducing-sleeve": (28, 38, 18),
    "flange-hub-adapter": (35, 43, 16),
    "shaft-extension-adapter": (34, 28, -31),
    "flanged-bushing": (30, 35, 22),
    "pivot-pin": (27, 30, -48),
    "pivot-rotor": (-44, 45, 0),
    "pivot-base": (-49, 35, 0),
    "pivot-arm": (-44, 45, 0),
    "pivot-bushing": (24, 31, -11),
    "rubber-foot": (40, 59, 0),
    "stud-vibration-mount": (40, 28, -32),
    "socket-vibration-mount": (40, 45, -18),
}
RESOLUTION = {"spur-gear": 1360, "ball-bearing": 1080, "pivot-lever": 1080}


def render(source, folder, renderer):
    slug = source.parent.name
    print(f"Rendering {slug}", flush=True)
    mesh = folder / slug
    robot = "robotics" in source.parts
    machine = "machines" in source.parts
    tolerance = ["--chord", ".28" if machine else ".09"] if machine or robot or "machine-parts" in source.parts else []
    if slug.startswith("printer-open-"):
        tolerance = ["--chord", ".09"]
        # Separate the build plate and nozzle for the catalog thumbnail.
        tolerance.extend(["--param", "Cycle=77"])
    subprocess.run([CLI, "run", source, "--quiet", *tolerance, "--out", mesh.with_suffix(".obj")], check=True)
    width = RESOLUTION.get(slug, 720)
    size = width * 2
    angles = ANGLES.get(slug, (-60, 27, 0) if machine else (40, 35, 0))
    if robot:
        group = source.parents[1].name.removesuffix('-stock')
        angles = {"robots": (-62, 23, 0), "grippers": (-65, 25, 0),
                  "axis": (-57, 37, 0), "mobile": (-60, 22, 0),
                  "joint-motors": (-65, 54, 0)}.get(group, (-62, 32, 0))
    raw = mesh.with_suffix(".rgba")
    subprocess.run([renderer, mesh, *map(str, angles), str(size), raw], check=True)
    result = mesh.with_suffix(".webp")
    subprocess.run(
        [
            "magick", "-size", f"{size}x{size}", "-depth", "8", raw,
            "-resize", f"{width}x", "-quality", "94", "-define", "webp:method=5", result,
        ],
        check=True,
    )
    shutil.copyfile(result, source.with_name("render.webp"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", nargs="*", help="Item directory name(s). Default: all parts")
    args = parser.parse_args()
    # An assembly's portable model.sc can be absent on a fresh checkout.
    if not args.items or any(path.parent.name in args.items and (
            not path.with_name('model.sc').exists() or path.with_name('linked.sc').exists() or
            path.is_relative_to(ROOT / 'catalog/robotics') or path.is_relative_to(ROOT / 'catalog/cnc'))
            for path in (ROOT / 'catalog').rglob('item.yml')):
        subprocess.run([sys.executable, ROOT / 'tools/cad/linked_models.py'], check=True)
    models = {}
    for item in (ROOT / "catalog").rglob("item.yml"):
        options = sorted(item.parent.glob("*.sc"))
        if options:
            default = item.with_name("model.sc")
            models[item.parent.name] = default if default.exists() else options[0]
    bad = set(args.items) - models.keys()
    if bad:
        parser.error(f"Unknown items: {', '.join(sorted(bad))}")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        renderer = folder / "studio"
        subprocess.run([os.getenv("CXX", "c++"), "-std=c++20", "-O3",
                        Path(__file__).with_name("studio.cpp"), "-o", renderer], check=True)
        for slug in args.items or sorted(models):
            with tempfile.TemporaryDirectory() as work:
                render(models[slug], Path(work), renderer)


if __name__ == "__main__":
    main()
