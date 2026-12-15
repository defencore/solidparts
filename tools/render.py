"""Render transparent catalog images from the default native SolidCraft files.

Run python3 tools/render.py [item-name ...] from the checkout.
Requires SolidCraft CLI, a C++20 compiler and ImageMagick 7.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = os.getenv("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli") or (
    "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
)
# Camera angles are azimuth, elevation and clockwise roll, in degrees.
ANGLES = {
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
}
RESOLUTION = {"spur-gear": 1360, "ball-bearing": 1080, "pivot-lever": 1080}


def render(source, folder, renderer):
    slug = source.parent.name
    print(f"Rendering {slug}", flush=True)
    mesh = folder / slug
    subprocess.run([CLI, "run", source, "--quiet", "--out", mesh.with_suffix(".obj")], check=True)
    width = RESOLUTION.get(slug, 720)
    size = width * 2
    angles = ANGLES.get(slug, (40, 35, 0))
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
