"""Rebuild in the portfolio checkout with Python, Pillow, fontTools and brotli."""
from base64 import b64encode
import csv
from functools import lru_cache
import json
from html import escape
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from urllib.parse import urlencode
from zipfile import ZipFile, ZIP_DEFLATED

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont, ImageOps
from layouts import create, EDITIONS, FORMATS, MOTION, PRIMARY

OUT = Path(__file__).resolve().parents[1]
BRUME = OUT.parents[1]
PACKED_INPUTS = OUT / "source/assets"
IMAGES = PACKED_INPUTS / "images" if PACKED_INPUTS.is_dir() else BRUME / "images"
FONTS = PACKED_INPUTS / "fonts" if PACKED_INPUTS.is_dir() else BRUME.parent / "assets/fonts"
LANDING = "https://jocelyn-martinez-ui.github.io/brume/hours/"
FONT_TABLE = {
    "brand": ("713ca32c3c8b2ada", "DM Sans", 750, "dmsans"),
    "sans": ("713ca32c3c8b2ada", "DM Sans", 550, "dmsans"),
    "display": ("808d8d26b49135ab", "Barlow Condensed", 600, "barlowcondensed"),
    "clock": ("3f5fbefcaebcac71", "DM Serif Display", 400, "dmserifdisplay"),
    "mono": ("7e3d7e3c7de8e8f7", "IBM Plex Mono", 400, "ibmplexmono"),
}
SCALE = 3
GLYPHS = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:.,/–-"

def data_url(mime, binary):
    return f"data:{mime};base64,{b64encode(binary).decode('ascii')}"

@lru_cache(None)
def font_files(key):
    filename, family, weight, _ = FONT_TABLE[key]
    face = TTFont(FONTS / f"{filename}.woff2", recalcTimestamp=False)
    if "fvar" in face:
        face = instantiateVariableFont(face, {"wght": weight}, inplace=True)
    clip = subset.Subsetter()
    clip.populate(text=GLYPHS)
    clip.subset(face)
    outputs = []
    for flavor in (None, "woff2"):
        file = BytesIO()
        face.flavor = flavor
        face.save(file)
        outputs.append(file.getvalue())
    return tuple(outputs)

@lru_cache(None)
def pil_font(key, pixels):
    return ImageFont.truetype(BytesIO(font_files(key)[0]), round(pixels*SCALE))

def get_crop(layer, source, scale):
    image = Image.open(IMAGES / (source + ".webp")).convert("RGB")
    # Reveal the complementary detail from its center before the signature frame.
    focal = tuple(layer["focus"]) if source == layer["src"] else (.50,.55)
    return ImageOps.fit(image, (round(layer["w"]*scale), round(layer["h"]*scale)),
                        method=Image.Resampling.LANCZOS, centering=focal)

def photo_data(layer, src):
    out = BytesIO()
    get_crop(layer, src, 1.5).save(out, format="JPEG", quality=83, optimize=True)
    return data_url("image/jpeg", out.getvalue())

def svg(key, variant, layers):
    w,h = key.split("x")
    body = []
    style = []
    used = sorted({r["font"] for r in layers if r["kind"]=="text"})
    for face in used:
        style.append(f'@font-face{{font-family:br-{face};src:url("{data_url("font/woff2",font_files(face)[1])}") format("woff2");}}')
    for i,layer in enumerate(layers):
        kind = layer["kind"]; x,y=layer["x"],layer["y"]
        attributes = f'x="{x}" y="{y}"'
        if kind=="rect":
            node=f'<rect {attributes} width="{layer["w"]}" height="{layer["h"]}" fill="{layer["color"]}"/>'
        elif kind=="text":
            face=layer["font"]
            fallback=FONT_TABLE[face][1]
            node=(f'<text {attributes} font-family="br-{face}, {fallback}, sans-serif" '
                  f'font-size="{layer["size"]}" letter-spacing="{layer["tracking"]:.3f}" '
                  f'fill="{layer["color"]}">{escape(layer["text"])}</text>')
        elif kind=="register":
            path = " ".join(f"M{x},{top}V{bottom}" for x,top,bottom in layer["segments"])
            node = f'<path d="{path}" fill="none" stroke="{layer["color"]}" stroke-width="{layer["stroke"]:.2f}"/>'
        else:
            img_attrs=f'{attributes} width="{layer["w"]}" height="{layer["h"]}" preserveAspectRatio="none"'
            node=f'<image {img_attrs} xlink:href="{photo_data(layer, layer["src"])}"/>'
        body.append(f'<g id="layer-{i+1}" inkscape:label="{escape(layer["name"])}"><title>{escape(layer["name"])}</title>{node}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{alt(key,variant)}">'
            f'<title>{alt(key,variant)}</title><defs><style>{"".join(style)}</style></defs>\n'
            +'\n'.join(body)+'\n</svg>')

def alt(key,variant):
    layers=create(key,variant)
    phrase=" ".join(layer["text"] for layer in layers if layer["name"]=="Campaign headline")
    action=next(layer["text"] for layer in layers if layer["name"]=="Action label")
    subject="Ivory, Amber and Plum glass table lights" if key=="970x250" else f"{EDITIONS[key].title()} glass table light"
    content = [phrase, "Optical register for " + subject if variant == "c" else subject, action]
    return "BRUME. " + " ".join(item.rstrip(".") + "." for item in content if item)

def raster(key, layers, intro=False):
    w,h=map(int,key.split("x"))
    image = Image.new("RGB",(w*SCALE,h*SCALE))
    canvas = ImageDraw.Draw(image)
    for layer in layers:
        x,y=layer["x"]*SCALE,layer["y"]*SCALE
        if layer["kind"]=="rect":
            canvas.rectangle((x,y,x+layer["w"]*SCALE-1,y+layer["h"]*SCALE-1),fill=layer["color"])
        elif layer["kind"]=="photo":
            src=layer.get("intro") if intro else None
            image.paste(get_crop(layer,src or layer["src"],SCALE),(int(x),int(y)))
        elif layer["kind"]=="register":
            for left,top,bottom in layer["segments"]:
                canvas.line((left*SCALE,top*SCALE,left*SCALE,bottom*SCALE),
                            fill=layer["color"],width=max(1,round(layer["stroke"]*SCALE)))
        else:
            face = pil_font(layer["font"],layer["size"])
            copy = layer["text"]
            if not layer["tracking"]:
                canvas.text((x,y),copy,font=face,fill=layer["color"],anchor="ls")
            else:
                for i,char in enumerate(copy):
                    # Retain the font's pair kerning when placing tracked glyphs.
                    left = face.getlength(copy[:i+1])-face.getlength(char)+layer["tracking"]*SCALE*i
                    canvas.text((x+left,y),char,font=face,fill=layer["color"],anchor="ls")
    return image.resize((w,h), Image.Resampling.LANCZOS)

def destination(key, variant, media):
    args = dict(utm_source="display", utm_medium="paid_display", utm_campaign="borrowed_hours",
                utm_content=f"{key}_{variant}_{media}", finish=EDITIONS[key])
    return LANDING+"?"+urlencode(args)+"#compare"

def banner_page(key, variant, plate, still, opening):
    w,h=key.split("x")
    dest=destination(key,variant,"html5")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="ad.size" content="width={w},height={h}"><title>BRUME · {key} · {variant.upper()}</title>
<style>
*{{box-sizing:border-box}}html,body,a{{margin:0;display:block;width:{w}px;height:{h}px;overflow:hidden}}
a{{position:relative}}img{{display:block}}.opening{{position:absolute;left:{plate["x"]}px;top:{plate["y"]}px;animation:register 2.2s ease-in-out both}}
@keyframes register{{0%,42%{{clip-path:inset(0)}}100%{{clip-path:inset(0 0 0 100%)}}}}
@media(prefers-reduced-motion:reduce){{.opening{{display:none;animation:none}}}}
a:focus-visible:after{{content:"";position:absolute;inset:2px;border:2px solid #fff;outline:2px solid #151523}}
</style>
<script>var clickTag = {json.dumps(dest)};</script></head>
<body><a id="exit" href="{escape(dest,quote=True)}" target="_blank" rel="noopener" aria-label="{alt(key,variant)} Opens in a new tab.">
<img src="{still}" width="{w}" height="{h}" alt="">
<img class="opening" src="{opening}" width="{plate['w']}" height="{plate['h']}" alt=""></a>
<script>document.getElementById('exit').addEventListener('click', function () {{
  var target = window.clickTag;
  if (typeof target === 'string' && /^https?:/i.test(target)) this.href = target;
}});</script></body></html>
"""

def animated_gif(path, opening, final, plate):
    x,y,w,h=(plate[a] for a in ("x","y","w","h"))
    palette_source=Image.new("RGB",(final.width,final.height*2))
    palette_source.paste(opening,(0,0))
    palette_source.paste(final,(0,final.height))
    palette=palette_source.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    frames=[]
    for progress in [0,.13,.4,.72,1]:
        frame=opening.copy()
        edge=round(w*progress)
        if edge:
            frame.paste(final.crop((x,y,x+edge,y+h)),(x,y))
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    # One pass. Even the shortest GIF frame stays on screen for 250 ms.
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=[900,250,250,250,1500],
                   optimize=True,disposal=1)

def main():
    for folder in ["artwork","exports","html5","html5/plates"]:
        (OUT/folder).mkdir(exist_ok=True)
    outputs=[]
    for key in FORMATS:
        variants = "abc" if key=="300x250" else "ab" if key in PRIMARY else "a"
        for variant in variants:
            layers=create(key,variant)
            stem=f"brume-borrowed-hours-{key}-{variant}"
            master = f"artwork/{stem}.svg"
            (OUT/master).write_text(svg(key,variant,layers))
            final=raster(key,layers)
            jpg = OUT/"exports"/f"{stem}.jpg"
            final.save(jpg,quality=93,subsampling=0,optimize=True)
            media = [("jpg",jpg)]
            if key in MOTION and variant!="c":
                plate = next(item for item in layers if item.get("intro"))
                opening = raster(key,layers,intro=True)
                gif = OUT/"exports"/f"{stem}.gif"
                animated_gif(gif,opening,final,plate)
                window = OUT/"html5"/"plates"/f"{key}-opening.jpg"
                x,y,w,h = (plate[name] for name in ("x","y","w","h"))
                opening.crop((x,y,x+w,y+h)).save(window,quality=90,subsampling=0,optimize=True)
                preview = banner_page(key,variant,plate,"../exports/"+jpg.name,"plates/"+window.name)
                (OUT/"html5"/f"{stem}.html").write_text(preview)
                zipped = OUT/"html5"/f"{stem}.zip"
                with ZipFile(zipped,"w",ZIP_DEFLATED) as package:
                    package.writestr("index.html",banner_page(key,variant,plate,"final.jpg","opening.jpg"))
                    package.write(jpg,"final.jpg")
                    package.write(window,"opening.jpg")
                media += [("gif",gif),("html5",zipped)]
            for form, path in media:
                outputs.append((key,variant.upper(),path.suffix[1:],path.relative_to(OUT),
                                destination(key,variant,form),path.stat().st_size,master))
    with (OUT/"delivery.csv").open("w",newline="") as sheet:
        writer=csv.writer(sheet)
        writer.writerow(("placement","headline","format","asset","landing_url","bytes","editable_master"))
        writer.writerows(outputs)
    weights = {str(path): count for _,_,_,path,_,count,_ in outputs}
    (OUT/"weights.js").write_text("window.brumeAdBytes = " + json.dumps(weights, indent=2) + ";\n")
    build_web_proofs()
    bundle_kit()

def build_web_proofs():
    """Publish the actual shipped creative as self-contained portfolio specimens."""
    with (OUT / "delivery.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            size = row["placement"]
            folder = OUT / "proofs" / EDITIONS[size] / size.replace("x", "-by-") / row["headline"].lower()
            folder.mkdir(parents=True, exist_ok=True)
            asset = OUT / row["asset"]
            if row["format"] == "zip":
                # final.jpg is the identical JPG already supplied by the still row.
                with ZipFile(asset) as delivery:
                    for name in ("index.html", "opening.jpg"):
                        (folder / name).write_bytes(delivery.read(name))
            else:
                name = {"jpg": "final.jpg", "gif": "motion.gif"}[row["format"]]
                copyfile(asset, folder / name)

def bundle_kit():
    fonts = {spec[0]+".woff2" for spec in FONT_TABLE.values()}
    licenses = {spec[3]+"-OFL.txt" for spec in FONT_TABLE.values()}
    sources = {layer[name] for key in FORMATS for layer in create(key) if layer["kind"]=="photo"
               for name in ("src","intro") if layer.get(name)}
    with ZipFile(OUT/"brume-borrowed-hours-display.zip","w",ZIP_DEFLATED) as kit:
        for directory in ["artwork","exports","html5","proofs"]:
            for file in sorted((OUT/directory).rglob("*")):
                if file.is_file():
                    kit.write(file,file.relative_to(OUT))
        for name in ["README.md","delivery.csv","weights.js","proof.css","source/layouts.py","source/build.py","media-plan.md","test-dashboard.csv"]:
            kit.write(OUT/name,name)
        for font in sorted(fonts | licenses):
            kit.write(FONTS/font,"source/assets/fonts/"+font)
        for name in sorted(sources):
            kit.write(IMAGES/(name+".webp"),"source/assets/images/"+name+".webp")
        tokens = PACKED_INPUTS/"tokens.css" if PACKED_INPUTS.is_dir() else BRUME/"identity/tokens.css"
        kit.writestr("source/assets/tokens.css", tokens.read_text().replace("../../assets/fonts/","fonts/"))
        icon = PACKED_INPUTS/"icon.svg" if PACKED_INPUTS.is_dir() else BRUME/"identity/icon.svg"
        kit.write(icon,"source/assets/icon.svg")
        page=(OUT/"index.html").read_text().replace('../../identity/tokens.css','source/assets/tokens.css')
        page=page.replace('../../identity/icon.svg','source/assets/icon.svg')
        page=page.replace('href="../','href="'+LANDING)
        kit.writestr("index.html", page.replace('<a href="brume-borrowed-hours-display.zip" download>Complete display kit</a>','<a href="delivery.csv" download>Trafficking sheet</a>'))
        kit.writestr("proof.js",(OUT/"proof.js").read_text().replace('"../?"', '"'+LANDING+'?"'))

if __name__=="__main__":
    main()
