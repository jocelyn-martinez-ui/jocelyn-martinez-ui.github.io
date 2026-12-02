"""Render the three-page BRUME excerpt and a matching InDesign assembly kit.

Requires Pillow, fontTools with Brotli, ReportLab and Poppler's pdftoppm.
Run from any working directory. Page units are points measured from the top left.
"""
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from fontTools.ttLib import TTFont as OpenType
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageOps
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
BRUME = HERE.parents[2]
FONT_DIR = BRUME.parent / "assets/fonts"
FONTS = {
    "Display": ("488e956feb1421c4", "Barlow Condensed", "ExtraBold"),
    "Heading": ("808d8d26b49135ab", "Barlow Condensed", "SemiBold"),
    "Sans": ("713ca32c3c8b2ada", "DM Sans", "Regular"),
    "Mono": ("7e3d7e3c7de8e8f7", "IBM Plex Mono", "Regular"),
    "Italic": ("b867c8dc88057cda", "DM Serif Display", "Italic"),
}
W, H = 864, 612
INK, WHITE, PAPER, PINK, WINE, GREEN, MUTE = "#202021", "#faf8f2", "#f5f2ea", "#e9bac4", "#501f36", "#d8f36a", "#575451"
STUDIO = "https://jocelyn-martinez-ui.github.io/brume/hours/studio/"
CAMPAIGN = "https://jocelyn-martinez-ui.github.io/brume/hours/?finish=plum&light=evening#compare"


def load_fonts(tmp):
    for key, (filename, _, _) in FONTS.items():
        font = OpenType(FONT_DIR / (filename + ".woff2"))
        if "fvar" in font:
            axes = {a.axisTag:a.defaultValue for a in font["fvar"].axes}
            font = instantiateVariableFont(font, axes, inplace=True)
        font.flavor = None
        output = tmp / (key + ".ttf")
        font.save(output)
        pdfmetrics.registerFont(TTFont(key, str(output)))


class Layout:
    def __init__(self, tmp):
        self.tmp = tmp
        self.pdf = canvas.Canvas(str(HERE/"brume-selected-work.pdf"), pagesize=(W,H), pageCompression=1,
                                 invariant=1, initialFontName="Sans")
        self.pdf.setTitle("BRUME — The anatomy of light")
        self.pdf.setAuthor("Jocelyn Martinez / BRUME portfolio, AI-assisted edition")
        self.pdf.setSubject("Selected work in art direction, advertising and creative production")
        self.pages = []
        self.no = -1
        self.images = {}
        self.urls = []

    def page(self, background):
        if self.no >= 0:
            self.pdf.showPage()
        self.pages.append([])
        self.no += 1
        self.rect(0,0,W,H,background)

    def rect(self,x,y,w,h,ink):
        self.pages[self.no].append(dict(type="rect",x=x,y=y,w=w,h=h,ink=ink))
        self.pdf.setFillColor(HexColor(ink))
        self.pdf.rect(x,H-y-h,w,h,fill=1,stroke=0)

    def rule(self,x,y,w,ink,weight=.6):
        self.rect(x,y,w,weight,ink)

    def text(self,x,y,value,size,face="Sans",ink=INK,anchor="left"):
        width = pdfmetrics.stringWidth(value, face, size)
        if anchor=="right":
            x-=width
        if x < 0 or x+width > W+.01:
            raise ValueError(f"Off page: {value}")
        self.pages[self.no].append(dict(type="text",x=x,y=y,value=value,size=size,face=face,ink=ink,width=width))
        self.pdf.setFont(face,size)
        self.pdf.setFillColor(HexColor(ink))
        self.pdf.drawString(x,H-y,value)
        return width

    def paragraph(self,x,y,lines,size=12,leading=16,ink=INK):
        for i, line in enumerate(lines):
            self.text(x,y+i*leading,line,size,"Sans",ink)

    def image(self,source,x,y,w,h,focus=(.5,.5),description=""):
        key = (source,w/h,focus)
        if key not in self.images:
            with Image.open(BRUME/source) as original:
                # Match the exact frame without synthesising extra image detail.
                px = max(1,min(round(w/72*240),original.width,round(original.height*w/h)))
                art = ImageOps.fit(original.convert("RGB"),(px,round(px*h/w)),method=Image.Resampling.LANCZOS,centering=focus)
                filename = f"{len(self.images)+1:02d}-{Path(source).stem}.jpg"
                art.save(self.tmp/filename, "JPEG", quality=94, subsampling=0, optimize=True)
                self.images[key] = filename
        filename = self.images[key]
        self.pages[self.no].append(dict(type="image",x=x,y=y,w=w,h=h,file=filename,description=description,source=source))
        self.pdf.drawImage(ImageReader(str(self.tmp/filename)),x,H-y-h,w,h)

    def link(self,x,y,value,url,ink=INK):
        width = self.text(x,y,value,11,"Sans",ink)
        self.rule(x,y+3,width,ink,.55)
        self.pdf.linkURL(url,(x,H-y-6,x+width,H-y+12),relative=0,thickness=0)
        self.urls.append((value,url))

    def folio(self,number,colour=INK,line="#a39e93"):
        self.rule(36,572,792,line)
        self.text(36,590,"JOCELYN MARTINEZ",8,"Mono",colour)
        self.text(828,590,f"BRUME    /    {number:02d}",8,"Mono",colour,"right")


def edition(doc):
    doc.page("#271922")
    doc.image("hours/media/plum-evening.webp",0,0,864,421,description="Plum table light at evening, with the light caught under its dome.")
    doc.text(36,36,"BRUME",21,"Display",WHITE)
    doc.text(828,33,"BORROWED HOURS    /    ART DIRECTION",9,"Mono",WHITE,"right")
    doc.text(35,162,"The anatomy",81,"Heading",WHITE)
    doc.text(35,235,"of light.",76,"Italic",WHITE)
    doc.text(38,293,"Plum       /       20:15",13,"Mono",PINK)
    doc.rect(0,421,W,191,PAPER)
    doc.text(37,456,"An independent lighting campaign",23,"Heading")
    doc.paragraph(37,482,["Give an unfamiliar table light a feature people can recognise",
                          "at a glance. The smooth dome and ribbed foot supply the",
                          "picture. The changing hour gives the campaign its structure."],12,17)
    doc.rule(538,447,290,"#a39e93")
    doc.text(538,466,"Jocelyn Martinez",15,"Heading")
    doc.paragraph(538,484,["Studio concept and portfolio direction.",
                           "AI-assisted product imagery and campaign layouts.",
                           "New artwork and prepress built with code."],10.3,14.5)
    doc.link(538,548,"Open the campaign case study",STUDIO)
    doc.folio(1)

    doc.page(PAPER)
    doc.text(36,35,"BRUME    /    PAID DISPLAY + EMAIL",8.5,"Mono")
    doc.text(828,35,"BORROWED HOURS",8.5,"Mono",INK,"right")
    doc.text(35,95,"From a glance to a choice.",50,"Heading")
    doc.text(37,119,"One instruction carries from a banner to the finish selector. Scale changes what the viewer can read.",12)
    doc.rule(36,139,792,"#a39e93")
    doc.text(37,166,"Desktop leaderboard",10,"Mono")
    doc.text(583,166,"728 × 90",9,"Mono",MUTE,"right")
    doc.image("hours/display/exports/brume-borrowed-hours-728x90-a.jpg",37,179,546,67.5,description="Amber desktop banner with comparison CTA and glass detail.")
    doc.text(37,280,"Rectangle",10,"Mono")
    doc.text(262,280,"300 × 250",9,"Mono",MUTE,"right")
    doc.image("hours/display/exports/brume-borrowed-hours-300x250-a.jpg",37,294,225,187.5,description="Plum rectangle ad at native CSS proportions.")
    doc.text(314,280,"Mobile strip",10,"Mono")
    doc.text(554,280,"320 × 50",9,"Mono",MUTE,"right")
    doc.image("hours/display/exports/brume-borrowed-hours-320x50-a.jpg",314,294,240,37.5,description="Ivory strip ad with the brand, category and finish comparison action.")
    doc.rule(314,354,269,"#a39e93")
    doc.text(314,383,"Keep the action legible.",20,"Heading")
    doc.paragraph(314,404,["The strip gives its right edge to the action.",
                           "The rectangle has room for finish and hour.",
                           "The leaderboard pairs the lamp with its ribs."],10.7,15)
    doc.text(37,504,"Display shown at 1 CSS pixel = 0.75 PDF point.",9.4,"Mono",MUTE)
    doc.rect(605,152,.6,376,"#b3afa4")
    doc.text(627,166,"Material discovery",10,"Mono")
    with Image.open(BRUME/"hours/email/proofs/discovery-mobile.webp") as email:
        height = min(303,154*email.height/email.width)
        width = height*email.width/email.height
    # The print excerpt pairs a true browser viewport with actual-size paid units.
    doc.image("hours/email/proofs/discovery-mobile.webp",627,179,width,height,
              description="Mobile browser proof of the material-discovery email.")
    doc.paragraph(627,504,["Responsive email · browser proof.", "Amber’s ribs explain the light trace."],10,14.5)
    doc.folio(2)

    doc.page(PAPER)
    doc.text(36,35,"BRUME    /    PACKAGING + INTERACTION",8.5,"Mono")
    doc.text(828,35,"PLUM    /    BR-01",8.5,"Mono",INK,"right")
    doc.text(35,92,"A line around a corner.",50,"Heading")
    doc.text(37,117,"The displaced band wraps at the carton fold. Its lower break stays identifiable in a single ink.",12)
    doc.rule(36,136,792,"#a39e93")
    doc.image("hours/anatomy/print/carton-fold.webp",36,151,454,321,description="Digital fold projection of the Plum carton.")
    doc.text(37,497,"Plum reverse-tuck carton",19,"Heading")
    doc.paragraph(37,517,["A layered vector master separates the artwork, cut, creases and bleed.",
                          "The two-sheet paper dummy is ready for a hands-on fold check."],10.8,15.5)
    doc.text(514,167,"Compare an hour.",23,"Heading")
    labels=[("ivory","morning","Ivory","07:10"),("amber","afternoon","Amber","16:40"),("plum","evening","Plum","20:15")]
    for i,(finish,light,name,time) in enumerate(labels):
        x=514+i*107
        doc.image(f"images/register/{finish}-{light}.webp",x,183,100,100,description=f"{name} at its signature {light} lighting.")
        doc.text(x,303,name,13,"Heading")
        doc.text(x,319,time,8.2,"Mono",MUTE)
    doc.rule(514,342,314,"#a39e93")
    doc.paragraph(514,367,["The three finish names work without colour. Each",
                           "opens its signature hour. A visitor can hold finish",
                           "constant and switch between morning, afternoon",
                           "and evening, then download the study as a PNG."],11.2,16)
    doc.link(514,454,"Try Plum at 20:15",CAMPAIGN)
    doc.paragraph(514,504,["Project status", "Fictional collection and digital packaging proof.",
                           "Physical fit and printer approval are open."],10.3,14.5)
    doc.folio(3)
    doc.pdf.save()


def build_kit(doc,tmp):
    with ZipFile(HERE/"indesign-assembly.zip","w",compression=ZIP_DEFLATED,compresslevel=9) as kit:
        kit.write(HERE/"assemble.jsx","assemble.jsx")
        kit.writestr("layout.json",json.dumps({"size":[W,H],"pages":doc.pages,"faces":FONTS},indent=2,ensure_ascii=False))
        for name in doc.images.values():
            kit.write(tmp/name,"Links/"+name)
        licenses = ["barlowcondensed","dmsans","ibmplexmono","dmserifdisplay"]
        for family in licenses:
            kit.write(FONT_DIR/(family+"-OFL.txt"),"Licenses/"+family+"-OFL.txt")
        kit.writestr("README.txt","Unzip the entire folder. Install Barlow Condensed ExtraBold/SemiBold, DM Sans Regular, IBM Plex Mono Regular, and DM Serif Display Italic. The Google Fonts open-font licenses are in Licenses. From InDesign's Scripts panel, run assemble.jsx. The script reads the included layout.json and Links directory and creates editable type, graphic frames, and coloured rules in a new unsaved document. Review text and links, then save your own .indd. The reference PDF was produced with ReportLab. This script was syntax-checked outside InDesign; desktop execution and typography matching remain to be verified.\n")


def build():
    with TemporaryDirectory() as name:
        tmp=Path(name)
        load_fonts(tmp)
        doc=Layout(tmp)
        edition(doc)
        build_kit(doc,tmp)
        subprocess.run(["pdftoppm","-f","1","-l","1","-singlefile","-png","-scale-to","1080",
                        str(HERE/"brume-selected-work.pdf"),str(tmp/"cover")],check=True)
        with Image.open(tmp/"cover.png") as cover:
            cover.convert("RGB").save(HERE/"cover.webp",quality=88,method=6)


if __name__=="__main__":
    build()
