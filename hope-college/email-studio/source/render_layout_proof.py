"""Compose art-directed excerpts from the same copy and plates as three email templates."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from render_proofs import ROOT, compose
from editorial import HERO, PHOTOS
items={m['slug']:m for m in json.loads((ROOT/'source/messages.json').read_text())}
navy='#002244'; paper='#faf8f1'; orange='#ffa36c'

def font(size,family='Sans',style='Regular'):
    return ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{family}-{style}.ttf',size*2)

def layout(slug,w):
    msg=items[slug]; im=Image.new('RGB',(w*2,1800),'white'); d=ImageDraw.Draw(im)
    def rect(x,y,xx,yy,color):
        d.rectangle((x*2,y*2,xx*2,yy*2),fill=color)
    def words(txt,x,y,measure,size,fam='Sans',style='Regular',color=navy,lead=None):
        face=font(size,fam,style);line='';step=lead or int(size*1.35)
        for word in txt.split()+[None]:
            candidate=(line+' '+word).strip() if word else ''
            if not word or (line and d.textlength(candidate,font=face)>measure*2):
                d.text((x*2,y*2),line,font=face,fill=color,anchor='lt');y+=step;line=word or ''
            else:line=candidate
        return y
    def pic(x,y,ww,hh,key):
        source=ROOT/'assets'/(key+'.'+PHOTOS[key][0]);p=ImageOps.fit(Image.open(source).convert('RGB'),(ww*2,hh*2))
        im.paste(p,(x*2,y*2))
    rect(0,0,w,56,paper)
    words('Room to Learn.',22,17,w*.64,23,'Serif')
    words('HOPE COLLEGE',w-100,16,100,10,style='Bold')
    words('Portfolio edition',w-100,30,100,10)
    if slug=='launch':
        y=56;rect(0,y,w,393,navy);pic(349,y,251,337,HERO[slug])
        words(msg['kicker'].upper(),27,91,300,12,style='Bold',color=paper)
        y=words(msg['head'],27,129,307,50,'Serif',color=paper,lead=49)
        y=words(msg['emphasis'],27,y,307,50,'Serif','Italic',orange,51)
        words(msg['dek'],28,y+12,279,18,'Serif',color=paper,lead=24);y=421
    elif slug=='alumni':
        rect(0,56,w,265,navy)
        words(msg['kicker'].upper(),21,81,w-42,12,style='Bold',color=orange)
        words(msg['head'],20,108,w-42,40,'Serif',color=paper)
        words(msg['emphasis'],21,147,w-42,40,'Serif','Italic',paper)
        words(msg['dek'],21,198,w-42,16,'Serif',color=paper,lead=19)
        pic(0,265,w,159,HERO[slug]);y=451
    else:
        rect(0,56,w,262,paper)
        d.text((w,91*2),msg['head'],font=font(48,'Serif'),anchor='mt',fill=navy)
        d.text((w,140*2),msg['emphasis'],font=font(48,'Serif','Italic'),anchor='mt',fill='#954320')
        d.text((w,211*2),msg['dek'],font=font(15,'Serif'),anchor='mt',fill=navy)
        pic(0,262,w,179,HERO[slug]);y=468
    margin=28 if w==600 else 21
    y=words('Dear Robin,',margin,y,w-2*margin,21,'Serif')+8
    for par in msg['body']:y=words(par,margin,y,w-2*margin,17,color='#203442',lead=25)+13
    label=msg['cta']; ww=min(w-2*margin,round(d.textlength(label,font=font(15,style='Bold'))/2)+36)
    rect(margin,y,margin+ww,y+44,navy);words(label,margin+17,y+13,ww,15,style='Bold',color='white')
    return im

if __name__=='__main__':
    (ROOT/'proofs').mkdir(exist_ok=True)
    slots=[('launch',600),('alumni',375),('thank-you',375)]
    compose({slot:layout(*slot) for slot in slots},'layout excerpt')
