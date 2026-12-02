"""Build the 900 x 600 review plate, mask preview and layered Photoshop file.

Pillow and NumPy prepare two reversible corrections. GIMP 3 writes native layer
masks and reopens the resulting PSD to check its layer structure.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SOURCE = Path(__file__).resolve().parent
MATERIAL = SOURCE.parent
BRUME = MATERIAL.parents[2]
SIZE = (900, 600)


def curve_points(start, segments):
    points = [start]
    for p1, p2, p3 in segments:
        p0 = points[-1]
        for step in range(1, 33):
            t = step / 32
            points.append(tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
                                for a, b, c, d in zip(p0, p1, p2, p3)))
    return points


def subject_mask():
    # Coordinates follow the visible outside edge of this specific 900 px plate.
    # Boundary crosses under the metal neck so the unlit area under the rim stays open.
    points = curve_points((513, 291), [
        ((514, 218), (560, 152), (640, 145)),
        ((727, 136), (792, 191), (795, 291)),
        ((793, 296), (721, 302), (677, 301)),
        ((677, 313), (677, 328), (677, 335)),
        ((711, 338), (731, 349), (732, 380)),
        ((733, 418), (735, 450), (717, 458)),
        ((699, 468), (599, 467), (589, 457)),
        ((576, 449), (578, 425), (578, 378)),
        ((578, 350), (596, 340), (634, 335)),
        ((634, 325), (634, 311), (634, 301)),
        ((594, 301), (525, 300), (513, 293)),
    ])
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(1.25))


def rgb(values):
    return Image.fromarray(np.uint8(np.clip(values, 0, 255)))


def main():
    base = Image.open(BRUME / "images/plates/hero.webp").convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
    mask = subject_mask()
    source = np.asarray(base, dtype=np.float32)
    luma = source @ np.array([.2126, .7152, .0722], dtype=np.float32)
    # Lift the dense burgundy and rib valleys, with a roll-off into the real highlights.
    lift = np.maximum(0, 1-luma/172)**1.5
    glass = rgb(source + lift[:, :, None]*np.array([14, 10, 8]))
    y, x = np.mgrid[0:SIZE[1], 0:SIZE[0]]
    # Protect the product and stone. Cool the colored spill on the wall very gently.
    wall_weight = np.clip((428-y)/22, 0, 1) * (1-np.asarray(mask)/255)
    wall_weight *= np.exp(-(((x-390)/510)**2+((y-248)/255)**2)*.68)
    wall_mask = Image.fromarray(np.uint8(255*wall_weight)).filter(ImageFilter.GaussianBlur(1))
    neutral = rgb(source*.56 + luma[:, :, None]*.44 + np.array([1, 2, 3]))
    result = Image.composite(neutral, base, wall_mask)
    result = Image.composite(glass, result, mask)
    result.save(MATERIAL / "plum-graded.webp", quality=90, method=6)
    mask.save(MATERIAL / "plum-mask.png", optimize=True)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        base.save(work / "base.png")
        offsets = {}
        for name, plate, alpha in [("wall", neutral, wall_mask), ("glass", glass, mask)]:
            # Alpha is transferred to a real GIMP mask, which is stored in the PSD.
            plate = plate.copy()
            plate.putalpha(alpha)
            box = alpha.getbbox()
            offsets[name] = box[:2]
            plate.crop(box).save(work / (name + ".png"))
        (work / "offsets.json").write_text(json.dumps(offsets))
        env = {**os.environ, "BRUME_PLATE_LAYERS": str(work), "BRUME_PSD_PATH": str(MATERIAL / "plum-light-study.psd")}
        command = "exec(open(" + repr(str(SOURCE / "write_psd.py")) + ").read())"
        subprocess.run(["gimp-console", "-if", "--batch-interpreter=python-fu-eval", "-b", command, "--quit"],
                       env=env, check=True)
        with Image.open(work / "psd-composite.png") as reopened:
            reopened.convert("RGB").save(MATERIAL / "plum-graded.webp", quality=90, method=6)


if __name__ == "__main__":
    main()
