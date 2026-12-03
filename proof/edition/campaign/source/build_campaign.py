"""Rebuild the PROOF campaign artwork, placement matrix and email source.
Run from any directory with Python 3, Pillow and Inkscape 1.x. Original PROOF
photography and retained social masters live in the repository two levels up.
"""
from pathlib import Path
from html import escape
from math import sin, pi
import base64
import io
import re
import csv
import json
import subprocess
import tempfile

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT.parents[1]
ART = ROOT / 'art'
MAIL = ROOT / 'email'
INK, PAPER, ORANGE, ACID = '#181917', '#f2efe8', '#ff542d', '#dbfa36'
SANS = 'Arial,Helvetica,sans-serif'
SERIF = 'Georgia,Times New Roman,serif'
MONO = 'Courier New,monospace'


def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def title(x, y, size, text, color=INK, font=SANS, weight=700, spacing=0, italic=False):
    face = ' font-style="italic"' if italic else ''
    return f'<text x="{x}" y="{y}" font-size="{size}" font-family="{font}" font-weight="{weight}" fill="{color}" letter-spacing="{spacing}"{face}>{escape(text)}</text>'


def rule(x1, y1, x2, y2, fill=INK, width=1):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{fill}" stroke-width="{width}"/>'


def corner(x, y, s, fill):
    return f'<path d="M{x},{y} h{s} v{s}" fill="none" stroke="{fill}" stroke-width="2"/>'


def folded(x, y, scale, plate=ACID, stock=PAPER, edge=INK, angle=0):
    """Side profile of a lifted stack. Each inner contour interpolates between
    the flat bottom sheet and the turned free edge, which bows under tension."""
    ux, uy = 14, 230
    pieces = []
    for n in range(12):
        t = n / 11
        # One glued edge on the left, with spring travel increasing at the tip.
        s = sin(t*pi/2)
        a = 346 - 68*s**2
        b = 230 - 199*s
        cy = 239 - 36*s
        path = (f'M{ux} {uy} C106 {uy+2*t:.2f} 170 {cy:.2f} {a:.2f} {b:.2f} '
                f'L{a+72:.2f} {b-29:.2f} C238 {cy-48:.2f} 177 {uy-80:.2f} 103 174 Z')
        fill = plate if n == 11 else (stock if n != 6 else ORANGE)
        pieces.append(f'<path d="{path}" fill="{fill}" stroke="{edge}" stroke-width="2.4" stroke-linejoin="round"/>')
    # Lightly incised editorial rules follow the upper sheet surface.
    for i in range(5):
        z = i*9
        pieces.append(f'<path d="M{100+z} {189-z*.35:.2f} Q{170+z} {180-z*.5:.2f} {217+z} {123-z:.2f}" fill="none" stroke="{edge}" stroke-width="1.7"/>')
    return f'<g id="fold-section" transform="translate({x} {y}) scale({scale}) rotate({angle} 195 144)">{"".join(pieces)}</g>'


def wrapper(w, h, desc, content):
    description = {
        'Awareness square':'Campaign headline above a wide photograph of the proof table, with the journal title below.',
        'Mobile banner':'A single orange edge separates the PROOF wordmark, issue number and reading action.'
    }.get(desc,'A vector section through a lifted stack of proof sheets accompanies the campaign typography.')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d"><title id="t">PROOF — {escape(desc)}</title><desc id="d">{description}</desc>{content}</svg>' 


def cta(x,y,label,w,h=26,size=12,bg=INK,fg=PAPER):
    return rect(x,y,w,h,bg) + title(x+9,y+h*.66,size,label,fg)


def create_art():
    d = {}
    w,h=300,250
    d['medium-rectangle'] = wrapper(w,h,'Publication rectangle',rect(0,0,w,h,PAPER)+
        title(14,23,17,'PROOF.',spacing=-1)+title(228,23,10,'ISSUE 01',font=MONO)+rule(14,32,286,32)+
        title(14,77,44,'Pull a proof.',spacing=-2.8)+folded(32,77,.57)+
        title(14,237,10,'DESIGN JOURNAL',font=MONO)+cta(194,214,'Read Issue 01',92,28,11))
    w,h=728,90
    d['leaderboard'] = wrapper(w,h,'Journal leaderboard',rect(0,0,w,h,INK)+folded(154,-42,.59,ORANGE,PAPER,INK,-8)+
        title(16,40,29,'PROOF.',PAPER,spacing=-2)+title(17,65,11,'DESIGN JOURNAL',PAPER,MONO)+
        title(407,36,24,'Between intention',PAPER,weight=400,spacing=-.6)+title(407,65,24,'and execution.',PAPER,weight=400,spacing=-.6)+
        cta(609,30,'Read the issue',104,30,12,ACID,INK))
    w,h=320,50
    d['mobile-banner'] = wrapper(w,h,'Mobile banner',rect(0,0,w,h,PAPER)+rect(0,0,7,h,ORANGE)+
        title(15,31,23,'PROOF.',spacing=-1.5)+rule(108,8,108,42)+title(120,21,12,'Design journal')+
        title(120,37,12,'Issue 01',weight=400)+cta(224,11,'Read issue',86,28,12))
    w,h=300,600
    d['half-page'] = wrapper(w,h,'Exhibition invitation',rect(0,0,w,h,ORANGE)+
        title(18,38,31,'PROOF.',spacing=-2)+rule(18,52,282,52)+title(18,80,12,'OPEN STUDIO / ONLINE',font=MONO)+
        title(15,145,62,'Open',spacing=-3.5)+title(15,202,62,'proof.',spacing=-3.5)+
        folded(-4,218,.79,PAPER,ORANGE)+rule(18,427,282,427)+title(18,457,21,'An open proof table',spacing=-.6)+
        title(18,487,16,'21 January 2027')+title(18,507,16,'18:00 UTC',weight=400)+
        cta(18,536,'Reserve a seat',139,38,15)+title(18,592,10,'FICTIONAL EVENT',font=MONO))
    w,h=970,250
    d['billboard-display'] = wrapper(w,h,'Studio brand display',rect(0,0,w,h,ACID)+title(24,40,24,'PROOF.',spacing=-1.3)+
        title(24,135,72,'Pull a proof.',spacing=-5)+title(28,184,22,'A design studio in print.',weight=400)+
        title(28,217,12,'BETWEEN INTENTION AND EXECUTION',font=MONO)+folded(507,-42,1.23,PAPER,ACID)+
        cta(775,200,'Explore the studio',165,32,15))
    # Reframe the square artwork: the old master cropped a headline inside a poster photograph.
    im=ImageOps.fit(Image.open(PROOF/'assets/hero-studio.webp'),(940,458),centering=(.78,.63))
    buf=io.BytesIO();im.convert('RGB').save(buf,'JPEG',quality=86,optimize=True)
    jpg=base64.b64encode(buf.getvalue()).decode()
    d['square-awareness']=wrapper(1080,1080,'Awareness square',rect(0,0,1080,1080,PAPER)+
        title(58,96,69,'PROOF.',spacing=-5)+title(759,92,25,'DESIGN JOURNAL',font=MONO)+rule(60,132,1020,132,width=3)+
        title(54,301,131,'Pull a proof.',spacing=-9)+
        f'<image x="70" y="356" width="940" height="458" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/jpeg;base64,{jpg}"/>'+
        rect(70,820,940,12,ORANGE)+title(67,926,45,'Between intention and execution.',weight=400,spacing=-1)+
        title(70,1007,25,'ISSUE 01',font=MONO)+title(810,1007,25,'READ THE ISSUE',font=MONO))
    # Large-scale layouts are master studies at named proportional sizes.
    w,h=1800,1200
    d['transit-landscape'] = wrapper(w,h,'Transit launch',rect(0,0,w,h,PAPER)+
        title(68,128,82,'PROOF.',spacing=-6)+rule(70,163,1730,163,width=4)+
        title(65,407,212,'Pull a proof.',spacing=-14)+folded(469,273,3.32,ORANGE,PAPER)+
        title(70,999,48,'Between intention',weight=400)+title(70,1054,48,'and execution.',weight=400)+
        rule(70,1104,1730,1104,width=4)+title(70,1161,32,'THE INDEPENDENT DESIGN JOURNAL',font=MONO)+title(1498,1161,32,'ISSUE 01',font=MONO))
    w,h=2400,800
    d['roadside'] = wrapper(w,h,'Roadside outdoor',rect(0,0,w,h,ACID)+
        title(72,131,80,'PROOF.',spacing=-6)+title(63,422,225,'Pull a proof.',spacing=-16)+
        title(78,688,63,'The design journal',weight=400)+folded(1170,-89,3.8,PAPER,ACID))
    w,h=1200,1800
    d['exhibition-poster'] = wrapper(w,h,'Exhibition poster',rect(0,0,w,h,ORANGE)+title(58,129,90,'PROOF.',spacing=-7)+
        rule(60,169,1140,169,width=4)+title(64,246,35,'PUBLICATION LAUNCH / OPEN STUDIO',font=MONO)+
        title(38,535,219,'Open proof.',spacing=-17)+folded(-40,532,3.14,PAPER,ORANGE)+
        rule(60,1321,1140,1321,width=4)+title(60,1421,62,'An open proof table',spacing=-2)+
        title(60,1517,45,'21 January 2027',weight=400)+title(60,1580,45,'18:00 UTC / Online',weight=400)+
        cta(60,1645,'Reserve a seat',406,78,36)+title(800,1714,28,'FICTIONAL EVENT',font=MONO))
    for name,doc in d.items():
        (ART / f'{name}.svg').write_text(doc+'\n')


# slug, menu label, dimensions, objective, placement, design decision, file
FORMATS = [
    ('medium-rectangle','Medium rectangle',300,250,'Publication promotion','Editorial sidebar','The turned sheet occupies the middle. The issue number and reading action sit on opposite corners of the base.','art/medium-rectangle.svg'),
    ('leaderboard','Leaderboard',728,90,'Publication promotion','Publisher masthead','A slice of the folded sheet separates the publisher from the issue title. Two lines of live artwork type accommodate the long subtitle.','art/leaderboard.svg'),
    ('mobile-banner','Mobile banner',320,50,'Direct response','Mobile web','At fifty pixels tall, the click action earns the image space. A single orange edge carries recognition into a small slot.','art/mobile-banner.svg'),
    ('half-page','Half page',300,600,'Event registration','Exhibition display ad','The stack separates the invitation from the time and action. All event copy stays readable at the supplied width.','art/half-page.svg'),
    ('billboard-display','Billboard display',970,250,'Brand awareness','Homepage takeover','The sheet flares into the wide field. One reading line introduces the studio, with a discreet action at the trailing edge.','art/billboard-display.svg'),
    ('landscape-read','Link preview',1200,628,'Publication promotion','Shared editorial link','The retained landscape master pairs a study photograph with an imperative that can survive the smaller link-card preview.','../../marketing/ads/landscape-read.svg'),
    ('square-awareness','Square feed',1080,1080,'Brand awareness','Social feed','A clean photograph replaces the earlier crop through a poster headline. The wide image strip keeps the promise and issue title readable in the feed.','art/square-awareness.svg'),
    ('portrait-process','Portrait feed',1080,1350,'Brand awareness','Editorial social','The retained portrait uses extra depth for a studio image and introduces the production process below it.','../../marketing/ads/portrait-process.svg'),
    ('story-01','Vertical story',1080,1920,'Publication promotion','Social story','The retained full-frame story uses stacked lines and a photographic pause so the headline remains prominent on a phone.','../../marketing/social/story-01.svg'),
    ('exhibition-poster','Exhibition poster',1200,1800,'Event registration','Exhibition entrance','Large-set event name and a single sheet silhouette lead. Time, date and registration belong at eye level in the lower block.','art/exhibition-poster.svg'),
    ('transit-landscape','Transit panel',1800,1200,'Publication promotion','Transit shelter, landscape','The three-word line can be read while passing. The smaller edition details reward a second look at the stop.','art/transit-landscape.svg'),
    ('roadside','Roadside board',2400,800,'Brand awareness','Outdoor billboard','Three words and the outlined sheet stay legible at a distance. Traffic-facing copy excludes detail that requires a second reading.','art/roadside.svg'),
    ('display-banner','Website banner',1600,600,'Brand awareness','Owned website','The retained panoramic photo communicates the work on a slower, owned surface where the viewer already knows the publisher.','../../marketing/ads/display-banner.svg'),
]


def legacy_image(m):
    # Inkscape 1.2 uses SVG 1.1 image linkage. Translate the existing SVG 2
    # WebP payload for the raster-export step without changing its master.
    im=Image.open(io.BytesIO(base64.b64decode(m.group(1))))
    buf=io.BytesIO();im.convert('RGB').save(buf,format='PNG')
    return 'xlink:href="data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode() + '"'


def render_assets():
    with tempfile.TemporaryDirectory() as tmp:
        export = Path(tmp)/'art.png'
        for slug,_,w,h,*_,source in FORMATS:
            master=(ROOT/source).resolve()
            if source.startswith('../'):
                doc=master.read_text().replace('<svg ','<svg xmlns:xlink="http://www.w3.org/1999/xlink" ',1)
                doc=re.sub(r'href="data:image/webp;base64,([^"]+)"',legacy_image,doc)
                master=Path(tmp)/'legacy-compat.svg';master.write_text(doc)
            subprocess.run(['inkscape',str(master),f'--export-filename={export}',f'--export-width={w}',f'--export-height={h}'],check=True,capture_output=True)
            with Image.open(export) as im:
                assert im.size == (w,h)
                im.convert('RGB').save(ART/f'{slug}.jpg',quality=91,optimize=True,subsampling=0)
    # JPEG email crops use assets already held by PROOF and work in legacy clients.
    image=Image.open(PROOF/'assets/hero-studio.webp')
    ImageOps.fit(image,(800,340),centering=(.7,.42)).convert('RGB').save(MAIL/'studio-table.jpg',quality=87,optimize=True)
    detail=Image.open(PROOF/'assets/detail-spread.webp')
    ImageOps.fit(detail,(800,300),centering=(.1,.8)).convert('RGB').save(MAIL/'spread-detail.jpg',quality=87,optimize=True)
    obj=Image.open(PROOF/'assets/issue-study.webp')
    ImageOps.fit(obj,(800,310),centering=(.86,.6)).convert('RGB').save(MAIL/'contact-wall.jpg',quality=87,optimize=True)
    cropped=wrapper(1000,420,'Turned sheet',rect(0,0,1000,420,ACID)+folded(128,-38,1.95,PAPER,ACID))
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'leaf.svg'; dst=Path(tmp)/'leaf.png';src.write_text(cropped)
        subprocess.run(['inkscape',str(src),f'--export-filename={dst}'],capture_output=True,check=True)
        Image.open(dst).convert('RGB').save(MAIL/'fold-section.jpg',quality=92,subsampling=0,optimize=True)


def write_manifest():
    keys=['slug','label','width','height','objective','placement','decision','source']
    formats=[dict(zip(keys,row)) for row in FORMATS]
    for f in formats:
        f['export']='art/'+f['slug']+'.jpg'
        f['bytes']=(ROOT/f['export']).stat().st_size
    (ROOT/'formats.json').write_text(json.dumps(formats,indent=2)+'\n')
    with (ROOT/'placement-matrix.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(formats[0]))
        writer.writeheader();writer.writerows(formats)


if __name__ == '__main__':
    ART.mkdir(exist_ok=True);MAIL.mkdir(exist_ok=True)
    create_art();render_assets();write_manifest()
