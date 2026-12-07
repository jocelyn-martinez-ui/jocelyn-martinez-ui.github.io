"""Rebuild the INTERVAL print edition and its trimmed web proofs.
Run from interval/ with Python, fonttools, reportlab, PyMuPDF, Pillow and Node.
"""
from math import sin,cos,pi,sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
import json
import fitz
from PIL import Image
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
ink,paper,ash,signal='#171717','#F2EFE8','#A6A6A2','#D9F44C'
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
def spiral(cx,cy,s=1):
    # Archimedean spiral, one continuous acceleration with a silent centre
    for i in range(1560):
        t=i/1560; a=2*pi*24*t-.4
        r=34+285*t
        x=cx+s*(r*cos(a)+33*sin(a*2+4*t)*t)
        y=cy+s*(r*sin(a)+55*sin(a+7*t)*t)
        dot(x,y,s*(.65+5.8*t**.76)*(.35+.65*(1+sin(a+10*t))*.5))
def echo(x,y,r,n=30):
    for i in range(n):
        t=(i+1)/n
        dot(x+.15*r*t*t,y-.16*r*t,r*(.07+.93*t**1.47),stroke=1.1+t*1.65)
    dot(x,y,r*.048,signal)
def meta(n):
    word(25,52,39)
    text(572,36,'A festival for close listening',14,'Medium',-.016,align='right')
    text(572,54,'Saturday  +  Sunday     /     0'+str(n),13,'Book',.005,align='right')
def foot(a,b):
    rule(769);text(26,810,a,26,'Medium',-.046);text(573,809,b,14,'Medium',-.01,align='right')
def arrow(x,y,ang,size,c=None):
    C.saveState();C.translate(x,H-y);C.rotate(ang);C.scale(size/100,size/100)
    C.setLineWidth(10);C.setStrokeColor(HexColor(c or fg));C.line(-48,0,43,0)
    p=C.beginPath();p.moveTo(3,42);p.lineTo(45,0);p.lineTo(3,-42);C.drawPath(p);C.restoreState()
begin('Campaign-Posters')
page();meta(1)
spiral(298,412,.89)
foot('Everything begins with a pause.','Two days    /    Three rooms')
C.showPage()
page(ink)
echo(420,565,311,32)
rect(-12,754,624,108,ink)
meta(2)
text(23,143,'Between\nthe notes.',69,'Medium',-.063,lead=.92)
foot('Acoustic performance','Sat    14:00 – 14:50     /     Room 02')
C.showPage()
page();meta(3)
for i in range(7):
    r=3.10*1.80**i
    dot(299,91+sum(2*3.10*1.80**k+11 for k in range(i))+r,r)

text(26,680,'Saturday',25,'Medium',-.05)
for i,s in enumerate(D['sessions'][:4]):
    x=26+i*140
    text(x,716,s['start'],21,'Medium',-.04)
    text(x,740,s['title'],14,'Book',-.03)
foot('Take your time.','Four sessions    /    Three rooms')
C.showPage()
page(ink);meta(4)
text(22,188,'Know the\nsetting.',106,'Medium',-.068,lead=.91)
for i,(a,b) in enumerate([('Seating','Seated or standing?'),('Light','Daylight or dim light?'),('Sound','Spoken or amplified?')]):
    y=426+110*i;rule(y);text(27,y+41,'0'+str(i+1),18)
    text(113,y+43,a,29,'Medium',-.04);text(113,y+78,b,21)
    for j in range(i+1):dot(549-j*45,y+53,17,signal if j==i else paper)
foot('Plan your visit.','Read each session’s access notes')
C.showPage()
page();meta(5)
text(18,300,'01',303,'Medium',-.048)
arrow(479,195,180,188)
text(25,383,'Listening room',67,'Medium',-.066)
for j in range(9):
    for i in range(16):
        if (i-7.5)**2+(j-4)**2>11:dot(44+34*i,441+j*34,13.4)
foot('Start with listening.','Left from the welcome desk')
C.showPage()
page();meta(6)
text(22,175,'Leave\nsome space.',90,'Medium',-.066,lead=.96)
dot(85,410,58);dot(515,410,58)
text(301,416,'45 minutes',20,'Medium',align='center')
for i,(a,b,d) in enumerate([('11:00 – 11:45','Deep listening','01'),('12:30 – 13:20','Tape as landscape','03')]):
    y=569+100*i;rule(y);text(26,y+53,a,21,'Medium');text(197,y+54,b,25,'Medium',-.04);text(570,y+53,'Room '+d,17,align='right')
foot('Build your programme.','Saturday     /     Sample plan')
C.showPage();export('assets/print/poster-',1080)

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
page(ink);word(38,117,106)
text(48,161,'Pocket listening guide',23,'Medium')
text(552,160,'Saturday   +   Sunday',17,align='right')
echo(249,600,335,35)
rect(-15,768,630,100,ink)
text(48,814,'Make space.',24,'Medium',-.04);text(552,812,'Two days    /    Three rooms',16,align='right')
C.showPage()
folio(2,'An invitation');heading('A different\nkind of\nattention.')
dot(300,507,19)
copy(661,'A room changes when people listen. A small sound\nbecomes a landmark. A pause gives the next note\nsomewhere to begin.')
C.showPage()
folio(3,'The format key');heading('Three ways\nto listen.')
for i,(a,b) in enumerate([('Spoken','A conversation, an introduction or a guided\nexercise in paying attention.'),('Acoustic','The sound of a material in motion. Listen for\nwood, wire and unamplified strings.'),('Amplified','Recordings and electronic sounds played\nthrough speakers. Check the volume notes.')]):
    y=309+157*i;entry(y,a,b)
    for j in range(i+1):dot(541-24*j,y+35,9)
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
dot(510,456,35,signal)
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
page(ink);word(46,72,36);dot(300,405,32,signal)
text(46,719,'For the sound.\nFor the silence.\nFor something new.',29,'Medium',-.04)
text(554,783,'Concept edition',15,align='right')
C.showPage();export('assets/print/guide-',868,digits=2)
begin('Wayfinding-System')
for i,r in enumerate(D['rooms'].values()):
    page();word(27,55,39);text(570,53,'Room guide    /    0'+str(i+1),17,align='right')
    rule(91);text(16,364,'0'+str(i+1),286,'Medium',-.049)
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
    text(169,y+85,r['name'],39,'Medium',-.05);arrow(531,y+72,[180,90,0][i],74,signal)
rule(624);qr(407,652,166,'#rooms')
text(26,736,'Room directory',36,'Medium',-.04)
text(27,789,'Concept venue    /    Digital guide',18)
C.showPage();export('assets/print/sign-',868)
begin('Listening-Card',105,148)
page();word(33,69,47);text(565,69,'A listening note',22,align='right')
for i in range(60):
    a=i*pi/30;dot(300+214*sin(a),389-214*cos(a),4+i*.127)
text(300,402,'One minute.',45,'Medium',-.053,align='center')
text(36,708,'Notice a sound you would usually pass over.\nLet it finish before you name it.',25,lead=1.24)
text(36,802,'Concept edition    /    No admission',18)
C.showPage()
page();text(32,106,'I noticed…',63,'Medium',-.062)
for i in range(6):rect(36,192+i*68,528,1,ash)
word(36,711,34);text(36,759,'Open the room guide',23);arrow(310,752,0,25);qr(373,609,194,'#rooms')
C.showPage();export('assets/print/card-',800)

# Native social artwork and display sizes. Render to sRGB PNG for email and ads.
for i in range(1,5):
    begin('Social',1080,1350,True)
    page(ink if i in (1,4) else paper)
    word(30,58,39);text(568,54,'0%d    /    04'%i,18,align='right')
    if i==1:
        text(26,168,'Everything\nbegins with\na pause.',83,'Medium',-.063,lead=.96)
        echo(460,600,266,24)
        text(32,681,'A festival for\nclose listening.',23,'Medium')
    elif i==2:
        text(26,172,'Three ways\nto listen.',86,'Medium',-.06,lead=.93)
        for j,(a,b) in enumerate([('Spoken','Voices and guided listening'),('Acoustic','Materials and instruments'),('Amplified','Recordings and electronics')]):
            y=319+138*j;rule(y,32,536)
            text(31,y+57,a,38,'Medium',-.047);text(32,y+94,b,21)
            for k in range(j+1):dot(550-k*45,y+65,17)
    elif i==3:
        photo('listening-room',0,93,600,392);dot(511,485,39,signal)
        text(28,575,'The room is\npart of it.',64,'Medium',-.06,lead=.94)
        text(32,707,'Check seating, light and sound before choosing.',22)
    else:
        text(25,169,'Leave a\nlittle room.',82,'Medium',-.06,lead=.95)
        dot(91,427,60);dot(509,427,60)
        text(300,433,'45 minutes',22,align='center')
        text(32,617,'Choose your sessions. Keep time between them.',22)
        rule(652,32,536);text(32,711,'Explore the programme',32,'Medium',-.04,signal)
        arrow(543,700,45,39,signal)
    C.showPage()
    export('assets/digital/frame-%d-'%i,1080,'PNG')
    Path('assets/digital/frame-%d-1.png'%i).rename('assets/digital/frame-%d.png'%i)
begin('Story',1080,1920,True);page(ink);word(34,166,64)
text(36,219,'Saturday  +  Sunday    /    Three rooms',22)
echo(438,514,207,22)
text(32,463,'A new\nsound.',64,'Medium',-.06,lead=.94)
text(31,733,'Your own\npace.',64,'Medium',-.06,lead=.94)
rule(850,34,532);text(35,904,'Find your session',30,'Medium',-.045,signal);arrow(541,895,45,40,signal)
C.showPage();export('assets/digital/story-',1080,'PNG')
for w,h in [(728,90),(300,250),(320,50)]:
    begin('Display',w,h,True);page(ink)
    if w==300:
        word(25,82,70)
        echo(445,299,160,15)
        text(26,206,'Make\nspace.',58,'Medium',-.06,lead=.93)
        text(28,446,'Plan your visit',31,'Medium',-.035,signal);arrow(236,437,45,29,signal)
    else:
        word(14,H*.5+12,36)
        if w==728:
            text(204,43,'A festival for close listening.',16,'Medium',-.032)
        else:
            for k in range(5):dot(202+k*34,H/2,2+k*2.7)
        text(552,H*.5+7,'Programme',21 if w==728 else 25,'Medium',-.02,signal,align='right');arrow(576,H/2,45,17,signal)
    C.showPage();export('assets/digital/ad-',w,'PNG')
    Path('assets/digital/ad-1.png').rename('assets/digital/ad-%dx%d.png'%(w,h))
