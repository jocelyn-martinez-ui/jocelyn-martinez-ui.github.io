"""Build two real review states for three fictional briefs. Run from this directory.
Requires Python 3.10+, Pillow, PyMuPDF and ReportLab; Liberation Sans/Serif installed.
The source photo is the generated plate at ../image/assets/acetate-source.jpg.
"""
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageCms
import fitz
from reportlab.lib.colors import CMYKColor, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
OUT = HERE / 'art'
OUT.mkdir(exist_ok=True)
FONT_DIR = HERE.parent / 'journal/source/fonts'
for name, filename in [('Sans','LiberationSans-Bold.ttf'), ('Text','LiberationSerif-Regular.ttf'), ('Italic','LiberationSerif-Italic.ttf'), ('Mono','LiberationMono-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
plate = Image.open(HERE.parent / 'image/assets/acetate-source.jpg')
ink, paper, orange, gray, acid = map(HexColor, ['#181917','#f2efe8','#ff542d','#5a5a50','#dbfa36'])

def block(c,x,y,w,h,color):
    c.setFillColor(color); c.rect(x,y,w,h,stroke=0,fill=1)
def words(c,x,y,txt,size=20,font='Sans',color=ink):
    c.setFillColor(color); c.setFont(font,size); c.drawString(x,y,txt)
def pdf(name,w,h):
    c=Canvas(str(OUT / (name+'.pdf')),pagesize=(w,h),pageCompression=1)
    c.setTitle('PROOF / '+name.replace('-',' ')); c.setAuthor('PROOF • fictional review specimen')
    return c
def picture(c,im,x,y,w,h):
    c.drawImage(ImageReader(im),x,y,width=w,height=h)
def preview(name,width,flat=False):
    with fitz.open(OUT / (name+'.pdf')) as doc:
        p=doc[0]; pix=p.get_pixmap(matrix=fitz.Matrix(width/p.rect.width,width/p.rect.width),alpha=False)
        img=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        img.save(OUT/(name+'.webp'),quality=85,method=6)
        if flat: img.save(OUT/(name+'.jpg'),quality=92,optimize=True)

for rev in (1,2):
    revised=rev==2; name=f'PROOF_launch_event_1200x628_r0{rev}'; c=pdf(name,1200,628)
    block(c,0,0,1200,628,paper)
    if revised:
        photo=plate.crop((550,0,1290,1024))
        picture(c,photo,746,0,454,628)
        block(c,0,0,746,80,ink);words(c,45,28,'Reserve a seat',30,'Sans',paper)
        words(c,45,559,'PROOF.   /   OPEN STUDIO',22,'Mono')
        words(c,37,315,'Open',139);words(c,44,194,'proof.',153,'Italic')
        words(c,45,113,'21 January 2027  /  18:00 UTC',31)
    else:
        photo=plate.crop((0,0,1536,804))
        picture(c,photo,0,0,1200,628)
        words(c,35,547,'PROOF. / OPEN STUDIO',24,'Mono',paper)
        words(c,34,95,'Open proof.',115,'Italic',paper)
        words(c,43,45,'20 January 2027  •  18:00   /   Reserve a seat',29,'Sans',paper)
    c.showPage();c.save();preview(name,1200,True)
    # The JPEG is the deliverable. Use the script for its editable type and crop.
    (OUT/(name+'.pdf')).unlink()

    name=f'PROOF_sales_review_16x9_r0{rev}'; c=pdf(name,960,540)
    block(c,0,0,960,540,paper if revised else orange)
    if revised:
        words(c,40,494,'PROOF.   /   SERVICES',16,'Mono'); words(c,40,397,'A review in two passes.',59,'Text')
        words(c,42,345,'First agree on the work. Then check the files for delivery.',24,'Text')
        for i,(a,b,t) in enumerate([('01','Studio lead','Design direction and copy'),('02','Producer','Dimensions, assets and export')]):
            x=42+450*i;block(c,x,291,421,2,ink); words(c,x,251,a,21,'Mono',gray)
            words(c,x,172,b,42);words(c,x,130,t,22,'Text')
        block(c,0,0,960,58,ink); words(c,42,23,'NEXT DECISION   /   Confirm both review owners at kickoff.',18,'Mono',paper)
    else:
        block(c,0,0,380,540,ink);words(c,34,448,'PROOF.',72,'Sans',orange)
        words(c,37,216,'Review',79,'Text',paper);words(c,37,140,'routing',79,'Text',paper)
        lines=['At kickoff the team will agree who', 'handles design direction, copy and', 'general feedback and who handles', 'export, dimensions, asset links and', 'the final handoff. A studio lead and', 'a producer attend the two reviews.']
        for i,line in enumerate(lines): words(c,405,367-i*38,line,26,'Text')
    c.showPage();c.save();preview(name,960)

    # A deliberate press fault pair. R02 has 3 mm bleed and a real 310+ ppi CMYK image.
    unit=72/25.4; tw,th=(148 if revised else 145),105; bleed=3 if revised else 0
    name='PROOF_print_reader-card_A6_r02' if revised else 'reader-card-final'
    w=(tw+2*bleed)*unit;h=(th+2*bleed)*unit;c=pdf(name,w,h)
    if revised:
        c.setTrimBox((bleed*unit,bleed*unit,(tw+bleed)*unit,(th+bleed)*unit))
        c.setBleedBox((0,0,w,h))
    colors=[CMYKColor(0,0,0,1),CMYKColor(0,.69,.83,0),CMYKColor(0,0,0,0)] if revised else [ink,orange,paper]
    black,signal,white=colors; block(c,0,0,w,h,white)
    dx=bleed*unit;dy=bleed*unit; side=45*unit
    photo=plate.crop((450,200,1250,1000)).resize((560,560) if revised else (160,160),Image.Resampling.LANCZOS)
    if revised:
        profile=Path('/usr/share/color/icc/ghostscript/default_cmyk.icc')
        if not profile.is_file(): raise FileNotFoundError('Install the Ghostscript default CMYK ICC profile or supply its local path.')
        photo=ImageCms.profileToProfile(photo,ImageCms.createProfile('sRGB'),str(profile),outputMode='CMYK')
    picture(c,photo,w-dx-side-18,58*unit+dy,side,side)
    block(c,0,0,w,dy+20*unit,black)
    x=dx+6*unit;words(c,x,h-dy-9*unit,'PROOF. / READERS’ DESK',10,'Mono',black)
    words(c,x,dy+52*unit,'Keep the',36,'Text',black);words(c,x,dy+37*unit,'working file.',36,'Italic',black)
    block(c,x,dy+28*unit,38*unit,2*unit,signal)
    words(c,x,dy+8*unit,'ISSUE 01   /   READER CARD',11,'Mono',white)
    c.showPage();c.save();preview(name,735)
