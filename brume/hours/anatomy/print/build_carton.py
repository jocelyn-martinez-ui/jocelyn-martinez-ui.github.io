"""Build the 1:1 carton master, calibrated paper dummy and reference images.

Requires Python 3, Pillow, fontTools with Brotli, GDAL/OGR, pikepdf and Inkscape.
The legacy carton supplies the cut contour and all twelve creases. All geometry
inside the master uses millimetres. Digital proof colours use sRGB equivalents.
"""
from __future__ import annotations

import base64
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from osgeo import ogr
from PIL import Image
import pikepdf

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
FONT_DIR = REPO / "assets/fonts"
ORIGINAL = REPO / "brume/print/svg/carton-net.svg"
SOURCES = {
    "Barlow Condensed ExtraBold": "488e956feb1421c4",
    "Barlow Condensed SemiBold": "808d8d26b49135ab",
    "DM Sans 9pt": "713ca32c3c8b2ada",
    "IBM Plex Mono": "7e3d7e3c7de8e8f7",
}
DISPLAY, SEMI, SANS, MONO = SOURCES.keys()
WINE, CREAM = "#501f36", "#f1ecdd"
CUT, FOLD, BLEED = "#164858", "#ad3a24", "#9c347c"
SVG = "{http://www.w3.org/2000/svg}"
NS = ('xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"')


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)


def type_line(x, y, words, size, face=SANS, colour=WINE, *, anchor="start", tracking=0):
    return (f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{colour}" '
            f'text-anchor="{anchor}" letter-spacing="{tracking}">{escape(words)}</text>')


def line(x1, y1, x2, y2, colour=WINE, width=.5, pattern=""):
    dash = f' stroke-dasharray="{pattern}"' if pattern else ""
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{colour}" stroke-width="{width}"{dash}/>'


def rect(x, y, w, h, colour):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>'


def group(name, contents, transform=""):
    optional = f' transform="{transform}"' if transform else ""
    return f'<g id="{name}"{optional}>{contents}</g>'


def layer(identifier, label, contents):
    return f'<g inkscape:groupmode="layer" inkscape:label="{label}" id="{identifier}">{contents}</g>'


def fonts_css():
    rules = []
    for family, filename in SOURCES.items():
        url = base64.b64encode((FONT_DIR / (filename + ".woff2")).read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{url}) format('woff2')}}")
    return "<style>" + "".join(rules) + "</style>"


def font_environment(folder):
    # Inkscape's desktop renderer uses Fontconfig; browsers can use the embedded fonts.
    folder.mkdir(exist_ok=True)
    for filename in SOURCES.values():
        font = TTFont(FONT_DIR / (filename + ".woff2"))
        if "fvar" in font:
            axes = {axis.axisTag: axis.defaultValue for axis in font["fvar"].axes}
            font = instantiateVariableFont(font, axes, inplace=True)
        font.flavor = None
        font.save(folder / (filename + ".ttf"))
    config = folder / "fonts.conf"
    config.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">'
                      f'<fontconfig><include>/etc/fonts/fonts.conf</include><dir>{escape(str(folder))}</dir>'
                      f'<cachedir>{escape(str(folder / "cache"))}</cachedir></fontconfig>')
    return dict(os.environ, FONTCONFIG_FILE=str(config))


def original_geometry():
    root = ET.parse(ORIGINAL)
    paths = [node for node in root.iter(SVG + "path")]
    outline = next(node.get("d") for node in paths if node.get("d", "").startswith("M0 262H240"))
    folds = [node.get("d") for node in paths if node.get("stroke-dasharray") == "8 4"
             and node.get("stroke-width") == "1.25"]
    assert len(folds) == 13 and folds[-1].startswith("M178 935"), "Legacy crease/legend geometry changed"
    return outline, folds[:-1]


class ContourSampler(BasePen):
    """Flatten the original pen's four small curved tuck corners to offset the bleed guide."""
    def __init__(self):
        super().__init__(None)
        self.points = []

    def _moveTo(self, pt):
        self.points.append(pt)

    def _lineTo(self, pt):
        self.points.append(pt)

    def _qCurveToOne(self, control, stop):
        start = self.points[-1]
        for i in range(1, 17):
            t = i / 16
            self.points.append(tuple((1-t)**2 * a + 2*(1-t)*t*b + t*t*c
                                     for a,b,c in zip(start, control, stop)))

    def _curveToOne(self, *points):
        raise ValueError("Review any new cubic edges before generating the outer guide.")

    def _closePath(self):
        self.points.append(self.points[0])


def offset_guide(outline):
    pen = ContourSampler()
    parse_path(outline, pen)
    ring = ogr.Geometry(ogr.wkbLinearRing)
    for x, y in pen.points:
        ring.AddPoint_2D(x, y)
    polygon = ogr.Geometry(ogr.wkbPolygon)
    polygon.AddGeometry(ring)
    outer = polygon.Buffer(3, 12)
    ring = outer.GetGeometryRef(0)
    return "M" + "L".join(f"{number(x)} {number(y)}" for x,y in ring.GetPoints()) + "Z"


def register(x, y, width, height, finish="plum", colour=WINE):
    """Use the same 21-rib vector path as the campaign, including its edition-specific break."""
    master = ET.parse(HERE.parent / "identity" / (finish + ".svg"))
    drawing = master.find(SVG + "path")
    return (f'<g transform="translate({x} {y}) scale({width/216:.6f} {height/100:.6f})">'
            f'<path d="{drawing.get("d")}" fill="none" stroke="{colour}" '
            f'stroke-width="{drawing.get("stroke-width")}"/></g>')


def artwork():
    # Four faces are read in sequence. The silhouette is the only art crossing a vertical fold.
    front = "".join([
        type_line(13,299,"BRUME",28,DISPLAY,tracking=-.7),
        type_line(227,288,"BR-01",5,MONO,anchor="end"),
        type_line(227,298,"PLUM",5,MONO,anchor="end"),
        line(14,310,226,310,width=.65), type_line(14,324,"Table light",6.2),
        type_line(226,324,"Borrowed hours",6.2,anchor="end"),
        type_line(12,518,"Plum",49,DISPLAY,tracking=-1),
        line(14,528,226,528,width=.65), type_line(14,545,"Wine glass",6.5),
        type_line(226,545,"20:15",7,MONO,anchor="end")])
    side_a = "".join([
        type_line(254,288,"MATERIAL STUDY",4.6,MONO), type_line(466,288,"BR-01",4.6,MONO,anchor="end"),
        line(254,299,466,299), type_line(253,505,"Across the ribs.",19,SEMI,tracking=-.25),
        type_line(254,523,"A smooth dome holds a broad reflection.",5.5),
        type_line(254,533,"The fluted foot breaks it into lines.",5.5)])
    back = "".join([
        type_line(494,288,"THE ANATOMY OF LIGHT",4.6,MONO), type_line(706,288,"FINISH INDEX",4.6,MONO,anchor="end"),
        line(494,299,706,299), type_line(493,339,"Read the light.",21,SEMI,tracking=-.3),
        type_line(494,358,"The break in each register identifies",6),
        type_line(494,368,"the edition’s signature hour.",6)])
    for i,(name, code, time, finish) in enumerate([
        ("Ivory", "BR-02", "07:10", "ivory"), ("Amber", "BR-03", "16:40", "amber"), ("Plum", "BR-01", "20:15", "plum")
    ]):
        yy = 382 + i*36
        back += line(494,yy,706,yy,width=.45)
        back += register(494, yy+7, 33, 20, finish)
        back += type_line(538,yy+23,name,10,SEMI)
        back += type_line(632,yy+21,code,4.6,MONO)
        back += type_line(706,yy+21,time,5,MONO,anchor="end")
    back += line(494,490,706,490,width=.6)
    back += type_line(494,528,"Ribbed glass collection",6) + type_line(706,528,"BRUME",8,DISPLAY,anchor="end")
    side_b = "".join([
        type_line(734,288,"EVENING EDITION",4.6,MONO),type_line(946,288,"03 / 03",4.6,MONO,anchor="end"),
        line(734,299,946,299), type_line(731,423,"20:15",57,SEMI,tracking=-1),
        type_line(734,447,"Evening",9), line(734,520,946,520),
        type_line(734,536,"Plum",7), type_line(946,536,"BR-01",5,MONO,anchor="end")])
    lid = "".join([type_line(494,55,"BRUME",12,DISPLAY),type_line(706,54,"BR-01",5.5,MONO,anchor="end"),
                   register(538,103,124,73),type_line(600,223,"Plum   /   Evening",7,SANS,anchor="middle")])
    base = type_line(120,738,"Borrowed hours",8,SEMI,anchor="middle") + type_line(120,754,"PLUM   /   BR-01",4.5,MONO,anchor="middle")
    return "".join([group("front-face",front),group("side-material",side_a),group("back-index",back),
                    group("side-hour",side_b),group("top-lid",lid,"rotate(180 600 142)"),group("bottom-lid",base),
                    group("fold-spanning-register",register(28,336,385,137))])


def technical(outline, folds):
    dashed = "".join(f'<path d="{d}" fill="none" stroke="{FOLD}" stroke-width=".6" stroke-dasharray="4 2.1"/>' for d in folds)
    glue = '<path d="M960 262L980 280V544L960 562Z" fill="url(#seam-hatch)"/>'
    cut = f'<path d="{outline}" fill="none" stroke="{CUT}" stroke-width=".7"/>'
    bleed = f'<path d="{offset_guide(outline)}" fill="none" stroke="{BLEED}" stroke-width=".48" stroke-dasharray="1.3 1.8"/>'
    return {"glue":glue, "bleed":bleed, "fold":dashed, "cut":cut}


DEFS = ('<pattern id="seam-hatch" width="7" height="7" patternUnits="userSpaceOnUse">'
        '<path d="M0 7L7 0" fill="none" stroke="#8c897e" stroke-width=".65"/></pattern>')


def net_key():
    out = [type_line(0,-30,"BRUME",17,DISPLAY),type_line(132,-32,"PLUM  /  REVERSE-TUCK CARTON",6,MONO),
           type_line(980,-32,"1:1     •     mm",6,MONO,anchor="end"),line(0,-17,980,-17,width=.65)]
    for x,label,col,dash in [(0,"Cut",CUT,""),(113,"Crease",FOLD,"4 2.1"),(263,"3 mm bleed",BLEED,"1.3 1.8")]:
        out += [line(x,847,x+28,847,col,.8,dash), type_line(x+35,849,label,6)]
    out += [type_line(425,849,"240 × 240 × 300 body   /   20 seam   /   22 tucks",5.3,MONO),
            line(930,844,980,844,width=1.1),line(930,842,930,846,width=.8),line(980,842,980,846,width=.8),
            type_line(955,854,"50 mm",4.8,MONO,anchor="middle")]
    return "".join(out)


def document(w, h, box, title, desc, body, fonts="", defs=""):
    # The Inkscape layer namespace is intentionally the application's canonical URI.
    return (f'<svg {NS} width="{w}mm" height="{h}mm" viewBox="{box}" role="img" aria-labelledby="name description">'
            f'<title id="name">{escape(title)}</title><desc id="description">{escape(desc)}</desc>'
            f'<defs>{fonts}{DEFS}{defs}</defs>{body}</svg>\n')


def export(svg_path, out, env, width=None):
    args = ["inkscape", str(svg_path), "--export-filename="+str(out)]
    if width:
        args.append("--export-width="+str(width))
    result = subprocess.run(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        # Do not dump a font face's embedded data URL in a diagnostic.
        diagnostic = [line for line in result.stderr.splitlines() if "base64" not in line]
        raise RuntimeError("\n".join(diagnostic[-12:]))


def dummy_sheet(i, art, tech):
    left, right = [(-8,450),(390,988)][i]
    tx = [44,35][i] - left*.25
    ty = 40
    body = type_line(14,18,"BRUME  /  Plum paper dummy",8,SEMI) + type_line(201,17,f"{i+1} / 2",3.7,MONO,anchor="end")
    body += type_line(14,29,"Quarter scale. US Letter portrait. Print both sheets at 100%.",3.7)
    body += f'<g clip-path="url(#tile)"><g transform="translate({tx} {ty}) scale(.25)">{art}{tech["glue"]}{tech["cut"]}{tech["fold"]}</g></g>'
    # Two crosses identify identical points in the 60 mm net overlap.
    for yy in (-10,834):
        x, y = tx + 420*.25, ty + yy*.25
        body += line(x-3,y,x+3,y,"#202521",.25) + line(x,y-3,x,y+3,"#202521",.25)
    body += line(14,259,39,259,width=.5) + line(14,257.8,14,260.2) + line(39,257.8,39,260.2)
    body += type_line(14,266,"25 mm",3.3,MONO)
    body += type_line(55,259,"Match the two crosses on both sheets. Tape the join from inside.",3.45)
    body += type_line(55,266,"Fold dashed lines first. Cut solid outlines. The hatch takes glue.",3.45)
    clip = f'<clipPath id="tile"><rect x="{tx+left*.25}" y="34" width="{(right-left)*.25}" height="218"/></clipPath>'
    return document(215.9,279.4,"0 0 215.9 279.4","Quarter-scale paper dummy", "Two-tile paper model with alignment crosses.",body,defs=clip)


def folded_figure(art):
    """Axonometric projection of adjoining faces of the actual 2D master."""
    # The same screen vectors meet exactly on each edge of the depicted panels.
    # Front top-left=(254,240), right=(374,62), side=(245,-102), down=(0,390).
    # Use affine projections solely for a dimensionless visual study.
    ax, ay, bx, by, rise = 374/240,62/240,245/240,-102/240,390/300
    fx,fy = 254,240
    def project(panel, x1,y1,w,h, matrix, shade):
        return (f'<g transform="matrix({matrix})"><g clip-path="url(#{panel})">'
                f'<rect x="{x1}" y="{y1}" width="{w}" height="{h}" fill="{shade}"/>'
                '<use xlink:href="#carton-ink"/></g></g>')
    front_matrix = f'{ax} {ay} 0 {rise} {fx} {fy-262*rise}'
    side_matrix = f'{bx} {by} 0 {rise} {fx+374-240*bx} {fy+62-240*by-262*rise}'
    # Lid is attached to back panel (x=480..720, y=22..262).
    top_matrix = f'{-ax} {-ay} {bx} {by} {fx+720*ax-22*bx} {fy+720*ay-22*by}'
    defs = group("carton-ink",art)
    for name, x,y,w,h in [("front",0,262,240,300),("side",240,262,240,300),("lid",480,22,240,240)]:
        defs += f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
    body = rect(0,0,1120,790,"#e3dfcf")
    body += '<path d="M254 630L628 692 875 590 991 647 686 744 300 675Z" fill="#cfcaB9"/>'
    body += project("lid",480,22,240,240,top_matrix,"#f9f5e8")
    body += project("side",240,262,240,300,side_matrix,"#ded7c7")
    body += project("front",0,262,240,300,front_matrix,"#f2ecdd")
    body += type_line(38,750,"PLUM  /  BR-01",14,MONO) + type_line(1082,750,"DIGITAL FOLD STUDY",14,MONO,anchor="end")
    return document(1120,790,"0 0 1120 790","Plum carton fold study",
                    "Digital axonometric showing the wine register wrapping from the front to the side of a warm-white carton.",body,defs=defs)


def finish_ink_plate(doc, page):
    """Name the single printing ink. The alternate RGB is a screen approximation."""
    name = pikepdf.Name
    target = [int(WINE[i:i+2], 16)/255 for i in (1,3,5)]
    transform = pikepdf.Dictionary(FunctionType=2, Domain=[0,1], C0=[1,1,1], C1=target, N=1)
    plate = pikepdf.Array([name("/Separation"),name("/BRUME-Plum"),name("/DeviceRGB"),transform])
    page.Resources.ColorSpace = pikepdf.Dictionary(PlumInk=plate)
    revised = []
    for args, operator in pikepdf.parse_content_stream(page):
        op = str(operator)
        if op in ("rg", "RG"):
            assert all(abs(float(actual)-intended)<.00002 for actual, intended in zip(args,target))
            revised.extend([([name("/PlumInk")],pikepdf.Operator("cs" if op=="rg" else "CS")),
                            ([1],pikepdf.Operator("scn" if op=="rg" else "SCN"))])
        else:
            revised.append((args,operator))
    page.Contents = doc.make_stream(pikepdf.unparse_content_stream(revised))
    # Bounding boxes supplement the actual, nonrectangular knife path in the editable master.
    page.TrimBox = pikepdf.Array([round(mm*72/25.4,4) for mm in (30,42,1010,866)])
    page.BleedBox = pikepdf.Array([round(mm*72/25.4,4) for mm in (27,39,1013,869)])


def merge_pdfs(inputs, output, title, single_ink=False):
    with pikepdf.new() as doc:
        for file in inputs:
            with pikepdf.open(file) as src:
                doc.pages.extend(src.pages)
        if single_ink:
            finish_ink_plate(doc, doc.pages[1])
        doc.docinfo["/Title"] = title
        doc.docinfo["/Author"] = "BRUME — independent portfolio concept"
        doc.save(output, deterministic_id=True)


def generate():
    outline, folds = original_geometry()
    art = artwork()
    tech = technical(outline, folds)
    paper = f'<path d="{outline}" fill="{CREAM}"/>'
    body = "".join([layer("stock","01 • Paper simulation",paper),layer("print-ink","02 • Plum ink",art),
                    layer("glue","03 • Glue keep-clear",tech["glue"]),layer("bleed","04 • Bleed 3 mm",tech["bleed"]),
                    layer("fold","05 • Fold",tech["fold"]),layer("cut","06 • Cut",tech["cut"]),
                    layer("notes","07 • Dimensions and proof key",net_key())])
    net_desc = "Actual-size digital study. Four 240 mm faces, a 300 mm body, opposed 240 mm lids, 22 mm tucks and a 20 mm glue tab."
    master = HERE / "plum-carton.svg"
    licenses = ' '.join((FONT_DIR / (family+"-OFL.txt")).read_text() for family in ["barlowcondensed","dmsans","ibmplexmono"])
    src = document(1040,920,"-30 -54 1040 920","Plum reverse-tuck carton",net_desc,body,fonts_css())
    master.write_text(src.replace("<defs>",f"<metadata>{escape(licenses)}</metadata><defs>",1))
    with TemporaryDirectory() as tmpname:
        tmp = Path(tmpname)
        env = font_environment(tmp / "fonts")
        export(master, tmp/"tech.pdf",env)
        clean = tmp/"ink.svg"
        clean.write_text(document(1040,920,"-30 -54 1040 920","Plum ink artwork",net_desc,art))
        export(clean,tmp/"ink.pdf",env)
        merge_pdfs([tmp/"tech.pdf",tmp/"ink.pdf"],HERE/"plum-carton-proof.pdf","BRUME / Plum carton / 1:1 technical and artwork proof", single_ink=True)
        for idx in range(2):
            svg=tmp/f"dummy-{idx}.svg"
            svg.write_text(dummy_sheet(idx,art,tech))
            export(svg,svg.with_suffix(".pdf"),env)
        merge_pdfs([tmp/"dummy-0.pdf",tmp/"dummy-1.pdf"],HERE/"paper-dummy.pdf","BRUME / Plum paper dummy / two US Letter sheets at 1:4")
        for name, src, width in [("carton-flat",master,1350),("carton-fold",tmp/"folded.svg",1120)]:
            if name=="carton-fold":
                src.write_text(folded_figure(art))
            png = tmp/(name+".png")
            export(src,png,env,width)
            with Image.open(png) as image:
                base = Image.new("RGB",image.size,"#fbfaf7")
                image=image.convert("RGBA")
                base.paste(image,mask=image.getchannel("A"))
                base.save(HERE/(name+".webp"),quality=88,method=6)


if __name__ == "__main__":
    generate()
