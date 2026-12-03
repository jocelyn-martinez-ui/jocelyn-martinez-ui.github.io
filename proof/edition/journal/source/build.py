"""Typeset the PROOF journal in millimetres. Run with Python 3 and requirements.txt."""
import io
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
from PIL import Image, ImageCms, ImageOps
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject, NumberObject, RectangleObject, TextStringObject
from reportlab import rl_config
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

rl_config.useA85 = 0
HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get('PROOF_OUTPUT', HERE.parent))
OUT.mkdir(parents=True, exist_ok=True)
FONTS = {'Display':'LiberationSans-Bold','Text':'LiberationSerif-Regular','Italic':'LiberationSerif-Italic','Caption':'LiberationMono-Regular'}
for family, name in FONTS.items():
    pdfmetrics.registerFont(TTFont(family, str(HERE/'fonts'/f'{name}.ttf')))

W,H,B = 148,210,3
INK,BONE,FIRE,LIME,WHITE,GRAY,COOL,MID = 'ink','bone','fire','lime','white','gray','cool','mid'
# K-only body copy avoids four-plate fringes.
COLORS = {
 INK:('#191a18',(0,0,0,0.96)), BONE:('#f3f0e7',(0,.014,.053,.025)),
 FIRE:('#fa532b',(0,.78,.90,0)), LIME:('#d8ef42',(.16,0,.83,0)),
 WHITE:('#ffffff',(0,0,0,0)), GRAY:('#696c60',(0,0,0,.64)),
 COOL:('#c6c9be',(.03,.01,.07,.20)), MID:('#abae9e',(.04,.01,.10,.30)),
 'burn':('#a93620',(0,.78,.88,.36)), 'rust':('#e04524',(0,.81,.91,.13)),
 'lemon':('#84952d',(.18,0,.74,.40))}

CHAPTERS = {1:'Cover',2:'Contents',3:'Editorial',4:'Observation',6:'Composition',10:'Material',
    14:'Interruption',16:'Revision',18:'Reproduction',20:'Release',22:'Colophon',24:'Back cover'}
TITLES = [
 'Between Intention and Execution','Contents','A page begins as a question','Where the eye lands','The edge as evidence',
 'Three intervals','The measure of a line','Read at two distances','Quantity of silence',
 'A sheet changing direction','The returning edge','One sheet, three distances','What a shadow identifies',
 'Bring the plates together','When the error belongs','First pass','Second pass',
 'The same black, in pieces','A matter of frequency','The file after the file','A release note',
 'Reading the specification','Colophon','The last impression']
ALTS = [
 'A black PROOF. masthead sits above a sculptural folded orange band and the italic issue title.',
 'Seven chapter names and folios form a ruled contents list.',
 'A two-paragraph editorial sits beneath an italic serif title. A narrow vermilion column marks the margin.',
 'The original generated studio still appears as a small contact print with a diagram of its crop.',
 'A magnified crop of the same contact sheet sits above an essay about the edge of the frame.',
 'Three rectangular modules progress from compressed intervals to a loose, wide interval.',
 'A typeset essay and a baseline specimen test the measure of a line.',
 'Two typesetting specimens set the same words at different reading distances.',
 'Three ink rectangles define unequal gaps. A large italic word occupies the measured space below.',
 'Left half of a continuous full-bleed black-ground illustration of a folded vermilion sheet.',
 'Right half of the full-bleed print, showing a second group of fine light-colored rulings.',
 'Three close-cropped details of an AI-generated print-studio still form a vertical photo essay.',
 'A generated acetate-and-paper detail sits beside a ruled drawing of a folded corner and an essay about the evidence of a fold.',
 'Three circular registration proofs shift the orange plate in measured steps.',
 'A field of enlarged registration crosses contrasts with a small inset essay.',
 'A fictional launch proof gives equal emphasis to its three lines, with a small critique below.',
 'A revised launch proof establishes the publication title, opening date and action in three sizes.',
 'Four circular dot screens use increasing dot diameter within a constant grid.',
 'Two screen-frequency samples sit beside a technical note about the limits of a digital proof.',
 'A sequence of editorial release decisions leads from manuscript to handoff.',
 'A model handoff note separates the current file, superseded artwork and pending print decisions.',
 'A specification table gives trim, bleed, paper proposal, binding and output details.',
 'Editorial credits, image provenance, production methods and reading instructions close the issue.',
 'A small orange folded band sits on a black field beside the closing imprint.']
FONT_PROFILE = os.environ.get('PROOF_CMYK_PROFILE','/usr/share/color/icc/ghostscript/default_cmyk.icc')
RGB_PROFILE = ImageCms.createProfile('sRGB')
ASSET = Image.open(HERE/'links/hero-studio.webp').convert('RGB')

def width(s, font, size): return pdfmetrics.stringWidth(s,font,size)/mm

class Issue:
    def __init__(self, path, target, art=False):
        self.print = target == 'print'
        self.art = art
        self.b = B if self.print else 0
        self.c = canvas.Canvas(str(path),pagesize=((W+2*self.b)*mm,(H+2*self.b)*mm),pageCompression=1,initialFontName='Display')
        self.c.setTitle('PROOF / Issue 01 — Between Intention and Execution')
        self.c.setAuthor('PROOF • Jocelyn Martinez portfolio')
        self.c.setSubject('Creative production journal | '+target+' edition')
        self.rows = []
        self.plates=[]
        self.yof=lambda y:(H+self.b-y)*mm
        self.xof=lambda x:(x+self.b)*mm
        self.bounds=[]
    def color(self, k, stroke=False):
        rgb,process = COLORS[k]
        if self.print:
            fun=self.c.setStrokeColorCMYK if stroke else self.c.setFillColorCMYK
            fun(*process)
        else:
            fun=self.c.setStrokeColorRGB if stroke else self.c.setFillColorRGB
            fun(*[int(rgb[i:i+2],16)/255 for i in [1,3,5]])
    def box(self,x,y,w,h,k):
        self.color(k); self.c.rect(self.xof(x),self.yof(y+h),w*mm,h*mm,fill=1,stroke=0)
    def line(self,x,y,X,Y,k=INK,th=.21):
        self.color(k,True);self.c.setLineWidth(th*mm);self.c.line(self.xof(x),self.yof(y),self.xof(X),self.yof(Y))
    def path(self,pts,k,stroke=False,th=.2):
        p=self.c.beginPath(); p.moveTo(self.xof(pts[0][0]),self.yof(pts[0][1]))
        for x,y in pts[1:]: p.lineTo(self.xof(x),self.yof(y))
        self.color(k,stroke); self.c.setLineWidth(th*mm)
        if not stroke:p.close()
        self.c.drawPath(p,stroke=int(stroke),fill=int(not stroke))
    def circle(self,x,y,r,k,stroke=False,th=.22):
        self.color(k,stroke);self.c.setLineWidth(th*mm)
        self.c.circle(self.xof(x),self.yof(y),r*mm,fill=int(not stroke),stroke=int(stroke))
    def text(self,x,y,s,sz=10,font='Text',k=INK,style=None):
        if not s: return
        w=width(s,font,sz)
        assert x>=-0.01 and x+w<W+.02 and y<=H-.5,(self.n,s,round(x+w,1),y)
        style=style or font
        self.items.append(dict(x=round(x,4),base=round(y,4),value=s,pt=sz,font=font,ink=k,style=style))
        if self.art:return
        self.color(k);self.c.setFont(font,sz);self.c.drawString(self.xof(x),self.yof(y),s)
    def label(self,x,y,s,k=INK):self.text(x,y,s,7.25,'Caption',k)
    def para(self,x,y,wide,s,size=12.2,step=5.35,k=INK,font='Text'):
        words=s.split();line=''
        for word in words:
            test=(line+' '+word).strip()
            if line and width(test,font,size)>wide:
                self.text(x,y,line,size,font,k,'Body' if font=='Text' else font);y+=step;line=word
            else:line=test
        if line:self.text(x,y,line,size,font,k,'Body' if font=='Text' else font); y+=step
        return y
    def photo(self,x,y,w,h,region,name,source=ASSET):
        img=source.crop(region); ir=img.width/img.height; fr=w/h
        if ir>fr:
            q=int(img.height*fr); l=(img.width-q)//2; img=img.crop((l,0,l+q,img.height))
        else:
            q=int(img.width/fr); t=(img.height-q)//2; img=img.crop((0,t,img.width,t+q))
        ppi=min(img.width/(w/25.4),img.height/(h/25.4)); assert ppi>=295,(name,ppi)
        self.plates.append({'page':self.n,'crop':name,'pixels':list(img.size),'size_mm':[w,h],'effective_ppi':round(ppi,1)})
        if self.print: img=ImageCms.profileToProfile(img,RGB_PROFILE,FONT_PROFILE,outputMode='CMYK',renderingIntent=1)
        bio=io.BytesIO();img.save(bio,'JPEG',quality=95,subsampling=0);bio.seek(0)
        self.c.drawImage(ImageReader(bio),self.xof(x),self.yof(y+h),w*mm,h*mm)
    def head(self,title,dark=False):
        k=BONE if dark else INK
        self.label(12,12,'PROOF / ISSUE 01',k)
        self.text(136-width(title,'Caption',7.25),12,title,7.25,'Caption',k)
        self.line(12,15,136,15,k,.18)
    def foot(self,dark=False):
        k=BONE if dark else INK
        txt=str(self.n).zfill(2)
        if self.n%2: self.text(136-width(txt,'Caption',7.25),201,txt,7.25,'Caption',k,'Folio')
        else:self.text(12,201,txt,7.25,'Caption',k,'Folio')
    def sheet(self,xx,yy,s,offset=0,light=False):
        # A ruled band folded around a diagonal hinge, built from two continuous edge curves.
        def xy(p):return (xx+s*p[0]-offset,yy+s*p[1])
        def shape(pts,col):self.path([xy(p) for p in pts],col)
        def rule(p,q,col,t):self.line(*xy(p),*xy(q),col,t*s)
        def at(t):
            # Outer and inner edges; a shorter inner contour makes the fan turn in space.
            a=(9+72*t+8*math.sin(t*math.pi), 69-48*t-18*math.sin(t*math.pi))
            b=(40+68*t-18*math.sin(t*math.pi), 87-62*t+2*math.sin(t*math.pi))
            return a,b
        steps=160
        a=[at(i/steps)[0] for i in range(steps+1)]
        b=[at(i/steps)[1] for i in range(steps+1)]
        # Tucked underside and return. The hard fold is the joint shared by both sheets.
        u=[(108,25),(80.9,20.9),(65,0),(98,3)]
        shape(u,'burn' if not light else 'rust')
        for i in range(1,67):
            t=i/67;rule((65+33*t,0+3*t),(81+27*t,21+4*t),INK,.16)
        shape(a+list(reversed(b)),FIRE)
        for i in range(1,131):
            t=i/131; p,q=at(t);rule(p,q,INK if t<.67 else ('burn' if not light else BONE),.115+.17*(1-t))
        shape([(9,69),(40,87),(26,103),(0,85)],INK if not light else BONE)
        for i in range(1,42):
            t=i/42;rule((9+31*t,69+18*t),(0+26*t,85+18*t),BONE if not light else INK,.14)
    def reg(self,x,y,shift):
        for dx,k in [(shift,FIRE),(0,INK)]:
            self.circle(x+dx,y,10,k,True,.35)
            self.line(x+dx-14,y,x+dx+14,y,k,.4)
            self.line(x+dx,y-14,x+dx,y+14,k,.4)
    def lines(self,x,y,labels,size=23,step=9,k=INK,font='Display'):
        for i,t in enumerate(labels):self.text(x,y+i*step,t,size,font,k)
    def page(self,n):
        self.n=n;self.items=[]
        sec=CHAPTERS[max(i for i in CHAPTERS if i<=n)]
        dark=n in (10,11,15,19,24)
        self.box(-B,-B,W+2*B,H+2*B,INK if dark else BONE)
        if n not in (1,24):
            if n not in (10,11):self.head(sec.upper(),dark)
            self.foot(dark)
        self.draw(n)
        self.rows.append({'n':n,'title':TITLES[n-1],'section':sec,'alt':ALTS[n-1],'items':self.items})
        if not self.art:
            self.c.bookmarkPage('p'+str(n))
            if n in CHAPTERS:self.c.addOutlineEntry(sec,'p'+str(n),level=0)
        self.c.showPage()
    def draw(self,n):
        T,L,R,Q=self.text,self.label,self.box,self.para
        if n==1:
            L(12,12,'INDEPENDENT DESIGN JOURNAL');L(111,12,'ISSUE / 01')
            self.line(12,15,136,15)
            T(9.9,49,'PROOF.',92,'Display')
            self.sheet(22,48,.99)
            self.line(12,157,136,157)
            T(12,173,'Between Intention',34,'Italic');T(12,188,'and Execution',34,'Italic')
            L(12,201,'JOCELYN MARTINEZ');L(110,201,'EDITION 01')
        elif n==2:
            T(12,42,'Contents',37,'Italic')
            L(12,59,'SEVEN MOVEMENTS')
            entries=[('04','Observation','Looking at the edge'),('06','Composition','Setting intervals'),('10','Material','Reading the fold'),('14','Interruption','Finding register'),('16','Revision','Editing a launch'),('18','Reproduction','Separating the dots'),('20','Release','Making a handoff')]
            for i,(f,t,s) in enumerate(entries):
                y=72+i*16;self.line(12,y-5.9,136,y-5.9)
                L(12,y,f);T(27,y,t,14,'Display');T(82,y,s,10,'Italic')
            L(12,190,'22 / SPECIFICATION AND COLOPHON')
        elif n==3:
            R(12,27,2.4,34,FIRE); self.lines(19,39,['A page begins','as a question.'],30,11,font='Italic')
            y=Q(25,83,99,'A proof asks a modest question. Can someone pick up the sheet, understand what it offers and find the next thing to read? The answer rarely arrives in the first file. It shows up when type meets a fold, a photograph meets its crop, or a date falls below the edge of a banner.')
            Q(25,y+7,99,'This issue follows one publication through those encounters. Look at the orange sheet first as a solid, then as a field of lines. Read the launch card twice. Watch what a change in scale does to the order of its words. Each spread keeps a trace of the decision that made the next one necessary.')
            L(25,182,'EDITORIAL / ISSUE 01')
        elif n==4:
            T(12,40,'Where the',32,'Display');T(12,52,'eye lands',32,'Display')
            self.photo(12,70,74,41.7,(0,0,900,507),'Studio field')
            L(12,119,'01 / WORKTABLE, FULL FIELD')
            x,y=92,70;self.box(x,y,43,24.2,COOL);self.box(x+20,y+6,18,13,INK);self.line(x,y+30,x+20,y+14,INK,.3)
            Q(12,145,110,'The book draws the first look. The narrow strip of frames at its left draws the second. It is the only part of the image in which the same gesture repeats at a smaller scale. That makes it a useful hinge between the photograph and a page of type.',12.6)
            L(12,190,'STUDIO STILL / AI-GENERATED SOURCE')
        elif n==5:
            T(12,40,'The edge',32,'Italic');T(12,53,'as evidence',32,'Italic')
            self.photo(87,69,46,29,(320,145,900,507),'Acetate and open book')
            L(87,105,'02 / DETAIL')
            y=Q(12,80,64,'In the first crop, a whole open book gives the reader a familiar scale. Move the window to the right and the book becomes a set of diagonals. A line that once described a page starts to look like a fold in the table itself.',12)
            self.line(12,145,136,145)
            Q(38,157,97,'A crop changes the evidence available to the eye. Keep the contact frame beside the enlargement when that change is the subject of the page.',14.5,6.4,font='Italic')
        elif n==6:
            T(12,41,'Three intervals',27,'Display')
            for i,(a,b) in enumerate([(3,3),(8,8),(4,17)]):
                y=58+i*31
                for x in [12,35+a,58+a+b]:R(x,y,23,17,INK)
                L(111,y+10,['EVEN / A','EVEN / B','ASYMM. / C'][i])
            Q(12,159,105,'The modules never change width. In the third line the wide gap makes the final block read as a separate thought. This is the interval used for the release note on page 21.')
        elif n==7:
            T(12,40,'The measure',31,'Italic');T(12,53,'of a line',31,'Italic')
            y=Q(27,76,101,'On the studio wall a sentence is a shape before it is language. At reading distance, the order reverses. A column that looks elegant from across the room can be exhausting in the hand. We tested the editorial measure by reading a paragraph aloud and listening for the point where the return to the left edge interrupted a phrase.')
            Q(27,y+6,101,'The longer essays sit in one text block. The captions stay short enough to travel with their pictures. Their different rhythms give the eye a reason to change speed.')
            self.line(12,167,136,167); T(12,181,'Letters occupy time.',19,'Italic')
            L(12,190,'TYPE DETAIL / LIBERATION SERIF ITALIC')
        elif n==8:
            T(12,40,'Read at two distances',23,'Display')
            R(12,57,124,50,INK);T(17,82,'Read the issue.',38,'Display',BONE)
            L(18,99,'DISTANCE A / POSTER',BONE)
            R(12,113,63,39,FIRE);T(16,130,'Read the issue.',16,'Display')
            L(16,145,'B / CARD')
            Q(12,168,113,'A poster has room for the invitation to become the image. A card has to carry its action with one hand over the lower edge. The left edge anchors both.')
        elif n==9:
            T(12,40,'Quantity of silence',25,'Display')
            for x,w in [(12,45),(61,8),(87,49)]:R(x,61,w,69,INK)
            L(12,138,'SOLID / 45');L(63,138,'8');L(106,138,'49 MM')
            T(12,161,'Pause.',36,'Italic')
            Q(12,175,114,'The largest gap separates a group from a single element. Its job is visible even when every word has been removed.',12)
        elif n in (10,11):
            self.sheet(27,13,1.92,(n-10)*W,True)
            if n==10:
                L(12,14,'MATERIAL / FOLD STUDY',BONE)
                T(12,38,'A sheet changing',24,'Italic',BONE);T(12,48,'direction',24,'Italic',BONE)
            else:
                L(90,14,'PLATE 01 / VECTOR',BONE)
                L(28,191,'THE RETURNING EDGE / CONTINUOUS SPREAD',BONE)
        elif n==12:
            T(12,39,'One sheet, three distances',21,'Display')
            for i,(region,w,h,caption,detail) in enumerate([
                ((0,0,900,507),69,38,'01 / FIELD','The table establishes scale.'),
                ((300,75,900,445),49,30,'02 / OBJECT','The gutter defines the book.'),
                ((650,160,900,365),20,16,'03 / SURFACE','The transparent area changes tone.')]):
                y=55+i*44; self.photo(12,y,w,h,region,caption); L(87,y+5,caption)
                Q(87,y+14,48,detail,10.2,4.4)
            L(12,187,'THREE CROPS FROM THE SAME GENERATED STILL')
        elif n==13:
            T(12,40,'What a shadow',29,'Italic');T(12,52,'identifies',29,'Italic')
            plate = Image.open(HERE/'links/acetate-source.jpg').convert('RGB')
            self.photo(12,70,70,47,(0,0,1536,1024),'Paper and orange acetate',plate)
            self.path([(88,98),(109,79),(136,93),(112,111)],COOL)
            self.path([(88,98),(109,79),(115,100),(112,111)],MID)
            self.path([(109,79),(136,93),(115,100)],FIRE)
            for i in range(1,42):
                t=i/42;self.line(109+27*t,79+14*t,115+21*t,100-7*t,INK,.1)
            Q(12,139,109,'A fold becomes legible where two surfaces catch different amounts of light. Drawing a dark outline around both edges made the sheet read like a cutout. Letting one edge disappear into the adjacent plane gives the reader enough information to finish the shape.')
            L(12,187,'AI-GENERATED ACETATE STUDY / VECTOR INTERPRETATION')
        elif n==14:
            T(12,40,'Bring the plates',28,'Display');T(12,52,'together.',28,'Display')
            for i,shift in enumerate([4,2,0]):
                x=28+i*45; self.reg(x,91,shift);L(x-10,114,['+4 MM','+2 MM','IN REGISTER'][i])
            y=Q(12,142,111,'Offset two colored crosses and their centers become two competing targets. Reduce the displacement and the second color reads as a fringe. When both centers meet, the orange line disappears under the black.')
            L(12,185,'SCHEMATIC / DISPLACEMENT ENLARGED FOR READING')
        elif n==15:
            T(12,40,'When the',31,'Italic',BONE);T(12,53,'error belongs',31,'Italic',BONE)
            for x,y in [(36,81),(76,81),(116,81),(36,119),(76,119),(116,119)]:
                self.circle(x+1.6,y+1.6,11,FIRE,True,.7);self.circle(x,y,11,BONE,True,.7)
                self.line(x-14,y,x+14,y,BONE,.38);self.line(x,y-14,x,y+14,BONE,.38)
            Q(12,160,112,'A deliberate offset can explain how several impressions make one image. On a folio or a block of small type the same offset would damage reading. We reserve it for the picture plane.',12.4,5.3,BONE)
        elif n in (16,17):
            final=n==17
            T(12,41,'Second pass' if final else 'First pass',31,'Italic')
            R(12,57,124,83,INK if final else COOL)
            if final:
                L(19,70,'PROOF / PUBLICATION LAUNCH',BONE)
                T(18,96,'Issue 01',43,'Display',BONE)
                T(19,113,'Opens 12 June',17,'Italic',BONE)
                R(19,123,48,9,LIME);self.text(22,129,'READ THE ISSUE',8,'Caption')
            else:
                for i,t in enumerate(['Issue 01','Opens 10 June','Read the issue']):T(19,82+i*19,t,23,'Display')
            L(12,149,'FICTIONAL REVIEW / R02' if final else 'FICTIONAL REVIEW / R01')
            Q(12,162,112,'The corrected date sits between publication and action. The lighter, smaller date remains readable. The small acid panel lets the action survive a mobile crop.' if final else 'Three lines have the same weight. The date competes with the title and the action drops into the same rhythm. The fictional reviewer also corrected the launch date from 10 June to 12 June.',12)
        elif n==18:
            T(12,40,'The same black,',28,'Display');T(12,51,'in pieces',28,'Display')
            for j,r in enumerate([.30,.51,.70,.85]):
                x=12+(j%2)*64;y=66+(j//2)*40
                for row in range(12):
                    for col in range(23):self.circle(x+1+col*2.15,y+1+row*2.15,r,INK)
                L(x,y+31,f'DIAMETER / {2*r:.2f} MM')
            Q(12,157,107,'All four fields use the same black. Only the area of paper covered by each dot changes. At a distance the separate marks begin to merge and the four fields read as different tones.')
        elif n==19:
            T(12,40,'A matter of',29,'Italic',BONE);T(12,52,'frequency',29,'Italic',BONE)
            for j,(d,r) in enumerate([(3.1,.77),(1.55,.385)]):
                x=12+j*65;y=67; R(x,y,58,47,BONE)
                for row in range(int(43/d)):
                    for col in range(int(54/d)):self.circle(x+2.3+col*d,y+2.3+row*d,r,INK)
                L(x,123,'COARSE' if j==0 else 'FINE',BONE)
            Q(12,145,109,'Both patches have nearly the same ratio of ink to paper. The fine patch closes up sooner at reading distance. These are enlarged vector models. Paper absorbency, ink density and the press screen determine the tone on a printed sheet.',12.4,5.35,BONE)
            L(12,187,'TONE MODEL / CONSTANT COVERAGE',BONE)
        elif n==20:
            T(12,40,'The file after',30,'Display');T(12,52,'the file',30,'Display')
            for i,(t,d) in enumerate([('Manuscript','Author and editor settle the reading order.'),('Page proof','Designer checks type, images and folios.'),('Output proof','Producer checks boxes, fonts and ink.'),('Handoff','Owner records what can go to the printer.')]):
                y=69+i*25; self.line(12,y,136,y);L(12,y+8,f'{i+1:02}');T(27,y+9,t,15,'Display');T(27,y+17,d,10.5,'Italic')
            Q(12,179,116,'A file can pass its geometry check while a date is still wrong. One set of eyes reads the words. Another inspects the object.',11.5,5)
        elif n==21:
            T(12,41,'A release note',30,'Italic')
            y=Q(12,65,115,'The designer who inherits a folder needs to know which file to open, what changed and what is waiting for a decision. A note with three short entries answers all three questions.')
            for i,(a,b) in enumerate([('CURRENT','issue-01-print.pdf carries the 24 single pages with trim and bleed. The screen edition ends at the trim.'),('SUPERSEDED','The earlier twelve-page raster issue remains in the archive for comparison. It is unsuitable as a replacement print master.'),('PENDING','Confirm paper, finishing and the printer’s ICC profile. Check a folded dummy and a contract proof before approving manufacture.')]):
                y=105+i*27;self.line(12,y,136,y)
                L(12,y+7,a);Q(49,y+8,84,b,10.8,4.6)
        elif n==22:
            T(12,41,'Reading the',29,'Display');T(12,52,'specification',29,'Display')
            spec=[('PAGES','24 single pages, including self-cover'),('TRIM','148 × 210 mm'),('BLEED','3 mm on every print-page edge'),('GRID','12 mm side margins, 5.35 mm body leading'),('TYPE','Liberation Sans, Serif and Mono'),('PRESS FILE','Process CMYK with an embedded output intent'),('STOCK¹','120 gsm uncoated, grain parallel to spine'),('BINDING¹','Saddle stitch, six folded sheets')]
            for i,(a,b) in enumerate(spec):
                y=66+i*12;self.line(12,y,136,y);L(12,y+7,a);T(44,y+7,b,10.1)
            Q(12,175,115,'¹ Stock and binding are proposals. Surface, ink behavior, creep and trim tolerances need printer confirmation and a folded physical proof.',10.5,4.5)
        elif n==23:
            T(12,41,'Colophon',34,'Italic')
            y=Q(12,66,112,'Between Intention and Execution is a self-directed publication for Jocelyn Martinez’s design portfolio. PROOF is a fictional creative production studio. Editorial writing, typesetting, vector illustrations and the digital edition were developed with AI assistance.')
            y=Q(12,y+7,112,'The studio and acetate photographs are AI-generated studies. The three-distance sequence uses actual crops from the existing studio still. The folded ribbon and dot fields are original programmatic drawings. The card review on pages 16–17 is a fictional exercise.')
            y=Q(12,y+7,112,'The print PDF was composed using ReportLab and inspected with Poppler and PyMuPDF. The source package includes the layout code, linked image, typefaces and an InDesign reconstruction script. Adobe application execution and physical press checks remain pending.')
            L(12,186,'PROOF / JOCELYN MARTINEZ / ISSUE 01')
        elif n==24:
            L(12,15,'PROOF / INDEPENDENT DESIGN JOURNAL',BONE)
            self.sheet(48,64,.52,0,True)
            T(12,170,'The last impression.',25,'Italic',BONE)
            self.line(12,179,136,179,BONE)
            L(12,188,'BETWEEN INTENTION AND EXECUTION',BONE);L(12,199,'ISSUE 01',BONE)

def finish(src, dest, press):
    writer=PdfWriter(clone_from=str(src))
    for page in writer.pages:
        bleed=B if press else 0
        page.trimbox=RectangleObject([bleed*mm,bleed*mm,(W+bleed)*mm,(H+bleed)*mm])
        page.bleedbox=RectangleObject([0,0,(W+2*bleed)*mm,(H+2*bleed)*mm])
    if press:
        profile=DecodedStreamObject()
        profile.set_data(Path(FONT_PROFILE).read_bytes())
        profile[NameObject('/N')]=NumberObject(4)
        intent=DictionaryObject({NameObject('/Type'):NameObject('/OutputIntent'), NameObject('/S'):NameObject('/GTS_PDFX'),NameObject('/OutputConditionIdentifier'):TextStringObject(ImageCms.getProfileName(FONT_PROFILE).strip()),NameObject('/Info'):TextStringObject('Working conversion condition; confirm with print supplier.'),NameObject('/DestOutputProfile'):writer._add_object(profile)})
        writer._root_object[NameObject('/OutputIntents')]=ArrayObject([writer._add_object(intent)])
    writer.write(str(dest))

def make():
    with TemporaryDirectory() as temp:
        for target,name,art in [('screen','issue-01-screen.pdf',False),('print','issue-01-print.pdf',False),('print','artwork.pdf',True)]:
            raw=Path(temp)/'pages.pdf';doc=Issue(raw,target,art)
            for n in range(1,25):doc.page(n)
            doc.c.save()
            finish(raw,(HERE/'links' if art else OUT)/name,target=='print')
            if target=='screen':
                (HERE/'layout.json').write_text(json.dumps({'pages':doc.rows,'colors':COLORS,'fonts':FONTS},ensure_ascii=False,indent=1))
                (OUT/'plates.json').write_text(json.dumps(doc.plates,indent=2))
if __name__=='__main__':make()
