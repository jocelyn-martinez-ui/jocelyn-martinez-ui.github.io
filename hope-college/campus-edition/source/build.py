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
                 
                 "dimnent": "../giving/photos/dimnent-1250.webp"}
LINKS.mkdir(exist_ok=True)
# The screen derivative is too small for the postcard. Use its bundled print master.
if not (LINKS / "van-vleck.jpg").is_file():
    raise FileNotFoundError("Restore links/van-vleck.jpg from the campus source package.")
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
a.base(PAPER)
a.type("HOPE COLLEGE",48,56,23,"bold",BLUE,.9)
a.type("SCHOLARSHIPS   /   THE HOPE FUND",534,54,15,"bold",BLUE,.6)
a.rect(48,78,768,2,BLUE)
a.type("The next",45,207,139,"serif",BLUE,-5)
a.type("first day.",39,346,157,"italic",BLUE,-6)
a.rect(608,145,206,5,ORANGE)
a.photo("campus-postcard-1909",609,171,94,61)
a.type("From Holland, Mich.",608,266,19,"serif")
a.type("POSTMARKED 1909",609,292,13,"bold",BLUE,.6)
a.photo("graves",-12,387,888,491,(.52,.47))
a.rect(-12,878,888,286,BLUE)
a.rect(48,921,53,5,ORANGE)
a.type("Make room for the next class.",47,992,52,"serif",WHITE,-1)
a.type("A gift to scholarships can help another student",49,1044,26,"sans",WHITE)
a.type("take that first walk through campus.",49,1082,26,"sans",WHITE)
a.type("ROOM TO LEARN",49,1125,15,"bold",ORANGE,1)
a.type("GRAVES HALL   /   HOLLAND, MI",553,1125,15,"sans",WHITE,.4)
a.finish()

a = Board("alumni-postcard", 576, 384)
a.base(PAPER)
a.photo("van-vleck",14,14,548,248,(.5,.51))
a.type("VAN VLECK HALL",18,282,11,"bold",BLUE,.6)
a.type("HOLLAND, MICHIGAN",444,282,10,"sans",BLUE,.45)
a.rect(18,295,540,1,BLUE)
a.type("Dear Hope,",17,357,62,"italic",BLUE,-2)
a.rect(338,313,29,3,ORANGE)
a.type("Do you remember",338,337,17,"serif")
a.type("your first walk here?",338,359,17,"serif")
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
a.base(PAPER)
a.photo("dimnent",870,0,1050,1080,(.42,.48))
a.rect(864,0,6,1080,ORANGE)
a.type("HOPE COLLEGE",68,91,44,"bold",BLUE,.4)
a.rect(69,127,724,3,BLUE)
a.type("GIVING DAY   /   CAMPUS GATHERING",71,205,26,"bold",BLUE,1.4)
a.type("Field",57,469,239,"serif",BLUE,-8)
a.type("Notes",49,697,258,"italic",BLUE,-11)
a.rect(72,766,77,7,ORANGE)
a.type("Meet the work behind the appeal.",70,864,45,"serif",BLUE,-.7)
a.type("EXPLORE THE EVENT PREVIEW",72,991,25,"bold",BLUE,.85)
a.finish()

a = Board("alumni-social",1080,1350,False)
a.base(BLUE)
a.type("ROOM TO LEARN",65,80,31,"bold",WHITE,1.3)
a.type("HOPE COLLEGE   /   ALUMNI",633,79,24,"sans",WHITE,.8)
a.rect(66,112,948,2,WHITE)
a.type("Dear Hope,",51,323,197,"italic",WHITE,-7)
a.photo("van-vleck",66,389,949,616,(.5,.49))
a.type("VAN VLECK HALL   /   HOLLAND, MICHIGAN",67,1059,24,"sans",WHITE,.7)
a.rect(68,1110,64,7,ORANGE)
a.type("Remember your first walk here?",65,1190,64,"serif",WHITE,-1.7)
a.type("Help make room for the next class.",68,1265,44,"sans",WHITE,-.7)
a.finish()

a = Board("scholarship-web",1200,628,False)
a.base(BLUE)
a.photo("graves",556,0,644,628,(.52,.47))
a.type("HOPE COLLEGE",44,67,30,"bold",WHITE,1)
a.rect(45,94,453,2,WHITE)
a.type("Room to",39,258,107,"serif",WHITE,-4)
a.type("Learn.",30,389,148,"italic",WHITE,-7)
a.rect(46,454,64,6,ORANGE)
a.type("A scholarship appeal",45,517,36,"serif",WHITE)
a.type("HOLLAND, MICHIGAN",46,580,19,"bold",WHITE,1.2)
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
    for slug, width in [("scholarship-poster",1050),("alumni-postcard",900),("alumni-postcard-reverse",900),("field-notes-screen",1920),("alumni-social",1080),("scholarship-web",1200)]:
        path = Path(tmp)/(slug+".png")
        subprocess.run(["inkscape",str(SOURCE/(slug+".svg")),"--export-type=png","--export-width="+str(width),"--export-filename="+str(path)],check=True)
        with Image.open(path) as png:
            image = png.convert("RGB")
        if slug in {"field-notes-screen", "alumni-social", "scholarship-web"}:
            image.save(OUTPUT/(slug+".jpg"),quality=90,optimize=True)
            image.thumbnail((1000,1000), Image.Resampling.LANCZOS)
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
