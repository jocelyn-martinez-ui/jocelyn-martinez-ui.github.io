"""Prepare three live native ad masters from the same layout and crop inputs as production."""
import base64
from io import BytesIO
import json
from pathlib import Path
import sys
from PIL import Image, ImageOps
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "display/source"))
from layouts import create  # noqa: E402

BRUME = ROOT.parent
FONTS = BRUME.parent / "assets/fonts"
ROLES = {
    "brand": ("713ca32c3c8b2ada", "DM Sans", "Bold"),
    "sans": ("713ca32c3c8b2ada", "DM Sans", "Medium"),
    "display": ("808d8d26b49135ab", "Barlow Condensed", "SemiBold"),
    "clock": ("3f5fbefcaebcac71", "DM Serif Display", "Regular"),
    "mono": ("7e3d7e3c7de8e8f7", "IBM Plex Mono", "Regular"),
}

def bitmap(layer):
    image = Image.open(BRUME / "images" / (layer["src"] + ".webp")).convert("RGB")
    size = tuple(int(layer[k]*2) for k in ("w", "h"))
    crop = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS, centering=layer["focus"])
    output = BytesIO()
    crop.save(output, format="JPEG", quality=90, optimize=True)
    return base64.b64encode(output.getvalue()).decode("ascii")

def register(layer):
    sx = min(x for x, _, _ in layer["segments"])
    sy = min(a for _, a, _ in layer["segments"])
    width = max(x for x, _, _ in layer["segments"]) - sx + layer["stroke"]
    height = max(b for _, _, b in layer["segments"]) - sy + layer["stroke"]
    d = " ".join(f"M{x-sx+layer['stroke']/2:.3f},{a-sy:.3f}V{b-sy:.3f}" for x,a,b in layer["segments"])
    layer.update(x=sx-layer["stroke"]/2, y=sy, w=width, h=height)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><path d="{d}" fill="none" stroke="{layer["color"]}" stroke-width="{layer["stroke"]}"/></svg>'

masters = {}
for key in ("300x250", "728x90", "320x50"):
    artwork = create(key)
    for layer in artwork:
        if layer["kind"] == "photo":
            layer["image"] = bitmap(layer)
        elif layer["kind"] == "text":
            file, family, style = ROLES[layer["font"]]
            font = TTFont(FONTS / (file + ".woff2"))
            unit, hhea = font["head"].unitsPerEm, font["hhea"]
            # Live text uses 100% line height; convert a baseline to the text box top.
            layer["top"] = layer["y"] - layer["size"]*(.5 + (hhea.ascent+hhea.descent)/(2*unit))
            layer["face"] = {"family": family, "style": style}
        elif layer["kind"] == "register":
            layer["svg"] = register(layer)
    masters[key] = artwork
assets = {key: (ROOT / "anatomy/identity" / (key+".svg")).read_text() for key in ("ivory", "amber", "plum")}
print("const INPUT = " + json.dumps({"masters": masters, "registers":assets},separators=(",",":")) + ";")
print(Path(__file__).with_name("make-masters.js").read_text())
