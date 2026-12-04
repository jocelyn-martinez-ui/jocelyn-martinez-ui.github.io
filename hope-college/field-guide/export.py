"""Export the eight-page publication from index.html. Requires lxml, Pillow and ReportLab."""
from pathlib import Path
from html import escape
from urllib.parse import urljoin
from lxml import html
from PIL import Image, ImageOps
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
FONT = ROOT.parent / 'studio/editorial/fonts'
PUBLIC = 'https://jocelyn-martinez-ui.github.io/hope-college/field-guide/'
for name, file in [('Display','BodoniModa-Regular'),('Italic','BodoniModa-Italic'),('Body','DMSans-Regular'),('Medium','DMSans-Medium')]:
    pdfmetrics.registerFont(TTFont(name,FONT/(file+'.ttf')))
ink, paper, accent, orange, line = ('#092b43','#faf7f0','#ffac80','#963610','#b8b9b3')
page_w,page_h,margin = 576,720,38
w = page_w-2*margin
doc = Canvas(str(ROOT/'advancement-field-guide.pdf'),pagesize=(page_w,page_h),pageCompression=1)
doc.setTitle('Room to Learn — Advancement Field Guide')
doc.setAuthor('Jocelyn Martinez')
doc.setSubject('Independent scholarship campaign strategy, production and synthetic measurement')
doc.setKeywords('Scholarships, advancement, donor communications, production, portfolio')
def rect(x,top,width,height,color):
    doc.setFillColor(HexColor(color));doc.rect(x,page_h-top-height,width,height,stroke=0,fill=1)
def rule(x,y,width,color=line):
    rect(x,y,width,.65,color)
def para(copy,x,y,width,size=10.2,leading=None,font='Body',color=ink):
    style=ParagraphStyle('edition',fontName=font,fontSize=size,leading=leading or size*1.42,textColor=HexColor(color))
    obj=Paragraph(copy,style); sw,sh=obj.wrap(width,9999);obj.drawOn(doc,x,page_h-y-sh);return y+sh
def rich(node):
    result=escape(node.text or '')
    for c in node:
        text=rich(c)
        if c.tag=='a':text='<link href="'+escape(urljoin(PUBLIC,c.get('href')),quote=True)+'"><u>'+text+'</u></link>'
        if c.tag=='strong':text='<font name="Medium">'+text+'</font>'
        if c.tag=='br':text='<br/>'
        result+=text+escape(c.tail or '')
    return result
def image(src,x,y,ww,hh,center=(.5,.45)):
    with Image.open(ROOT/src) as im:
        crop=ImageOps.fit(im.convert('RGB'),(round(ww*2.25),round(hh*2.25)),centering=center)
        doc.drawImage(ImageReader(crop),x,page_h-y-hh,ww,hh)
def topic(text,x,y,width):return para(text,x,y,width,16,18,'Display')+5
def block(e,x,y,width):
    if e.tag=='div' and e.get('class')=='reading-pair':
        ends=[];gap=19;col=(width-gap)/2
        for i,child in enumerate(e):
            xx=x+i*(gap+col);z=topic(rich(child[0]),xx,y,col);ends.append(para(rich(child[1]),xx,z,col))
        return max(ends)+12
    if e.tag=='h3':return topic(rich(e),x,y,width)
    if e.tag=='dl':
        left=134
        for row in e:
            rule(x,y,width); y+=9
            a=para(rich(row[0]),x,y,left-10,10.4,14,'Medium')
            b=para(rich(row[1]),x+left,y,width-left)
            y=max(a,b)+9
        return y+4
    if e.tag=='ol':
        for row in e:
            rule(x,y,width);y+=10
            week=row[0].xpath('./strong')[0].text
            para('WEEK',x,y,52,8,9,'Medium',orange);para(week,x,y+10,52,25,26,'Display')
            yy=topic(rich(row[1][0]),x+63,y,width-63)
            y=para(rich(row[1][1]),x+63,yy,width-63)+11
        return y+2
    if e.tag=='figure':
        col=(width-10)/2
        for i,img in enumerate(e.xpath('.//img')):image(img.get('src'),x+i*(col+10),y,col,137)
        y+=144;ends=[]
        for i,s in enumerate(e.xpath('./figcaption/span')):ends.append(para(rich(s),x+i*(col+10),y,col,8.2,10.4))
        return max(ends)+17
    if e.get('class')=='bigfigs':
        rule(x,y,width,ink);y+=10
        for i,n in enumerate(e):
            xx=x+i*width/3;para(rich(n[0]),xx,y,width/3,31,32,'Display');para(rich(n[1]),xx,y+35,width/3,9)
        y+=55;rule(x,y,width,ink);return y+13
    if e.tag=='table':
        y=para(rich(e.xpath('caption')[0]),x,y,width,10,13,'Medium')+8
        starts=[0,190,269,345,421]; widths=[187,73,70,68,75]
        for id,row in enumerate(e.xpath('.//tr')):
            for i,cell in enumerate(row):para(rich(cell),x+starts[i],y,widths[i],9.5,12,'Medium' if id in (0,6) or i==0 else 'Body')
            y+=17;rule(x,y-3,width)
        return y+12
    if e.get('class')=='test-arms':
        col=width/2;hh=142
        for i,n in enumerate(e):
            xx=x+i*col;c=ink if i==0 else paper
            rect(xx,y,col,hh,'#e9e6dc' if i==0 else ink)
            para(rich(n[0]).upper(),xx+12,y+10,col-24,8,10,'Medium',orange if i==0 else accent)
            para(rich(n[1]),xx+12,y+30,col-24,19,22,'Display',c)
            para(rich(n[2][0]),xx+12,y+84,col-24,26,27,'Display',c)
            para(rich(n[2][1]),xx+12,y+118,col-24,8.5,10,'Body',c)
        return y+hh+22
    if e.get('class')=='decision-note':
        yy=topic(rich(e[0]),x+12,y,width-12);end=para(rich(e[1]),x+12,yy,width-12)
        rect(x,y,2,end-y,orange);return end+18
    if e.get('class')=='note':
        end=para(rich(e),x+12,y,width-12,9.2,12.5);rect(x,y,2,end-y,orange);return end+13
    if e.get('class')=='sources':return para(rich(e),x,y,width,8.4,11)+4
    raise ValueError((e.tag,e.get('class')))
root=html.fromstring((ROOT/'index.html').read_bytes())
for number,leaf in enumerate(root.xpath('//section[contains(@class,"leaf")]'),1):
    title=leaf.xpath('.//h1|.//h2')[0].text_content().strip()
    doc.bookmarkPage('leaf'+str(number));doc.addOutlineEntry('Advancement field guide' if number==1 else title,'leaf'+str(number),0)
    rect(0,0,page_w,page_h,ink if number==1 else paper)
    if number==1:
        rect(0,0,page_w,8,accent)
        para('JOCELYN MARTINEZ    /    HOPE COLLEGE PORTFOLIO',margin,33,w,8.5,11,'Medium',accent)
        rule(margin,56,w,accent)
        para('ROOM TO LEARN',margin,76,w,10,12,'Medium',accent)
        para('Advancement',margin-3,99,w,55,59,'Display',paper)
        para('field guide.',margin-2,160,w,60,64,'Italic',accent)
        image(leaf.xpath('.//img')[0].get('src'),margin,255,w,255,(.55,.4))
        para(rich(leaf.xpath('.//figcaption')[0]),margin,518,w,8.5,11,'Body',paper)
        para(rich(leaf.xpath('./div[@class="cover-caption"]/p')[0]),margin,551,338,17,22,'Display',paper)
        para('Independent portfolio edition<br/>Strategy, production and measurement',margin+362,554,w-362,9,13,'Body',paper)
    else:
        heading=leaf[0];y=para(rich(heading[0]).upper(),margin,33,w,8.5,11,'Medium',orange)+11
        y=para(rich(heading[1]),margin,y,w,31,35,'Display')+11
        y=para(rich(heading[2]),margin,y,w,15.5,19,'Display')+23
        for e in list(leaf)[1:-1]:y=block(e,margin,y,w)
        assert y<page_h-44,(number,y)
    fc=paper if number==1 else ink
    rule(margin,page_h-42,w,fc)
    para(rich(leaf[-1][0]).upper(),margin,page_h-33,w-45,8,10,'Medium',fc)
    para(f'{number:02}',page_w-margin-16,page_h-33,20,8,10,'Medium',fc)
    doc.showPage()
doc.save()
