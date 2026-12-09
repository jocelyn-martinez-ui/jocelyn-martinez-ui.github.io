"""Rebuild the INTERVAL print edition and its trimmed web proofs.
Run from interval/ with Python, fonttools, reportlab, PyMuPDF, Pillow and Node.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
import json
from impressions import double_impression, minute_points
import fitz
from PIL import Image, ImageOps
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont as PrintFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor

tmp=TemporaryDirectory()
for name,weight in [('Book',450),('Medium',550),('Bold',680)]:
    font=TTFont('assets/fonts/InstrumentSans-variable.woff')
    font=instantiateVariableFont(font,{'wght':weight,'wdth':100})
    font.flavor=None
    font['name'].setName('InstrumentSans-'+name,6,3,1,1033)
    fp=tmp.name+'/'+name+'.ttf'
    font.save(fp)
    fm.registerFont(PrintFont(name,fp))

D=json.loads(check_output(['node','-e','global.window={};require("./data.js");console.log(JSON.stringify(window.IntervalData))']))
ink,paper,ash='#121212','#FBFAF7','#ABA9A3'
base='https://jocelyn-martinez-ui.github.io/interval/index.html'
def begin(name,w=297,h=420,screen=False):
    global C,H,B,S,W,filename
    filename=(tmp.name+'/'+name if screen else 'downloads/INTERVAL-'+name)+'.pdf'
    B=0 if screen else 3*mm
    W=w if screen else w*mm
    S=W/600
    H=600*h/w
    dims=(W+2*B,H*S+2*B)
    C=Canvas(filename,pagesize=dims,pageCompression=1,invariant=1,initialFontName='Book')
    C.setTitle('INTERVAL.   /   '+name.replace('-',' '))
    C.setAuthor('Jocelyn Martinez')
    if B:
        C.setTrimBox((B,B,W+B,H*S+B))
        C.setBleedBox((0,0,*dims))
def rect(x,y,w,h,c):
    C.setFillColor(HexColor(c)); C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def page(bg=paper):
    global fg
    fg=paper if bg==ink else ink
    C.translate(B,B); C.scale(S,S)
    rect(-18,-18,636,H+36,bg)
def text(x,y,s,sz=16,f='Book',track=-.022,c=None,align='left',lead=1.12,limit=None):
    for line in s.split('\n'):
        width=fm.stringWidth(line,f,sz)+(len(line)-1)*sz*track
        if limit and width>limit:
            raise ValueError((line,width,limit))
        xx=x-(0 if align=='left' else width if align=='right' else width/2)
        if xx<-.1 or width+xx>600.1: print('OVERSET',line,xx,width+xx)
        t=C.beginText(xx,H-y); t.setFont(f,sz); t.setCharSpace(sz*track)
        t.setFillColor(HexColor(c or fg)); t.textOut(line); C.drawText(t)
        y+=lead*sz
    return width
def dot(x,y,r,c=None,stroke=0):
    if stroke:
        C.setStrokeColor(HexColor(c or fg)); C.setLineWidth(stroke)
    else: C.setFillColor(HexColor(c or fg))
    C.circle(x,H-y,r,stroke=int(bool(stroke)),fill=int(not stroke))
def word(x,y,size=40,c=None):
    w=text(x,y,'INTERVAL',size,'Bold',-.064,c)
    dot(x+w+size*.113,y-size*.071,size*.076,c)
def rule(y,x=27,w=546,c=None):
    rect(x,y,w,1,c or fg)
def qr(x,y,size,path):
    url=base+path
    q=QrCodeWidget(url,barLevel='M').qr
    q.make()
    step=size/(q.moduleCount+8)
    rect(x,y,size,size,'#ffffff')
    for j,row in enumerate(q.modules):
        for i,val in enumerate(row):
            if val: rect(x+(i+4)*step,y+(j+4)*step,step+.025,step+.025,'#000000')
    C.linkURL(url,(x,H-y-size,x+size,H-y),relative=1,thickness=0)
def export(prefix,width,fmt='WEBP',digits=1):
    C.save()
    doc=fitz.open(filename)
    for i,p in enumerate(doc):
        clip=p.rect+(B,B,-B,-B)
        pix=p.get_pixmap(matrix=fitz.Matrix(width/clip.width,width/clip.width),clip=clip)
        img=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        img=img.resize((width,round(width*H/600)),Image.Resampling.LANCZOS)
        img.save(prefix+str(i+1).zfill(digits)+'.'+fmt.lower(),fmt,quality=92,method=5)
    doc.close()
def segment(x, y, radius, cut, lower, colour=None):
    """Clip a true circle at a horizontal chord. cut is relative to radius."""
    chord = y + radius * cut
    top, bottom = (chord, y + radius) if lower else (y - radius, chord)
    C.saveState()
    mask = C.beginPath()
    mask.rect(x-radius-1, H-bottom, radius*2+2, bottom-top)
    C.clipPath(mask, stroke=0)
    dot(x, y, radius, colour)
    C.restoreState()

def held(x, y, radius, gap, shift=0, colour=None):
    segment(x, y, radius, .34, False, colour)
    segment(x+shift, y+gap, radius, .34, True, colour)

def arrow(x,y,ang,size,c=None):
    C.saveState();C.translate(x,H-y);C.rotate(ang);C.scale(size/100,size/100)
    C.setLineWidth(10);C.setStrokeColor(HexColor(c or fg));C.line(-48,0,43,0)
    p=C.beginPath();p.moveTo(3,42);p.lineTo(45,0);p.lineTo(3,-42);C.drawPath(p);C.restoreState()
def imprint(number, title):
    text(28, 42, 'Studies for a listening festival', 14)
    text(572, 42, f'{title}    /    {number:02}', 14, align='right')

def caption(head, lines, number):
    text(26, 722, head, 39, 'Medium', -.055)
    text(28, 761, lines, 19, lead=1.18)
    text(28, 821, 'INTERVAL.', 16, 'Bold', -.04)
    text(572, 821, f'Listening edition    /    {number:02}', 14, align='right')

begin('Campaign-Posters')
page()
imprint(1, 'Hold')
held(279, 322, 239, 28, 46)
caption('Everything begins with a pause.',
        'A festival for close listening.\nSaturday and Sunday, across three rooms.', 1)
C.showPage()

page(ink)
imprint(2, 'Rest')
# Opposing fragments leave the session title inside the silent measure.
segment(282, 301, 233, 0, False)
text(26, 409, 'Between', 99, 'Book', -.07)
text(194, 497, 'the notes.', 91, 'Medium', -.067)
segment(329, 530, 206, 0, True)
text(28, 779, 'Acoustic performance', 25, 'Medium', -.04)
text(28, 812, 'Saturday    14:00–14:50', 19)
text(572, 812, 'Room 02    /    Studio', 17, align='right')
C.showPage()

page()
imprint(3, 'Entries')
text(23, 154, 'Saturday.', 101, 'Book', -.068)
for i, session in enumerate(D['sessions'][:4]):
    y = 216+i*139
    rule(y, 28, 544)
    text(28, y+44, session['start'], 34, 'Medium', -.05)
    text(28, y+76, session['title'], 19)
    # The distance from the common time axis is proportional to the start time.
    hour, minute = map(int, session['start'].split(':'))
    x = 278 + (60*(hour-11)+minute)*1.35
    dot(x, y+59, 36)
text(28, 817, 'INTERVAL.', 18, 'Bold')
text(572, 817, 'Four entrances into the day', 16, align='right')
C.showPage()

page(ink)
imprint(4, 'Conditions')
# Screen the room photograph in paper-coloured periods. Coverage changes
# with the square of the radius, so take the square root of luminance.
columns, rows = 102, 66
pitch = 600 / columns
room = Image.open('assets/listening-room.webp').convert('L')
room = ImageOps.fit(room, (columns, rows), method=Image.Resampling.LANCZOS)
room = ImageOps.autocontrast(room, cutoff=1)
for row in range(rows):
    for column in range(columns):
        value = room.getpixel((column, row)) / 255
        if value > .015:
            dot((column+.5)*pitch, 82+(row+.5)*pitch,
                pitch * .61 * value**.48, paper)
text(23, 590, 'Room tone.', 104, 'Book', -.068)
for i, (label, note) in enumerate([
    ('Seating','All seated or mixed'),
    ('Light','Steady, daylight or dim'),
    ('Sound','Spoken, acoustic or amplified')]):
    y = 644 + i*58
    rule(y,28,544,ash)
    text(28,y+38,label,24,'Medium',-.04)
    text(572,y+38,note,19,align='right')
C.showPage()

page()
imprint(5, 'Direction')
# Only the rim of the overscale period fits on the sheet.
dot(-101, 357, 303)
text(19, 448, '01', 168, 'Medium', -.058, paper)
arrow(435, 387, 180, 162)
caption('Listening room.', 'Turn left from the welcome desk.\nAll seated. Steady light.', 5)
C.showPage()

page()
imprint(6, 'Distance')
# Two endpoints occupy opposite margins. Each time sits in the ink of
# its own oversized period, while the interval itself is unprinted paper.
dot(29, 192, 139)
text(22, 204, '11:45', 52, 'Medium', -.052, paper)
text(190, 196, 'Deep listening ends', 21)
text(27, 477, '45', 160, 'Book', -.075)
text(240, 430, 'minutes', 41, 'Medium', -.058)
text(240, 473, 'between sounds.', 37, 'Book', -.055)
dot(574, 668, 139)
text(569, 683, '12:30', 50, 'Medium', -.055, paper, align='right')
text(414, 672, 'Tape as landscape begins', 20, align='right')
text(28, 818, 'INTERVAL.', 17, 'Bold')
text(572, 818, 'Saturday    /    Sample itinerary', 14, align='right')
C.showPage()
export('assets/print/poster-',1080)

# A2 exhibition edition. All three plates share a small programme imprint.
def imprint_exposure(label):
    word(30, 813, 22)
    text(570, 812, label, 14, 'Medium', align='right')

begin('Afterimage',420,594)
page()
double_impression(C, 303, H-316, 196, ink)
text(27, 662, 'After the signal.', 73, 'Book', -.065)
text(31, 706, 'Electronic listening performance', 21, 'Medium')
text(31, 735, 'Sunday   13:00–14:00     Room 03, Black box', 17)
imprint_exposure('Afterimage    /    I')
C.showPage()

page(ink)
# The same three lines are printed twice. The second pass is reversed only
# within the full stop, so the letters remain continuous across its edge.
disc_x, disc_y, disc_r = 372, 432, 193
dot(disc_x, disc_y, disc_r, paper)
lines = [(25, 279, 'Between', 140), (156, 425, 'the', 155), (26, 570, 'notes.', 172)]
for colour in [paper, ink]:
    C.saveState()
    if colour == ink:
        aperture = C.beginPath()
        aperture.circle(disc_x, H-disc_y, disc_r)
        C.clipPath(aperture, stroke=0)
    for x, y, line, size in lines:
        text(x, y, line, size, 'Book', -.072, colour)
    C.restoreState()
text(31, 88, 'Acoustic performance', 19, 'Medium')
text(31, 713, 'Saturday   14:00–14:50', 22, 'Medium')
text(31, 742, 'Room 02, Studio', 18)
imprint_exposure('Counterform    /    II')
C.showPage()

page()
text(31, 74, 'A listening exercise in sixty seconds.', 20)
for x, y, r in minute_points(255, 353, 198, 12.5):
    dot(x,y,r)
text(27, 674, 'Small', 97, 'Book', -.069)
text(174, 744, 'sounds.', 97, 'Book', -.069)
text(445, 513, 'Sunday', 19, 'Medium')
text(445, 540, '11:00–11:45', 17)
text(445, 567, 'Room 01', 17)
imprint_exposure('One minute    /    III')
C.showPage()
export('assets/exhibition/impression-',1100)

# Each SVG is individually available as outlined, editable vector paths.
with fitz.open(filename) as plates:
    for i, plate in enumerate(plates, 1):
        plate.set_cropbox(plate.trimbox)
        Path(f'assets/exhibition/impression-{i}.svg').write_text(plate.get_svg_image(text_as_path=True))

# One printed period crosses two landscape A4 leaves. All measurements share
# the 600-unit page width. Both halves use the identical circle and cut line.
begin('Between-Sheets',297,210)
radius = 243
sheet_edge = H
centre_y = sheet_edge - .34*radius
page()
word(29, 45, 23)
text(571, 44, 'A festival for close listening.', 15, align='right')
dot(288, centre_y, radius)
C.showPage()
page()
dot(288, centre_y-sheet_edge, radius)
text(27, 290, 'Everything begins', 51, 'Book', -.059)
text(27, 339, 'with a pause.', 51, 'Medium', -.059)
text(29, 389, 'Between sheets', 16, 'Medium', -.025)
text(571, 389, 'Two-part study    /    INTERVAL.', 14, align='right')
C.showPage()
export('assets/exhibition/leaf-',1000)

begin('Pocket-Listening-Guide',148,210)
def folio(num,title,bg=paper):
    page(bg);word(47,60,24);text(551,59,title,15,'Medium',align='right')
    rule(784,48,504)
    text(48,815,'A festival for close listening',14)
    text(551,815,'%02d'%num,16,'Medium',align='right')
def heading(title):
    text(43,176,title,67,'Medium',-.06,lead=.98)
def copy(y,lines):
    text(48,y,lines,21,'Book',-.015,lead=1.29)
def entry(y,head,body):
    rule(y,48,504);text(47,y+43,head,30,'Medium',-.038)
    text(48,y+80,body,19,lead=1.3)
page();word(37,96,79)
text(42,140,'Pocket listening guide',29,'Book')
text(42,179,'Saturday and Sunday',18)
# A cover mark bleeds through the fore-edge. Its displaced foot returns on page two.
held(476,490,310,30,-62)
text(42,793,'Make space.',28,'Medium',-.05)
text(42,822,'Two days    /    Three rooms',15)
C.showPage()
folio(2,'An invitation')
text(42,155,'A different',78,'Book',-.064)
text(112,228,'kind of',78,'Book',-.064)
text(42,301,'attention.',78,'Medium',-.064)
double_impression(C, 599, H-486, 145, ink)
copy(710,'A room changes when people listen. A small sound\nbecomes a landmark. A pause gives the next note\nsomewhere to begin.')
C.showPage()
folio(3,'The format key');heading('Three ways\nto listen.')
# The two curves meet page two at the binding. All reading matter stays to the right.
double_impression(C, -1, H-486, 145, ink)
for i, (name, note) in enumerate([
    ('Spoken','Voices, conversation and\nguided attention.'),
    ('Acoustic','Wood, wire and unamplified\nstrings in motion.'),
    ('Amplified','Recorded or electronic sound.\nCheck the volume notes.')]):
    y=303+i*152
    rule(y,221,331)
    text(221,y+43,name,32,'Medium',-.044)
    text(221,y+80,note,21,lead=1.25)
C.showPage()
def timetable(day,num):
    folio(num,'Programme');heading(day+'.')
    for i,s in enumerate([s for s in D['sessions'] if s['day']==day]):
        y=235+136*i;rule(y,48,504)
        text(48,y+44,s['start'],30,'Medium',-.04)
        text(48,y+76,'– '+s['end'],17)
        text(176,y+44,s['title'],29,'Medium',-.045,limit=375)
        text(176,y+78,'Room '+s['room']+'   /   '+s['type']+'   /   '+('All seated' if s['seated'] else 'Mixed seating'),18)
        text(176,y+106,s['light']+('   /   Full (sample status)' if s['full'] else ''),16)
    C.showPage()
timetable('Saturday',4)
folio(5,'Saturday    /    Room 03',ink)
def photo(name,x,y,w,h):
    img=Image.open('assets/'+name+'.webp').convert('L')
    from PIL import ImageOps
    img=ImageOps.fit(img,(int(w*2.5),int(h*2.5)),centering=(.5,.5))
    C.drawInlineImage(img,x,H-y-h,w,h)
photo('tape-landscape',-14,94,628,364)
segment(509,456,32,0,True,paper)
text(46,527,'12:30 – 13:20    /    Amplified    /    All seated    /    Dim light',18)
text(45,607,'Tape as landscape.',58,'Medium',-.055,limit=510)
copy(680,'A loop returns with a little of the room caught in it.\nRecorded fragments overlap, fade and begin again.\nExpect changes in volume.')
C.showPage()
timetable('Sunday',6)
folio(7,'Room directory');heading('One welcome.\nThree rooms.')
for i,room in enumerate(D['rooms'].values()):
    y=311+154*i;rule(y,48,504)
    text(44,y+96,'0'+str(i+1),87,'Medium',-.055)
    text(172,y+63,room['name'],32,'Medium',-.045)
    text(173,y+99,['Left','Ahead','Right'][i]+' from the welcome desk',16)
    arrow(518,y+72,[180,90,0][i],58)
C.showPage()
folio(8,'Visitor notes');heading('Know the\nsetting.')
entry(302,'Seating','Look for “All seated” or “Mixed seating” on the\nprogramme. Filter online to see seated sessions.')
entry(464,'Light and sound','Read the light and sound notes for each session.\nRoom 03 has dim light and amplified sound.')
entry(626,'Access and re-entry','This venue is fictional. A real event would need to\nconfirm routes, facilities, quiet space and re-entry.')
C.showPage()
folio(9,'A listening note');heading('Listen a\nlittle closer.')
copy(324,'For one minute, notice a sound you would usually\npass over. Where does it begin? What changes?')
for i in range(6):
    dot(52,444+i*57,4);rect(72,444+i*57,480,.7,ash)
C.showPage()
folio(10,'Personal programme');heading('Leave some\nspace.')
copy(307,'Compare each end time with the next start. Leave\nas much of a break as you need. This page helps\nyou plan. It does not reserve a seat.')
for x,label in [(48,'Day / time'),(215,'Session'),(500,'Room')]:text(x,452,label,16,'Medium')
for i in range(5):rect(48,470+i*63,504,1,ash)
C.showPage()
folio(11,'Digital programme');heading('The guide\ncontinues.')
copy(313,'Open the programme to compare sessions, check\nfor overlaps and keep your choices in this browser.')
qr(42,434,218,'#programme')
text(48,705,'jocelyn-martinez-ui.github.io/interval/',19,'Medium')
text(48,747,'Independent concept edition. All sessions and rooms are fictional.',15)
C.showPage()
page(ink);word(46,72,36);held(299,388,132,14,22,paper)
text(46,719,'For the sound.\nFor the silence.\nFor something new.',29,'Medium',-.04)
text(554,783,'Concept edition',15,align='right')
C.showPage();export('assets/print/guide-',868,digits=2)
begin('Wayfinding-System')
for i,r in enumerate(D['rooms'].values()):
    page();word(27,55,39);text(570,53,'Room guide    /    0'+str(i+1),17,align='right')
    rule(91);dot(147,281,146);text(145,350,'0'+str(i+1),177,'Medium',-.057,paper,align='center')
    arrow(478,259,[180,90,0][i],188)
    text(21,490,r['name'],72,'Medium',-.061,limit=560)
    rule(627)
    text(26,688,['Left','Ahead','Right'][i]+' from the\nwelcome desk',35,'Medium',-.04)
    text(27,807,'Open the digital room guide',17);arrow(369,801,0,26)
    qr(407,652,166,'#room/0'+str(i+1))
    C.showPage()
page(ink);word(25,52,39);text(574,51,'Welcome desk',18,align='right')
text(20,158,'Three rooms.',82,'Medium',-.065)
for i,r in enumerate(D['rooms'].values()):
    y=206+139*i;rule(y);text(24,y+96,'0'+str(i+1),83,'Medium',-.045)
    text(169,y+85,r['name'],39,'Medium',-.05);arrow(531,y+72,[180,90,0][i],74,paper)
rule(624);qr(407,652,166,'#rooms')
text(26,736,'Room directory',36,'Medium',-.04)
text(27,789,'Concept venue    /    Digital guide',18)
C.showPage();export('assets/print/sign-',868)
begin('Listening-Card',105,148)
page();word(33,69,47);text(565,69,'A listening note',22,align='right')
for x, y, radius in minute_points(282, 359, 205, 14):
    dot(x, y, radius)
text(32,654,'One minute.',61,'Book',-.06)
text(36,708,'Notice a sound you would usually pass over.\nLet it finish before you name it.',25,lead=1.24)
text(36,802,'Concept edition    /    No admission',18)
C.showPage()
page();text(32,106,'I noticed…',63,'Medium',-.062)
for i in range(6):rect(36,192+i*68,528,1,ash)
word(36,711,34);text(36,759,'Open the room guide',23);arrow(310,752,0,25);qr(373,609,194,'#rooms')
C.showPage();export('assets/print/card-',800)

# Four A5 brand plates. Values use the same normalized units as the posters.
begin('Identity-Notes',148,210)
folio(1,'Identity notes')
word(42,208,99)
text(45,276,'A period on the baseline.',37,'Book',-.05)
held(283,492,155,18,30)
text(48,704,'Carry the terminal out of the word. Enlarge it until',21)
text(48,731,'its weight is felt before the title is read.',21)
C.showPage()
folio(2,'Construction')
text(44,158,'Open the mark.',64,'Book',-.061)
for x, gap, shift in [(130,0,0),(300,12,0),(458,12,20)]:
    held(x,341,65,gap,shift)
for x, label in [(130,'Whole'),(300,'Cut'),(458,'Displace')]:
    text(x,480,label,20,'Medium',align='center')
copy(593,'Draw a circle. Cut horizontally at 67% of its height.\nOn the opening poster the foot moves right by 10%\nof the diameter and down by 6%. Keep the cut edges\nparallel. At small sizes, use the whole period.')
C.showPage()
folio(3,'Typography and ink')
text(45,178,'Listening.',84,'Book',-.064)
text(47,228,'Instrument Sans Regular    /    Display',19)
text(45,345,'Saturday 11:00',57,'Medium',-.05)
text(47,389,'Instrument Sans Medium    /    Programme',19)
rect(48,477,246,107,ink);rect(299,477,253,107,ash)
text(48,622,'Ink    #121212',20,'Medium');text(299,622,'Rule    #ABA9A3',20,'Medium')
copy(696,'Paper    #FBFAF7. Use ink for small text. Reserve\nthe middle grey for rules, surfaces and dividers.')
C.showPage()
folio(4,'Spacing and time')
text(43,158,'A held beat.',67,'Book',-.062)
for x, size in [(65,4),(208,12),(530,13)]:
    dot(x,313,size)
text(48,446,'Print',28,'Medium')
copy(488,'Keep the main fields quiet. A flush-left title and\na small information band give the eye a return point.')
text(48,615,'Motion',28,'Medium')
copy(657,'Let the closed period grow. Open the cut, then hold\nboth edges still. Close it again before the next word.')
C.showPage()
folio(5,'The exhibition mark')
text(43,157,'Two impressions.',57,'Book',-.062)
for x, separation in [(121,0),(301,.5),(482,1)]:
    double_impression(C,x,H-375,57,ink,separation)
    text(x,495,f'{round(separation*100)}%',20,'Medium',align='center')
copy(610,'Interleave two equal circles in alternating strips.\nShift their centres apart along the same axis. The\noverlap stays solid. Leave the small wordmark intact.')
C.showPage()
C.save()

# Native social artwork and display sizes. Render to sRGB PNG for email and ads.
for i in range(1,5):
    begin('Social',1080,1350,True)
    page(ink if i in (1,4) else paper)
    word(30,58,39);text(568,54,'0%d    /    04'%i,18,align='right')
    if i == 1:
        double_impression(C, 306, H-299, 173, paper)
        text(26,617,'Everything begins',54,'Book',-.058)
        text(26,674,'with a pause.',54,'Medium',-.058)
        text(29,722,'A festival for close listening.',19)
    elif i == 2:
        text(25,169,'Three ways',77,'Book',-.064)
        text(96,241,'to listen.',77,'Book',-.064)
        for j,(name,note) in enumerate([('Spoken','Voices and guided listening'),('Acoustic','Materials and instruments'),('Amplified','Recordings and electronics')]):
            y=300+143*j
            rule(y,32,536)
            text(31,y+56,name,39,'Medium',-.047)
            text(32,y+92,note,21)
            dot(540,y+63,8+j*11)
    elif i == 3:
        photo('listening-room',0,109,600,347)
        segment(496,452,46,0,True)
        text(28,556,'The room is',66,'Book',-.06)
        text(102,617,'part of it.',66,'Medium',-.06)
        text(32,707,'Check seating, light and sound.',23)
    else:
        text(25,180,'Leave a',82,'Book',-.063)
        text(103,257,'little room.',82,'Book',-.063)
        dot(62,385,30)
        dot(538,525,30)
        text(300,459,'45 minutes',23,'Medium',align='center')
        text(32,643,'Choose your sessions. Keep time between them.',22)
        rule(668,32,536)
        text(32,721,'Explore the programme',29,'Medium',-.04)
        arrow(544,711,45,35)
    C.showPage()
    export('assets/digital/frame-%d-'%i,1080,'PNG')
    Path('assets/digital/frame-%d-1.png'%i).rename('assets/digital/frame-%d.png'%i)
begin('Story',1080,1920,True);page(ink);word(34,166,64)
text(36,219,'Saturday  +  Sunday    /    Three rooms',22)
held(477,494,153,19,34)
text(32,463,'A new\nsound.',64,'Medium',-.06,lead=.94)
text(31,733,'Your own\npace.',64,'Medium',-.06,lead=.94)
rule(850,34,532);text(35,904,'Find your session',30,'Medium',-.045,paper);arrow(541,895,45,40,paper)
C.showPage();export('assets/digital/story-',1080,'PNG')
for w,h in [(728,90),(300,250),(320,50)]:
    begin('Display',w,h,True);page(ink)
    if w==300:
        word(25,82,70)
        held(495,307,115,14,25)
        text(26,206,'Make\nspace.',58,'Medium',-.06,lead=.93)
        text(28,446,'Plan your visit',31,'Medium',-.035,paper);arrow(236,437,45,29,paper)
    else:
        word(14,H*.5+12,36)
        if w==728:
            text(204,43,'A festival for close listening.',16,'Medium',-.032)
        else:
            for k in range(5):dot(202+k*34,H/2,2+k*2.7)
        text(552,H*.5+7,'Programme',21 if w==728 else 25,'Medium',-.02,paper,align='right');arrow(576,H/2,45,17,paper)
    C.showPage();export('assets/digital/ad-',w,'PNG')
    Path('assets/digital/ad-1.png').rename('assets/digital/ad-%dx%d.png'%(w,h))

# Keep the fully typeset print PDF and a vector version of each trimmed plate together.
# Editable SVG paths preserve the custom circular mark and optical spacing in any editor.
from zipfile import ZipFile, ZIP_DEFLATED
poster_file = Path('downloads/INTERVAL-Campaign-Posters.pdf')
with fitz.open(poster_file) as document, ZipFile('downloads/INTERVAL-Poster-Artwork.zip', 'w', ZIP_DEFLATED) as archive:
    archive.write(poster_file,poster_file.name)
    for index, plate in enumerate(document,1):
        # Crop before vector conversion so the SVG opens at the finished A3 ratio.
        plate.set_cropbox(plate.trimbox)
        svg = plate.get_svg_image(text_as_path=True)
        archive.writestr(f'INTERVAL-{index:02}.svg',svg)
