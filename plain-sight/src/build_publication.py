"""Build the Observation Archive reading edition and exhibition specimens.

Run from any directory with ReportLab, Pillow, pypdf and Poppler installed.
Coordinates throughout the layout are points measured from the top left.
"""
import json
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, A4, A6, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
PAPER, INK, MULBERRY = '#F1EEE6', '#33342E', '#543038'
LINEN, SAGE, ROSE, MUTE = '#D8D2C6', '#C8CCB9', '#DBC5BC', '#58594F'
SOURCES = json.loads((ROOT / 'src/collection.json').read_text())
for family, file in [('Roman', 'BodoniModa-Regular'), ('Italic', 'BodoniModa-Italic'),
                     ('Sans', 'DMSans-Regular'), ('Medium', 'DMSans-Medium')]:
    pdfmetrics.registerFont(TTFont(family, str(ROOT / f'src/fonts/{file}.ttf')))


class Sheet:
    def __init__(self, filename, size, title):
        self.path = ROOT / 'downloads' / filename
        self.w, self.h = size
        self.pdf = Canvas(str(self.path), pagesize=size, pageCompression=1, invariant=1, initialFontName="Sans")
        self.pdf.setTitle(title)
        self.pdf.setAuthor('Jocelyn Martinez')
        self.pdf.setSubject('Self-directed design concept. AI-generated source imagery. RGB review artwork.')
        self.plates = {}

    def rect(self, x, y, w, h, color):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.rect(x, self.h-y-h, w, h, stroke=0, fill=1)

    def rule(self, x, y, length, color=MUTE):
        self.rect(x, y, length, .55, color)

    def text(self, value, x, baseline, size=11, face='Sans', color=INK):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.setFont(face, size)
        self.pdf.drawString(x, self.h-baseline, value)

    def paragraph(self, value, x, y, width, size=12, face='Sans', color=INK):
        row = ''
        for word in value.split():
            trial = (row+' '+word).strip()
            if row and pdfmetrics.stringWidth(trial, face, size) > width:
                self.text(row, x, y, size, face, color)
                row, y = word, y+size*1.42
            else:
                row = trial
        self.text(row, x, y, size, face, color)
        return y + size*1.42

    def plate(self, key, x, y, *, width=None, height=None):
        if key not in self.plates:
            with Image.open(ROOT / f'assets/images/{key}.webp') as im:
                buf = BytesIO()
                im.convert('RGB').save(buf, format='JPEG', quality=94)
                self.plates[key] = ImageReader(BytesIO(buf.getvalue()))
        image = self.plates[key]
        iw, ih = image.getSize()
        scale = min(width/iw if width else float('inf'), height/ih if height else float('inf'))
        w, h = iw*scale, ih*scale
        self.pdf.drawImage(image, x, self.h-y-h, w, h)
        return w, h

    def ground(self, color=PAPER):
        self.rect(0, 0, self.w, self.h, color)


book = Sheet('PLAIN_SIGHT_Studies_01-03.pdf', A4, 'Plain Sight — The Observation Archive')
W, H = A4
pages = []


def page(title, chapter, description, source=None, ground=PAPER, furniture=True):
    n = len(pages)+1
    pages.append(dict(page=n, title=title, chapter=chapter, description=description, sourceId=source))
    book.ground(ground)
    book.pdf.bookmarkPage(f'p{n}')
    if n in (1,3,5,11,17,23):
        book.pdf.addOutlineEntry(title, f'p{n}', 0)
    if furniture:
        ink = PAPER if ground in (INK, MULBERRY) else INK
        book.rule(36,H-43,W-72,ink)
        book.text('PLAIN SIGHT     /     '+chapter.upper(),36,H-25,9,'Medium',ink)
        book.text(f'{n:02d}   /   24',W-77,H-25,9,'Medium',ink)


def finish():
    book.pdf.showPage()


def obs(s):
    return 'OBS. '+s['number'].zfill(3)


page('The Observation Archive','Cover','Mulberry cover with the complete anthurium and water glass in a vertical plate.','arrangement-bloom',MULBERRY,False)
book.text('AN INDEPENDENT IMAGE JOURNAL',36,49,10,'Medium',PAPER)
book.rule(36,64,W-72,ROSE)
book.plate('arrangement-bloom',232,142,width=327)
book.text('Plain',31,252,75,'Roman',PAPER)
book.text('Sight',31,333,77,'Italic',PAPER)
book.text('The Observation',36,525,20,'Roman',PAPER)
book.text('Archive',36,552,22,'Italic',PAPER)
book.text('OBS. 003    /    A stem holds the room',232,655,10,'Sans',PAPER)
book.rule(36,754,W-72,ROSE)
book.text('GESTURES     /     ARRANGEMENTS     /     IN BETWEEN',36,778,9,'Medium',PAPER)
book.text('EDITION 04',496,778,9,'Medium',PAPER)
finish()

page('An archive of the ordinary','Opening note','An opening note on the small stone beside the glass and the purpose of an observation record.')
book.text('A NOTE ON LOOKING',36,58,10,'Medium',MULBERRY)
for i,line in enumerate(['Nothing is ordinary','when given enough','attention.']):
    book.text(line,34,168+i*58,50,'Italic' if i==2 else 'Roman')
book.plate('arrangement-bloom-base',312,374,width=246)
book.paragraph('There is a small stone to the right of the glass. It is easy to miss when the flower is in the frame.',36,425,233,15,'Roman')
book.paragraph('Each record starts with a whole scene. Turn the page and something at its edge gets a moment of its own.',36,638,390,16,'Roman')
book.text('Jocelyn Martinez    /    Self-directed publication',36,744,10)
finish()

page('Index of observations','Contents','Five small source images form a contents register with stable observation numbers and page destinations.')
book.text('The register',32,113,55,'Roman')
for i,s in enumerate(SOURCES):
    y=166+i*116
    book.rule(36,y,W-72)
    book.plate(s['id'],36,y+10,width=81,height=89)
    book.text(obs(s),147,y+29,10,'Medium',MULBERRY)
    book.text(s['title'],147,y+61,24,'Roman')
    book.text(s['seriesName'],147,y+85,11)
    book.text(str(s['page']).zfill(2),521,y+53,20,'Italic')
    book.pdf.linkRect('',f'p{s["page"]}',(36,H-y-98,W-36,H-y),thickness=0)
finish()

page('At the edge of a frame','Method','A small wall-led crop with a short score for looking carefully at a single image.','gesture-seated',SAGE)
book.text('A SCORE FOR LOOKING',36,56,10,'Medium')
book.plate('gesture-seated-space',296,115,width=262)
for i,line in enumerate(['Find an edge.','Follow it.','See what stays.']):
    book.text(line,34,503+i*56,46,'Italic' if i==1 else 'Roman')
book.text('The wall beside the seated figure.   OBS. 001 / detail B',36,733,11)
finish()


def chapter(s, name, subject, note, color, image_id):
    page(name,name,f'Chapter opening for {name}. {note}',s['id'],color)
    book.text('STUDY '+{'Gestures':'I','Arrangements':'II','In Between':'III'}[name],36,57,11,'Medium')
    book.text(name,32,150,54 if name=='Arrangements' else 65,'Roman')
    book.rule(36,186,W-72)
    book.text(subject,36,210,10,'Medium')
    book.plate(image_id,239,241,width=320,height=448)
    book.paragraph(note,36,515,158,19,'Italic')
    book.text(obs(s)+'   /   '+('Detail' if image_id!=s['id'] else 'Full scene'),239,719,10)
    finish()


def source(s, phrase):
    page(s['title'],s['seriesName'],s['alt'],s['id'])
    book.text(obs(s)+'    /    FULL SCENE',36,56,10,'Medium',MULBERRY)
    book.text(s['title'],34,114,34,'Roman')
    wt,ht=book.plate(s['id'],36,148,width=W-72,height=536)
    book.rule(36,710,W-72)
    book.paragraph(phrase,36,737,W-82,15,'Roman')
    finish()


def diptych(s,title,caption_a,caption_b):
    a,b=s['crops'][:2]
    page(title,s['seriesName'],f'Two details of {s["title"]}. {caption_a} {caption_b}',s['id'])
    book.text(obs(s)+'   /   DETAILS A & B',36,56,10,'Medium',MULBERRY)
    book.text(title,34,122,37,'Roman')
    _, h_a = book.plate(a['id'],36,174,width=192,height=285)
    book.paragraph('A   /   '+caption_a,36,174+h_a+20,195,11)
    _, h_b = book.plate(b['id'],250,360,width=309,height=337)
    book.paragraph('B   /   '+caption_b,250,360+h_b+20,300,11)
    finish()


chapter(SOURCES[1],'Gestures','Posture and cloth','The hand lifts. The cloth takes longer to settle.',ROSE,'gesture-fabric-detail')
source(SOURCES[0],'The chair holds her weight. The wall gives the posture somewhere to settle.')
diptych(SOURCES[0],'The space beside her','Sleeve, hand and knee gather at the same edge.','Beyond the chair, light has most of the wall to itself.')
source(SOURCES[1],'A turn of the head pulls the eye upward. The longest fold runs in the other direction.')
diptych(SOURCES[1],'What the cloth holds','A lifted hand gathers the cloth at the shoulder.','A diagonal of linen continues after the face leaves the frame.')
page('A fold, held open','Gestures','An enlarged fabric derivative runs to the trim above a dark caption band.','gesture-fabric',INK,False)
book.plate('gesture-fabric-fabric',0,0,width=W)
book.text('What lasts',35,601,57,'Roman',PAPER)
book.text('a little longer.',35,664,57,'Italic',PAPER)
book.text('OBS. 002    /    GESTURES    /    DETAIL B',38,790,10,'Medium',PAPER)
finish()

chapter(SOURCES[2],'Arrangements','Glass, linen and stone','A slight lean keeps the whole arrangement in balance.',LINEN,'arrangement-bloom')
source(SOURCES[2],'The dark flower catches the eye first. Below it, the waterline cuts the stem in two.')
diptych(SOURCES[2],'Below the bloom','The flower and stem hold together in a narrow frame.','Glass, cloth and stone share a ledge. The flower is just outside it.')
source(SOURCES[3],'The fruit weighs down one end of the table. A thin branch reaches toward the other.')
diptych(SOURCES[3],'The weight of a table','The vessel, fruit and glass make a compact group.','The glass sits beneath a branch and a descending band of sunlight.')
page('Between two glasses','Arrangements','Two glass details from different arrangements sit across a shared horizontal rule.','arrangement-table',MULBERRY)
book.text('Between',33,121,60,'Roman',PAPER)
book.text('two glasses.',33,187,62,'Italic',PAPER)
book.plate('arrangement-bloom-base',36,321,width=254)
book.plate('arrangement-table-objects',306,351,width=253)
book.text('OBS. 003    /    LOW GLASS',36,603,9,'Medium',PAPER)
book.text('OBS. 004    /    STEMMED GLASS',306,603,9,'Medium',PAPER)
book.paragraph('One sits on stone. The other seems to stand above the cloth on the finest thread.',36,680,414,20,'Roman',PAPER)
finish()

chapter(SOURCES[4],'In Between','A room and its light','The chair gives the empty room someone’s measure.',SAGE,'between-room-window')
source(SOURCES[4],'The chair is just far enough from the doorway to leave a path for the light.')
page('Through the opening','In Between','The tall doorway crop occupies the left page edge beside a small view of its parent scene.','between-room')
book.plate('between-room-window',0,0,height=747)
book.text('OBS. 005 / DETAIL A',357,76,10,'Medium',MULBERRY)
book.text('Through',355,163,39,'Roman')
book.text('the opening',355,210,36,'Italic')
book.paragraph('With the chair outside the frame, the sliver of tree is enough to suggest another place.',357,290,198,13)
book.plate('between-room',357,453,height=211)
book.text('The full room',357,692,10)
finish()
page('The chair and its shadow','In Between','Two room details isolate the chair and the passage of sunlight across the floor.','between-room')
book.text('OBS. 005   /   DETAILS B & C',36,56,10,'Medium',MULBERRY)
book.text('The chair and its shadow',34,120,37,'Roman')
book.plate('between-room-chair',36,171,height=424)
book.plate('between-room-shadow',305,359,width=254)
book.text('B   /   A chair for scale.',36,626,11)
book.paragraph('C   /   Across the floor, a bright edge joins chair and opening.',305,626,240,11)
finish()
page('Anatomy of a room','In Between','A contact sheet pairs the complete room with all three derivatives, labelled A through C.','between-room')
book.text('One room, three edits',34,112,42,'Roman')
book.plate('between-room',36,159,height=381)
book.text('OBS. 005   /   FULL SCENE',36,568,10,'Medium')
for i,crop in enumerate(SOURCES[4]['crops']):
    y=164+i*178
    book.plate(crop['id'],325,y,height=126,width=143)
    book.text('ABC'[i]+'    /    '+['Opening','Chair','Floor'][i],325,y+149,11)
book.paragraph('Three frames share the same source. Each one shifts the room’s centre of gravity.',36,697,263,15,'Roman')
finish()
page('A small exercise','Field assignment','A practical field exercise for making a personal photograph of an object and a changing shadow.',ground=SAGE)
book.text('FIELD ASSIGNMENT',36,58,10,'Medium')
for i,line in enumerate(['Leave the chair','where it is.']):
    book.text(line,33,185+i*61,55,'Italic' if i else 'Roman')
for i,(title,detail) in enumerate([('Choose a subject','A glass of water, a folded sleeve or an empty chair by a window.'),('Keep the frame','Make one wide photograph. Wait until the shadow moves and make a second from the same place.'),('Write one line','Name the first thing you saw and the thing you almost missed. Keep both uncropped files.')]):
    y=373+i*122
    book.rule(36,y-25,W-72)
    book.text(title,36,y+4,18,'Roman')
    book.paragraph(detail,233,y+2,324,12)
finish()
page('Colophon','Colophon','Design, photographic provenance, typography, edition format and physical proofing status.')
book.text('Colophon',33,124,60,'Roman')
for i,(title,body) in enumerate([
    ('Direction & design','Jocelyn Martinez. A self-directed portfolio project in photographic editing, publication design and digital exhibition.'),
    ('Image material','Five existing AI-generated scenes and eleven editorial crops derived from those scenes. Observation numbers identify images across media.'),
    ('Type & colour','Bodoni Moda and DM Sans. Paper, soft ink and mulberry carry the edition. Sage and faded rose divide the studies.'),
    ('Production','24 A4 portrait pages. Embedded type and RGB images. Digital review edition with trim-edge compositions. Physical papers, bleed and press colour require printer proofing.')]):
    y=202+i*124
    book.rule(36,y-22,W-72)
    book.text(title,36,y+5,18,'Roman')
    book.paragraph(body,235,y+3,317,12)
book.text('Open the observation archive online',36,735,13,'Medium',MULBERRY)
book.pdf.linkURL('https://jocelyn-martinez-ui.github.io/plain-sight/',(36,H-744,370,H-716))
finish()
page('A place to return to','Back cover','A small room detail and a final invitation on the mulberry back cover.','between-room',MULBERRY,False)
book.plate('between-room-chair',36,74,height=250)
book.text('OBS. 005   /   DETAIL B',36,346,9,'Medium',PAPER)
book.text('A place to',32,600,62,'Roman',PAPER)
book.text('return to.',32,667,64,'Italic',PAPER)
book.rule(36,753,W-72,ROSE)
book.text('PLAIN SIGHT     /     THE OBSERVATION ARCHIVE',36,777,10,'Medium',PAPER)
finish()
book.pdf.save()


def render(sheet, dest, prefix, size):
    dest.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:
        subprocess.run(['pdftoppm','-scale-to',str(size),'-png',str(sheet.path),str(Path(tmp)/'p')],check=True)
        for i,path in enumerate(sorted(Path(tmp).glob('p-*.png')),1):
            with Image.open(path) as im:
                im.save(dest/f'{prefix}-{i:02d}.webp',quality=88, method=5)
                if prefix=='page':
                    im.thumbnail((213,300),Image.Resampling.LANCZOS)
                    im.save(dest/f'thumb-{i:02d}.webp',quality=83,method=5)


reader=PdfReader(book.path)
assert len(reader.pages)==len(pages)==24
for entry,pdf_page in zip(pages,reader.pages):
    entry['text']=pdf_page.extract_text().strip()+'\n\nIMAGE DESCRIPTION\n'+entry['description']
(ROOT/'src/publication-pages.json').write_text(json.dumps(pages,indent=2,ensure_ascii=False)+'\n')
render(book,ROOT/'assets/publication','page',1200)

poster=Sheet('PLAIN_SIGHT_Observation_Poster.pdf',A3,'Plain Sight — Observation poster')
poster.ground(MULBERRY)
poster.text('PLAIN SIGHT     /     A DIGITAL EXHIBITION',48,70,16,'Medium',PAPER)
poster.rule(48,89,poster.w-96,ROSE)
poster.plate('arrangement-bloom',320,168,width=473)
poster.text('Plain',41,349,105,'Roman',PAPER)
poster.text('Sight',41,463,110,'Italic',PAPER)
poster.text('The Observation',48,727,29,'Roman',PAPER)
poster.text('Archive',48,769,31,'Italic',PAPER)
poster.text('OBS. 003    /    A stem holds the room',320,912,15,'Sans',PAPER)
poster.rule(48,1013,poster.w-96,ROSE)
poster.text('Nothing is ordinary when given enough attention.',46,1065,27,'Italic',PAPER)
poster.text('jocelyn-martinez-ui.github.io/plain-sight/',48,1121,17,'Sans',PAPER)
poster.pdf.linkURL('https://jocelyn-martinez-ui.github.io/plain-sight/',(48,50,519,94))
poster.pdf.showPage()
poster.pdf.save()
render(poster,ROOT/'assets/exhibition','poster',1000)

card=Sheet('PLAIN_SIGHT_Observation_Card.pdf',landscape(A6),'Observation card — OBS. 003')
card.ground(PAPER)
card.text('PLAIN SIGHT',17,23,9,'Medium')
card.text('OBS. 003  /  B',card.w-78,23,9,'Medium')
card.rule(17,35,card.w-34)
card.plate('arrangement-bloom-base',164,48,width=card.w-182)
card.text('Below',16,119,34,'Roman')
card.text('the bloom',16,157,29,'Italic')
card.text('Arrangements',17,242,11)
card.text('The glass, linen and the ledge.',17,card.h-19,9)
card.pdf.showPage()
card.ground(SAGE)
card.text('OBSERVATION RECORD    /    OBS. 003',17,24,9,'Medium')
card.rule(17,35,card.w-34)
card.text('What did you almost miss?',16,76,23,'Roman')
card.paragraph('Look along the top of the stone. Write down which edge you saw first.',17,105,card.w-35,11)
for y in (158,192,226):card.rule(17,y,card.w-34)
card.text('Return to the image    /    digital archive, pp. 12–13',17,card.h-24,9)
card.pdf.linkURL('https://jocelyn-martinez-ui.github.io/plain-sight/publication.html?page=13#reader',(15,15,card.w-18,40))
card.pdf.showPage()
card.pdf.save()
render(card,ROOT/'assets/exhibition','card',800)
print('Built 24 publication pages, one A3 poster and one two-sided A6 card.')
