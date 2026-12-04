"""Build the Room to Learn campus edition with live type and linked photographs."""
from html import escape
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageFilter
from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

SOURCE = Path(__file__).resolve().parent
OUTPUT = SOURCE.parent
LINKS = SOURCE / "links"
FONTS = Path(os.environ.get("CAMPUS_FONT_DIR", "/usr/share/fonts/truetype/liberation"))
FACES = {"sans": "LiberationSans-Regular", "bold": "LiberationSans-Bold",
         "serif": "LiberationSerif-Regular", "italic": "LiberationSerif-Italic"}
for name, filename in FACES.items():
    pdfmetrics.registerFont(TTFont(name, str(FONTS / (filename + ".ttf"))))

BLUE = "#002244"
ORANGE = "#F46A1F"
PAPER = "#FFFEFA"
WHITE = "#FFFFFF"
GRAY = "#465967"
PROCESS = {BLUE: (1, .76, .10, .65), ORANGE: (0, .74, 1, 0),
           PAPER: (0, 0, .02, 0), WHITE: (0, 0, 0, 0), GRAY: (.25, .10, 0, .63)}
PHOTO_SOURCES = {"graves": "../photo/assets/campus-print.jpg",
                 "van-vleck": "../giving/photos/van-vleck-1250.webp",
                 "dimnent": "../giving/photos/dimnent-1250.webp"}
LINKS.mkdir(exist_ok=True)
for slug, location in PHOTO_SOURCES.items():
    target = LINKS / (slug + ".jpg")
    if not target.exists():
        with Image.open(OUTPUT / location) as source_image:
            photo = source_image.convert("RGB")
            photo.thumbnail((2800, 2800))
            photo.save(target, quality=85, optimize=True)

pdf = canvas.Canvas(str(OUTPUT / "press-temp.pdf"), pageCompression=1)
pdf.setTitle("Room to Learn | The campus edition")
pdf.setAuthor("Jocelyn Martinez | Independent portfolio campaign")
pdf.setSubject("Campus photographs by MSwierenga, 2023. Adapted under CC BY-SA 4.0. Full credits in the source kit.")

class Board:
    """Work in CSS pixels, with positions measured down from the top trim edge."""
    def __init__(self, slug, width, height, printed=True):
        self.slug, self.width, self.height, self.printed = slug, width, height, printed
        self.bleed = 12 if printed else 0
        b = self.bleed
        full_width, full_height = width + 2*b, height + 2*b
        if printed:
            pdf.setPageSize((full_width*.75, full_height*.75))
            pdf.saveState()
            pdf.scale(.75, .75)
            pdf.translate(b, b)
            dimensions = f'width="{full_width/96}in" height="{full_height/96}in"'
        else:
            dimensions = f'width="{width}" height="{height}"'
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" {dimensions} viewBox="{-b} {-b} {full_width} {full_height}">',
            f'<title>{slug.replace("-", " ").title()} · Room to Learn</title>',
            '<desc>Independent Hope College campaign study. Photographs by MSwierenga, 2023, CC BY-SA 4.0. See README.md.</desc>'
        ]

    def rect(self, x, y, width, height, color):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{color}"/>')
        if self.printed:
            pdf.setFillColorCMYK(*PROCESS[color])
            pdf.rect(x, self.height-y-height, width, height, stroke=0, fill=1)

    def base(self, color):
        b = self.bleed
        self.rect(-b, -b, self.width+2*b, self.height+2*b, color)

    def type(self, text, x, y, size, face="sans", color=BLUE, track=0):
        family = "Liberation Serif, Georgia, serif" if face in {"serif", "italic"} else "Liberation Sans, Arial, sans-serif"
        weight = 700 if face == "bold" else 400
        style = "italic" if face == "italic" else "normal"
        self.svg.append(f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" font-style="{style}" font-size="{size}" letter-spacing="{track}" fill="{color}">{escape(text)}</text>')
        if self.printed:
            pdf.setFillColorCMYK(*PROCESS[color])
            obj = pdf.beginText(x, self.height-y)
            obj.setFont(face, size)
            obj.setCharSpace(track)
            obj.textOut(text)
            pdf.drawText(obj)

    def photo(self, slug, x, y, width, height, position=(.5,.5)):
        path = LINKS / (slug+".jpg")
        with Image.open(path) as photo:
            iw, ih = photo.size
        scale = max(width/iw, height/ih)
        dx, dy = x-(iw*scale-width)*position[0], y-(ih*scale-height)*position[1]
        self.svg.append(f'<defs><clipPath id="clip-{slug}"><rect x="{x}" y="{y}" width="{width}" height="{height}"/></clipPath></defs><image xlink:href="links/{slug}.jpg" x="{dx:.3f}" y="{dy:.3f}" width="{iw*scale:.3f}" height="{ih*scale:.3f}" clip-path="url(#clip-{slug})"/>')
        if self.printed:
            pdf.saveState()
            clip = pdf.beginPath()
            clip.rect(x, self.height-y-height, width, height)
            pdf.clipPath(clip, stroke=0, fill=0)
            pdf.drawImage(str(path), dx, self.height-dy-ih*scale, width=iw*scale, height=ih*scale)
            pdf.restoreState()

    def finish(self):
        (SOURCE / (self.slug+".svg")).write_text("\n".join(self.svg+["</svg>"]), encoding="utf-8")
        if self.printed:
            pdf.restoreState()
            pdf.showPage()

a = Board("scholarship-poster", 864, 1152)
a.base(ORANGE)
a.type("HOPE COLLEGE", 42,58,28,"bold",BLUE,.5)
a.type("ROOM TO LEARN  /  ANNUAL GIVING",472,54,16,"bold",BLUE,.7)
a.rect(42,77,780,2,BLUE)
a.type("MAKE ROOM",35,228,139,"bold",BLUE,-7)
a.type("FOR THE",39,335,102,"bold",BLUE,-4.6)
a.type("NEXT CLASS.",36,465,131,"bold",BLUE,-6.6)
a.photo("graves",-12,512,888,455,(.52,.47))
a.rect(-12,967,888,197,BLUE)
a.type("A familiar walk. A new beginning.",43,1034,38,"serif",WHITE)
a.type("Help another student find a place at Hope.",45,1078,27,"serif",WHITE)
a.type("STUDENT SCHOLARSHIPS  /  THE HOPE FUND",45,1126,15,"bold",ORANGE,1)
a.finish()

a = Board("alumni-postcard", 576, 384)
a.base(PAPER)
a.rect(-12,-12,600,70,BLUE)
a.type("HOPE COLLEGE",23,30,19,"bold",WHITE,.65)
a.type("ALUMNI CORRESPONDENCE",366,28,12,"bold",WHITE,.4)
a.photo("van-vleck",234,78,309,237,(.5,.45))
a.type("DEAR",18,152,59,"bold",BLUE,-3)
a.type("HOPE,",18,212,65,"bold",BLUE,-3.6)
a.rect(20,233,39,5,ORANGE)
a.type("Do you remember",21,266,19,"serif")
a.type("your first walk here?",21,290,19,"serif")
a.rect(20,334,523,1,BLUE)
a.type("ROOM TO LEARN",20,359,13,"bold",BLUE,.6)
a.type("VAN VLECK HALL  /  HOLLAND, MICHIGAN",297,357,11,"sans",BLUE,.28)
a.finish()

a = Board("alumni-postcard-reverse", 576, 384)
a.base(PAPER)
a.rect(-12,-12,600,18,ORANGE)
a.type("ROOM TO LEARN",22,42,15,"bold",BLUE,1)
a.type("For the next",20,89,39,"serif")
a.type("first day.",20,128,42,"italic")
for i, line in enumerate(["Remember an open door or a seat", "at the studio table? A scholarship", "helps someone else find that place."]):
    a.type(line,22,161+i*20,17,"serif")

# A single-ink code stays in register. Leave four clear modules at every edge.
reply_url = "https://jocelyn-martinez-ui.github.io/hope-college/r/"
code = QRCode(None, QRErrorCorrectLevel.M)
code.addData(reply_url)
code.make()
module = 2.6
matrix_size = code.getModuleCount()
side = (matrix_size + 8) * module
a.rect(20,218,side,side,WHITE)
PROCESS["#000000"] = (0,0,0,1)
for row in range(matrix_size):
    for column in range(matrix_size):
        if code.isDark(row, column):
            a.rect(20+(column+4)*module,218+(row+4)*module,module,module,"#000000")
a.type("EXPLORE THE APPEAL",139,248,12,"bold",BLUE,.2)
a.type("Scan to try a gift.",139,271,15,"serif")
a.type("jocelyn-martinez-ui.github.io",139,297,11,"sans")
a.type("/hope-college/r/",139,312,11,"sans")
pdf.linkURL(reply_url, (20, a.height-325, 284, a.height-218), relative=1, thickness=0)
a.rect(298,67,1,260,BLUE)
for y in [185,216,247]:
    a.rect(326,y,222,1,GRAY)
a.type("HOPE COLLEGE",329,295,15,"bold")
a.type("Holland, Michigan",329,315,14,"serif")
a.rect(22,344,528,1,BLUE)
a.type("INDEPENDENT PORTFOLIO MAIL SPECIMEN",22,365,9,"bold",GRAY,.45)
a.finish()

a = Board("field-notes-screen",1920,1080,False)
a.base(BLUE)
a.photo("dimnent",1015,0,905,1080,(.35,.49))
a.rect(990,0,25,1080,ORANGE)
a.type("HOPE COLLEGE",74,105,50,"bold",WHITE,.5)
a.rect(75,155,836,3,WHITE)
a.type("GIVING DAY   /   CAMPUS GATHERING",77,237,30,"bold",ORANGE,2)
a.type("FIELD",60,516,221,"bold",WHITE,-12)
a.type("NOTES",61,724,225,"bold",WHITE,-12)
a.type("Meet the work behind the appeal.",76,838,53,"serif",WHITE)
a.rect(76,916,600,74,ORANGE)
a.type("EXPLORE THE EVENT PREVIEW",98,964,32,"bold",BLUE,.6)
a.finish()
pdf.save()

reader = PdfReader(str(OUTPUT / "press-temp.pdf"))
writer = PdfWriter()
for page in reader.pages:
    w, h = float(page.mediabox.width), float(page.mediabox.height)
    page.trimbox = RectangleObject([9,9,w-9,h-9])
    page.bleedbox = RectangleObject([0,0,w,h])
    writer.add_page(page)
writer.add_metadata(reader.metadata)
with (OUTPUT/"campus-print-proofs.pdf").open("wb") as stream:
    writer.write(stream)
(OUTPUT/"press-temp.pdf").unlink()

with TemporaryDirectory() as tmp:
    for slug, width in [("scholarship-poster",1050),("alumni-postcard",900),("alumni-postcard-reverse",900),("field-notes-screen",1920)]:
        path = Path(tmp)/(slug+".png")
        subprocess.run(["inkscape",str(SOURCE/(slug+".svg")),"--export-type=png","--export-width="+str(width),"--export-filename="+str(path)],check=True)
        with Image.open(path) as png:
            image = png.convert("RGB")
        if slug == "field-notes-screen":
            image.save(OUTPUT/"field-notes-screen.jpg",quality=90,optimize=True)
            image.thumbnail((1000,563), Image.Resampling.LANCZOS)
        else:
            margin = round(12*width/(888 if slug=="scholarship-poster" else 600))
            image = image.crop((margin,margin,image.width-margin,image.height-margin))
        image.save(OUTPUT/(slug+".webp"), quality=88)

def mount(base, slug, x, y, width, angle):
    with Image.open(OUTPUT/(slug+".webp")) as source:
        card = source.convert("RGBA")
    card = card.resize((width,round(width*card.height/card.width)), Image.Resampling.LANCZOS)
    card = card.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    mask = Image.new("L",base.size)
    mask.paste(card.getchannel("A"),(x+5,y+13))
    shadow = Image.new("RGBA",base.size,(20,30,36,0))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(13)).point(lambda p: round(p*.24)))
    base.alpha_composite(shadow)
    base.alpha_composite(card,(x,y))

spread = Image.new("RGBA",(1700,1040),"#E3E5E2")
mount(spread,"scholarship-poster",90,80,610,-2)
mount(spread,"field-notes-screen",790,103,775,1)
mount(spread,"alumni-postcard-reverse",1035,610,490,4)
mount(spread,"alumni-postcard",715,534,540,-5)
spread.convert("RGB").save(OUTPUT/"campaign-spread.webp",quality=90)
with ZipFile(OUTPUT/"campus-sources.zip","w",ZIP_DEFLATED) as bundle:
    for path in sorted(SOURCE.rglob("*")):
        if path.is_file():
            bundle.write(path, arcname=path.relative_to(OUTPUT))
