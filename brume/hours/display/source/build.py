"""Rebuild in the portfolio checkout with Python, Pillow, fontTools and brotli."""
from base64 import b64encode
import csv
from functools import lru_cache
from html import escape
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile, ZIP_DEFLATED

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont, ImageOps
from layouts import create, EDITIONS, FORMATS, PRIMARY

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

def svg(key, variant, layers, motion=False):
    w,h = key.split("x")
    body = []
    style = []
    used = sorted({r["font"] for r in layers if r["kind"]=="text"})
    for face in used:
        style.append(f'@font-face{{font-family:br-{face};src:url("{data_url("font/woff2",font_files(face)[1])}") format("woff2");}}')
    if motion:
        style.append(".opening{animation:reveal 1.85s cubic-bezier(.52,0,.25,1) both}"
                     "@keyframes reveal{0%,48%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 0 0 100%)}}"
                     "@media(prefers-reduced-motion:reduce){.opening{display:none;animation:none}}")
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
        else:
            img_attrs=f'{attributes} width="{layer["w"]}" height="{layer["h"]}" preserveAspectRatio="none"'
            node=f'<image {img_attrs} xlink:href="{photo_data(layer, layer["src"])}"/>'
            if motion and layer.get("intro"):
                node+=f'<image class="opening" {img_attrs} xlink:href="{photo_data(layer, layer["intro"])}"/>'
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
    return f"BRUME. {phrase} {subject}. {action}."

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

def destination(key,variant):
    args = dict(utm_source="display",utm_medium="paid_display",utm_campaign="borrowed_hours",
                utm_content=f"{key}_{variant}",finish=EDITIONS[key])
    return LANDING+"?"+urlencode(args)+"#compare"

def banner_page(key,variant,drawing):
    w,h=key.split("x")
    dest=destination(key,variant)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="ad.size" content="width={w},height={h}"><title>BRUME · {key} · {variant.upper()}</title>
<style>*{{box-sizing:border-box}}html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}a,svg{{display:block}}a:focus-visible{{outline:3px solid #fff;outline-offset:-4px}}a:focus-visible svg{{outline:2px solid #151523;outline-offset:-6px}}</style>
<script>var clickTag = {dest!r};</script></head>
<body><a id="exit" href="{escape(dest,quote=True)}" target="_blank" rel="noopener" aria-label="{alt(key,variant)} Opens in a new tab.">{drawing}</a>
<script>document.getElementById('exit').addEventListener('click', function () {{
  if (typeof window.clickTag === 'string' && /^https?:\\/\\//i.test(window.clickTag)) this.href = window.clickTag;
}});</script></body></html>
"""

def animated_gif(path, key, layers, final):
    opening=raster(key,layers,intro=True)
    plate=next(r for r in layers if r["kind"]=="photo")
    x,y,w,h=(plate[a] for a in ("x","y","w","h"))
    palette_source=Image.new("RGB",(final.width,final.height*2))
    palette_source.paste(opening,(0,0));palette_source.paste(final,(0,final.height))
    palette=palette_source.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    frames=[]
    for progress in [0,.04,.15,.35,.60,.80,.94,1]:
        # The photo changes underneath the stationary information and time ticket.
        frame=opening.copy()
        edge=round(w*progress)
        if edge: frame.paste(final.crop((x,y,x+edge,y+h)),(x,y))
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=[900,80,100,120,120,100,80,2500],
                   optimize=False,disposal=1)

def main():
    for folder in ["artwork","exports","html5"]:
        (OUT/folder).mkdir(exist_ok=True)
    outputs=[]
    for key in FORMATS:
        for variant in ("ab" if key in PRIMARY else "a"):
            layers=create(key,variant)
            stem=f"brume-borrowed-hours-{key}-{variant}"
            artwork = svg(key,variant,layers)
            (OUT/"artwork"/f"{stem}.svg").write_text(artwork)
            final=raster(key,layers)
            final.save(OUT/"exports"/f"{stem}.jpg",quality=94,subsampling=0,optimize=True)
            for form in (["jpg","gif","zip"] if key in PRIMARY else ["jpg"]):
                directory = "html5" if form == "zip" else "exports"
                outputs.append((key,variant.upper(),form,f"{directory}/{stem}.{form}",destination(key,variant)))
            if key not in PRIMARY: continue
            animated_gif(OUT/"exports"/f"{stem}.gif",key,layers,final)
            page=banner_page(key,variant,svg(key,variant,layers,motion=True))
            (OUT/"html5"/f"{stem}.html").write_text(page)
            with ZipFile(OUT/"html5"/f"{stem}.zip","w",ZIP_DEFLATED) as package:
                package.writestr("index.html",page)
                for license_ in sorted({f[3] for f in FONT_TABLE.values()}):
                    source=FONTS/f"{license_}-OFL.txt"
                    package.write(source,"licenses/"+source.name)

    with (OUT/"delivery.csv").open("w",newline="") as sheet:
        writer=csv.writer(sheet)
        writer.writerow(("placement","headline","format","asset","landing_url"))
        writer.writerows(outputs)
    bundle_kit()

def bundle_kit():
    fonts = {spec[0]+".woff2" for spec in FONT_TABLE.values()}
    licenses = {spec[3]+"-OFL.txt" for spec in FONT_TABLE.values()}
    sources = {layer[name] for key in FORMATS for layer in create(key) if layer["kind"]=="photo"
               for name in ("src","intro") if layer.get(name)}
    with ZipFile(OUT/"brume-borrowed-hours-display.zip","w",ZIP_DEFLATED) as kit:
        for directory in ["artwork","exports","html5"]:
            for file in sorted((OUT/directory).iterdir()):
                if file.is_file():
                    kit.write(file,file.relative_to(OUT))
        for name in ["README.md","delivery.csv","proof.css","source/layouts.py","source/build.py"]:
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
