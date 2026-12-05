"""Room to Learn mail edition. Rebuild the CMYK review PDF, editable SVGs and InDesign layout data.
Run in an extracted source kit with Python, Pillow, PyMuPDF and ReportLab. File geometry uses trim-relative points.
"""
import csv
import json
import os
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageCms, ImageOps
import fitz
from reportlab import rl_config
from reportlab.graphics.barcode import qr
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

SOURCE = Path(__file__).resolve().parent
OUT = SOURCE.parent
FONTS = SOURCE / 'fonts'
LINKS = SOURCE / 'Links'
rl_config.useA85 = False
B = 9
DEMO = 'https://jocelyn-martinez-ui.github.io/hope-college/giving/'
REPLY = DEMO + '?utm_source=direct_mail&utm_medium=print&utm_campaign=room_to_learn&utm_content=studio_reply#give'
POSTER = DEMO + '?utm_source=campus_poster&utm_medium=print&utm_campaign=room_to_learn&utm_content=studio_poster#give'
COLORS = {'navy': ([100,76,10,65], '#002244'), 'orange': ([0,74,100,0], '#f46a1f'),
          'paper': ([0,0,0,0], '#fffdf9'), 'ink': ([0,0,0,100], '#171d21'),
          'gray': ([0,0,0,72], '#555656'), 'rust': ([16,85,92,24], '#a93f26'),
          'tint': ([0,3,10,0], '#fbf2df')}
FACES = {'roman': ('LiberationSerif-Regular','Liberation Serif','normal','normal'),
         'italic': ('LiberationSerif-Italic','Liberation Serif','italic','normal'),
         'sans': ('LiberationSans-Regular','Liberation Sans','normal','normal'),
         'bold': ('LiberationSans-Bold','Liberation Sans','normal','bold')}
for key, (file, *_) in FACES.items():
    location = FONTS / (file + '.ttf')
    if not location.exists():
        location = Path('/usr/share/fonts/truetype/liberation') / (file + '.ttf')
    pdfmetrics.registerFont(TTFont(key, str(location)))

def width(txt, face, size, tracking=0):
    return pdfmetrics.stringWidth(txt, face, size) + max(0, len(txt)-1)*tracking

class Page:
    def __init__(self, slug, name, w, h):
        self.slug, self.name, self.w, self.h = slug, name, w, h
        self.ops = []
        self.rect(-B, -B, w+2*B, h+2*B, 'paper')
    def rect(self, x, y, w, h, color):
        self.ops.append(dict(kind='rect',x=x,y=y,w=w,h=h,color=color))
    def line(self,x,y,w,color='navy',weight=.6):
        self.rect(x,y,w,weight,color)
    def text(self,x,y,txt,sz,face='roman',color='navy',track=0,align='left',role='Typography'):
        measure=width(txt,face,sz,track)
        if align=='right': x-=measure
        if align=='center': x-=measure/2
        self.ops.append(dict(kind='text',x=round(x,3),y=y,txt=txt,sz=sz,face=face,color=color,
                             track=track,measure=round(measure,3),role=role))
    def lab(self,x,y,txt,sz=7.6,col='navy',align='left'):
        self.text(x,y,txt.upper(),sz,'bold',col,sz*.105,align,'Running type')
    def paragraph(self,x,y,txt,sz,lead,measure,face='roman',color='ink'):
        line=''
        for word in txt.split():
            sample=(line+' '+word).strip()
            if line and width(sample,face,sz)>measure:
                self.text(x,y,line,sz,face,color,role='Correspondence')
                y+=lead
                line=word
            else:
                line=sample
        if line:
            self.text(x,y,line,sz,face,color,role='Correspondence')
            y+=lead
        return y
    def photo(self,name,x,y,w,h):
        self.ops.append(dict(kind='photo',name=name,x=x,y=y,w=w,h=h))
    def qr(self,name,x,y,s):
        self.ops.append(dict(kind='qr',name=name,x=x,y=y,w=s,h=s))
    def url(self,x,y,w,h,dest):
        self.ops.append(dict(kind='url',x=x,y=y,w=w,h=h,dest=dest))

def artwork():
    out=[]
    n=Page('envelope-front','Outer envelope · face',684,297)
    n.rect(-9,-9,242,270,'navy')
    n.lab(22,29,'THE COLLECTION LETTER',7.2,'paper')
    n.line(22,43,190,'paper',.5)
    n.text(20,108,'A letter',45,'roman','paper')
    n.text(20,153,'from the',45,'roman','paper')
    n.text(19,203,'gallery.',49,'italic','orange')
    n.lab(22,239,'ROOM TO LEARN',6.7,'paper')
    n.lab(267,33,'Scholarship correspondence',7.2)
    n.lab(267,47,'Holland, Michigan',7,'gray')
    n.text(339,148,'A friend of Hope',15,'roman','ink')
    n.text(339,166,'Sample address panel',10,'sans','gray')
    n.text(339,181,'Holland, Michigan',10,'sans','gray')
    n.text(267,237,'Independent portfolio specimen',8,'sans','gray')
    out.append(n)
    n=Page('envelope-back','Outer envelope · reverse',684,297)
    n.rect(-9,-9,702,315,'navy')
    n.text(342,132,'Room to Learn.',55,'italic','paper',align='center')
    n.lab(342,161,'SCHOLARSHIP CORRESPONDENCE',8.4,'orange',align='center')
    n.line(59,231,566,'paper',.5)
    n.text(59,252,'The Collection Letter',11,'roman','paper')
    n.text(625,252,'Holland, Michigan',11,'roman','paper',align='right')
    out.append(n)
    n=Page('studio-letter','Scholarship appeal letter',612,792)
    n.text(40,44,'Room to Learn.',30,'italic')
    n.lab(570,29,'ANNUAL SCHOLARSHIP APPEAL',7.5,align='right')
    n.text(570,44,'Holland, Michigan',9.5,'roman','gray',align='right')
    n.line(40,57,532)
    n.lab(40,90,'A LETTER FROM THE COLLECTION')
    n.text(37,150,'Room for a',49)
    n.text(37,201,'closer look.',52,'italic','rust')
    n.photo('press-letter',327,72,245,166)
    n.line(40,259,532)
    n.lab(40,287,'IN THE MARGIN',7.1)
    n.photo('press-tool',40,303,108,89)
    n.paragraph(40,408,'A fern recorded in light on a blue sheet of paper.',9.3,12.5,111,'italic','gray')
    n.text(40,457,'Anna Atkins, 1840s',7.5,'sans','gray')
    n.text(40,469,'National Gallery of Art',7.5,'sans','gray')
    n.text(40,481,'2007.15.1  /  detail',7.5,'sans','gray')
    n.text(177,295,'Dear friend,',15,'roman')
    by=326
    for paragraph in [
        'Look at the fern at the top of this letter. One frond branches into dozens of leaflets. In the 1840s, Anna Atkins used light to record those shapes on paper. What did you notice the second time you looked?',
        'A college education is full of moments like that. A student stays to ask a question, tries a different approach, or returns to a class that has opened up something new.',
        'A scholarship helps a family meet the cost of that education. Would you consider a gift to the Hope Fund so another student can find a place at the table?',
        'If this letter brings one of your own classrooms to mind, keep that memory close. It is a good place to begin.'
    ]:
        by=n.paragraph(177,by,paragraph,13.1,18.25,390)+11
    n.text(177,by+1,'With gratitude,',13.3,'italic')
    n.text(177,by+22,'Room to Learn',14.5)
    n.line(40,716,532)
    n.lab(40,738,'ENCLOSED',7.1)
    n.text(177,738,'A response slip with the scholarship giving preview.',11.2)
    n.text(40,767,'Independent portfolio edition  /  Anna Atkins, National Gallery of Art',7.5,'sans','gray')
    n.text(572,767,'The Collection Letter',8,'italic','gray',align='right')
    assert by+24<705,by
    out.append(n)
    n=Page('reply-front','Response slip · front',594,252)
    n.rect(-9,-9,612,270,'tint')
    n.lab(22,29,'THE HOPE FUND',7.5)
    n.lab(570,29,'SCHOLARSHIP RESPONSE SLIP',7.2,align='right')
    n.line(22,40,548)
    n.text(20,109,'A place',57)
    n.text(20,165,'at the table.',58,'italic','rust')
    n.paragraph(344,84,'If you would like to help a student meet the cost of a Hope education, start with a scholarship gift.',14,18,220,'roman')
    n.lab(344,158,'GIVING OPTIONS',7.2)
    n.text(344,178,'One-time or monthly',12,'sans')
    n.line(22,198,548)
    n.text(22,224,'Room to Learn.',14,'italic')
    n.text(570,223,'Turn over for the giving preview',10.1,'sans',align='right')
    out.append(n)
    n=Page('reply-back','Response slip · reverse',594,252)
    n.lab(22,28,'THE COLLECTION LETTER',7.3)
    n.lab(570,28,'A GIVING GUIDE',7.3,align='right')
    n.line(22,41,548)
    n.text(21,85,'Choose your next step.',28)
    n.text(22,115,'01',10,'bold','rust')
    n.text(50,116,'Open the sample giving experience.',13)
    n.text(22,144,'02',10,'bold','rust')
    n.text(50,145,'Choose a scholarship designation and amount.',13)
    n.text(22,173,'03',10,'bold','rust')
    n.text(50,174,'Review the gift and try the thank-you screen.',13)
    n.qr('studio-reply',456,54,108)
    n.text(510,184,'Scan the preview',10,'italic',align='center')
    n.line(22,199,548)
    n.text(22,221,'jocelyn-martinez-ui.github.io/hope-college/giving/',9,'sans')
    n.text(570,221,'Portfolio demo · no payments',8.3,'sans','gray',align='right')
    n.url(21,208,335,18,REPLY)
    out.append(n)
    n=Page('acknowledgment-front','Acknowledgment card · front',396,306)
    n.photo('press-card',-9,-9,236,324)
    n.rect(227,-9,178,324,'navy')
    n.lab(241,33,'ROOM TO LEARN',7.6,'paper')
    n.line(241,47,132,'paper',.55)
    n.text(238,122,'With',45,'roman','paper')
    n.text(237,169,'thanks.',49,'italic','orange')
    n.text(241,246,'For the room',14,'roman','paper')
    n.text(241,263,'you make.',14,'roman','paper')
    out.append(n)
    n=Page('acknowledgment-back','Acknowledgment card · reverse',396,306)
    n.lab(23,28,'SCHOLARSHIP STEWARDSHIP',7.2)
    n.line(23,42,350)
    n.text(22,85,'Dear friend,',24,'italic')
    y=n.paragraph(23,119,'Thank you for making a scholarship part of your giving. A gift like yours helps a student meet the cost of a semester and return to the work they have begun.',13.4,18.2,347)
    y=n.paragraph(23,y+12,'We hope the fern on this card brings to mind a class that changed the way you look at the world.',13.4,18.2,347)
    n.text(23,y+17,'Room to Learn',16,'italic')
    n.line(23,261,350)
    n.text(23,282,'Portfolio stewardship specimen',7.4,'sans','gray')
    n.text(372,282,'Front  /  Anna Atkins, NGA 2007.15.1',7.4,'sans','gray',align='right')
    out.append(n)
    n=Page('studio-poster','Scholarship poster',792,1224)
    n.rect(-9,-9,810,1242,'navy')
    n.text(38,59,'Room to Learn.',33,'italic','paper')
    n.lab(752,38,'SCHOLARSHIP CORRESPONDENCE',8.5,'paper',align='right')
    n.text(752,58,'Holland, Michigan',12.5,'roman','paper',align='right')
    n.line(40,78,712,'paper')
    n.photo('graves-poster',-9,97,810,487)
    n.rect(34,523,238,42,'navy')
    n.text(47,550,'Graves Hall  /  Holland, Michigan',12,'italic','paper')
    n.lab(40,630,'ANNUAL SCHOLARSHIP APPEAL',9,'orange')
    n.text(33,766,'Leave',155,'roman','paper')
    n.text(31,912,'room.',172,'italic','orange')
    n.paragraph(445,758,'For the question after class. For a closer look at a specimen. For someone still finding their way.',22.5,27.8,284,'roman','paper')
    n.line(40,957,712,'paper')
    n.text(40,1010,'Make a place for a student.',33,'roman','paper')
    n.paragraph(42,1048,'Explore a scholarship gift through the Room to Learn giving prototype.',16,21,462,'sans','paper')
    n.qr('studio-poster',641,989,111)
    n.text(696,1121,'Giving preview',11,'italic','paper',align='center')
    n.line(40,1150,712,'paper')
    n.text(40,1172,'Graves Hall at Hope College · MSwierenga, 2023 · cropped and toned · CC BY-SA 4.0',8.2,'sans','paper')
    n.text(40,1192,'Independent portfolio edition  /  jocelyn-martinez-ui.github.io/hope-college/giving/',8.2,'sans','paper')
    n.url(41,1178,428,20,POSTER)
    out.append(n)
    return out

CROPS = {
    'press-letter': ('studio-print.jpg', (0.42,0.47), (245,166), False),
    'press-tool': ('studio-print.jpg', (.45,.50), (108,89), False),
    'press-card': ('studio-print.jpg', (0.62,0.43), (236,324), False),
    'graves-poster': ('campus-print.jpg', (0.53,0.58), (810,487), True),
}
def make_links():
    LINKS.mkdir(exist_ok=True)
    for title,(original,center,pt,mono) in CROPS.items():
        target=LINKS/(title+'.jpg')
        if target.exists(): continue
        im=Image.open(OUT.parent.parent/'photo'/'assets'/original).convert('RGB')
        # Preserve native pixels when the intended 300-ppi crop would require enlargement.
        ar=pt[0]/pt[1]; iw,ih=im.size
        if title=='press-tool':
            im=im.crop((iw*.49,ih*.22,iw*.83,ih*.46));iw,ih=im.size
        max_w=min(iw,ih*ar)
        pw=round(min(pt[0]*300/72,max_w));ph=round(pw/ar)
        view=ImageOps.fit(im,(pw,ph),method=Image.Resampling.LANCZOS,centering=center)
        if mono:
            view=ImageOps.grayscale(view)
            view=ImageOps.autocontrast(view,cutoff=.18)
            view=ImageOps.colorize(view,black=(22,28,28),white=(241,235,217))
        view.convert('RGB').save(target,quality=91,subsampling=0,optimize=True)

def matrix(url):
    code=qr.QrCodeWidget(url,barLevel='M')
    code.qr.make()
    return code.qr.modules

QRS={name:matrix(url) for name,url in [('studio-reply',REPLY),('studio-poster',POSTER)]}
def qr_rects(name, x, y, width):
    grid=QRS[name]; unit=width/(len(grid)+8)
    for j,row in enumerate(grid):
        i=0
        while i<len(row):
            if not row[i]:
                i+=1;continue
            end=i+1
            while end<len(row) and row[end]: end+=1
            yield x+(4+i)*unit,y+(4+j)*unit,(end-i)*unit,unit
            i=end

def cmyk_images(tmp):
    rgb=ImageCms.createProfile('sRGB')
    target_path=Path(os.environ.get('ROOM_CMYK_PROFILE','/usr/share/color/icc/ghostscript/default_cmyk.icc'))
    target=ImageCms.getOpenProfile(str(target_path))
    for name in CROPS:
        rgb_im=Image.open(LINKS/(name+'.jpg'))
        cmyk=ImageCms.profileToProfile(rgb_im,rgb,target,renderingIntent=1,outputMode='CMYK',flags=0x2000)
        # The review PDF places these converted samples as DeviceCMYK. One general proof profile
        # is documented in the handoff, so no repeated ICC chunks travel in the four JPEGs.
        cmyk.save(tmp/(name+'.jpg'),quality=88,subsampling=0,optimize=True)

def pdf_proof(pages,tmp):
    c=canvas.Canvas(str(OUT/'studio-edition.pdf'),pageCompression=1,invariant=1,initialFontName='sans')
    c.setTitle('Room to Learn | The Collection Letter')
    c.setAuthor('Jocelyn Martinez | independent portfolio edition')
    def ink(k):
        c.setFillColor(CMYKColor(*(v/100 for v in COLORS[k][0])))
    for p in pages:
        w,h=p.w,p.h
        c.setPageSize((w+2*B,h+2*B));c.setTrimBox((B,B,w+B,h+B));c.setBleedBox((0,0,w+2*B,h+2*B));c.setCropBox((0,0,w+2*B,h+2*B))
        c.bookmarkPage(p.slug)
        c.addOutlineEntry(p.name,p.slug,level=0,closed=False)
        c.saveState();c.translate(B,B)
        for o in p.ops:
            k=o['kind'];x,y=o['x'],o['y']
            if k=='rect':
                ink(o['color']);c.rect(x,h-y-o['h'],o['w'],o['h'],stroke=0,fill=1)
            elif k=='text':
                ink(o['color']);t=c.beginText(x,h-y);t.setFont(o['face'],o['sz']);t.setCharSpace(o['track']);t.textOut(o['txt']);c.drawText(t)
            elif k=='photo':
                c.drawImage(str(tmp/(o['name']+'.jpg')),x,h-y-o['h'],o['w'],o['h'])
            elif k=='qr':
                ink('paper');c.rect(x,h-y-o['h'],o['w'],o['h'],fill=1,stroke=0);ink('ink')
                path=c.beginPath()
                for rx,ry,rw,rh in qr_rects(o['name'],x,y,o['w']):path.rect(rx,h-ry-rh,rw,rh)
                c.drawPath(path,fill=1,stroke=0)
                destination=REPLY if o['name']=='studio-reply' else POSTER
                c.linkURL(destination,(x,h-y-o['h'],x+o['w'],h-y),relative=1,thickness=0)
            elif k=='url':
                c.linkURL(o['dest'],(x,h-y-o['h'],x+o['w'],h-y),relative=1,thickness=0)
        c.restoreState();c.showPage()
    c.save()

def svg_sources(pages):
    ns='http://www.w3.org/2000/svg';xl='http://www.w3.org/1999/xlink'
    ET.register_namespace('',ns);ET.register_namespace('xlink',xl)
    def el(parent,key,attrs):
        return ET.SubElement(parent,'{'+ns+'}'+key,{k:str(v) for k,v in attrs.items()})
    svgs=SOURCE/'Artboards';svgs.mkdir(exist_ok=True)
    for p in pages:
        head=ET.Element('{'+ns+'}svg',{'width':f'{p.w+18}pt','height':f'{p.h+18}pt','viewBox':f'-9 -9 {p.w+18} {p.h+18}'})
        el(head,'title',{}).text=p.name+' | Room to Learn'
        art=el(head,'g',{'id':'Print-art'})
        for o in p.ops:
            k=o['kind'];x,y=o['x'],o['y']
            if k=='rect':
                el(art,'rect',dict(x=x,y=y,width=o['w'],height=o['h'],fill=COLORS[o['color']][1]))
            elif k=='text':
                _,face,style,weight=FACES[o['face']]
                el(art,'text',{'x':x,'y':y,'font-size':o['sz'],'letter-spacing':o['track'],'font-family':face,
                               'font-style':style,'font-weight':weight,'fill':COLORS[o['color']][1]}).text=o['txt']
            elif k=='photo':
                el(art,'image',{'x':x,'y':y,'width':o['w'],'height':o['h'],'{'+xl+'}href':'../Links/'+o['name']+'.jpg'})
            elif k=='qr':
                el(art,'rect',{'x':x,'y':y,'width':o['w'],'height':o['h'],'fill':'#fff'})
                runs=' '.join('M%.3f %.3fh%.3fv%.3fh-%.3fz'%(rx,ry,rw,rh,rw) for rx,ry,rw,rh in qr_rects(o['name'],x,y,o['w']))
                el(art,'path',{'d':runs,'fill':'#111'})
        hidden=el(head,'g',{'id':'Trim-and-safe-guides','display':'none','fill':'none'})
        el(hidden,'rect',dict(x=0,y=0,width=p.w,height=p.h,stroke='#00a4ff'))
        el(hidden,'rect',dict(x=18,y=18,width=p.w-36,height=p.h-36,stroke='#ec0097'))
        ET.indent(head);ET.ElementTree(head).write(svgs/(p.slug+'.svg'),encoding='utf-8',xml_declaration=True)
    # Supply QR art as vector PDFs for native InDesign placement.
    for name in QRS:
        c=canvas.Canvas(str(LINKS/(name+'-qr.pdf')),pagesize=(108,108),invariant=1)
        c.setFillColorCMYK(0,0,0,0);c.rect(0,0,108,108,fill=1,stroke=0)
        c.setFillColorCMYK(0,0,0,1);path=c.beginPath()
        for x,y,w,h in qr_rects(name,0,0,108):path.rect(x,108-y-h,w,h)
        c.drawPath(path,fill=1,stroke=0);c.showPage();c.save()
    payload={'colors':{k:v[0] for k,v in COLORS.items()},'pages':[{'name':p.name,'slug':p.slug,'w':p.w,'h':p.h,'ops':p.ops} for p in pages]}
    (SOURCE/'layout.jsxinc').write_text('var roomMail = '+json.dumps(payload,ensure_ascii=False,indent=1)+';\n')

def proof_images(pages):
    pdf=fitz.open(OUT/'studio-edition.pdf')
    with open(OUT/'mail-preflight.csv','w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['Piece','Trim in','Bleed in','Trim inset pt','Layers / output','Image name and effective ppi','Links'])
        for i,p in enumerate(pages):
            leaf=pdf[i]
            assert len(leaf.get_fonts())>=1
            assert tuple(leaf.trimbox)==(9,9,p.w+9,p.h+9),(p.slug,leaf.trimbox)
            assert tuple(leaf.bleedbox)==(0,0,p.w+18,p.h+18)
            assert leaf.get_text().strip(),p.slug
            refs=leaf.get_images(full=True)
            photos=[o for o in p.ops if o['kind']=='photo']
            assert len(refs)==len(photos)
            placed=[]
            for o in photos:
                with Image.open(LINKS/(o['name']+'.jpg')) as im:
                    ppi=round(min(im.width*72/o['w'],im.height*72/o['h']))
                    placed.append(f"{o['name']} {ppi} ppi")
                assert ppi>=220
            for ref in refs: assert ref[5]=='DeviceCMYK',(ref,leaf.number)
            label=f'{p.w/72:g} × {p.h/72:g}'
            writer.writerow([p.name,label,.125,9,'Embedded live type, vector rules / process CMYK',', '.join(placed),' | '.join(l.get('uri','') for l in leaf.get_links())])
            for o in p.ops:
                if o['kind']=='text':
                    assert o['x']>=17 and o['x']+o['measure']<=p.w-17,(p.slug,o['txt'],o['x'],o['measure'])
            pix=leaf.get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=leaf.trimbox,alpha=False)
            im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
            dest=OUT/'.proofs';dest.mkdir(exist_ok=True)
            im.save(dest/(p.slug+'.png'))
            if p.slug=='studio-poster': im.save(OUT/'poster.webp',quality=88,method=6)

if __name__=='__main__':
    make_links()
    pages=artwork()
    with tempfile.TemporaryDirectory() as temp:
        here=Path(temp);cmyk_images(here);pdf_proof(pages,here)
    svg_sources(pages);proof_images(pages)
