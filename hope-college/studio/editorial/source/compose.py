"""Rebuild the campaign's RGB boards and matching editable, linked SVGs.
Run with Python 3.10+, Pillow and numpy. The supplied fonts and art travel with the kit.
"""
from functools import lru_cache
from html import escape
from pathlib import Path
import csv
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
INK = '#002244'
PAPER = '#F7F3E8'
ORANGE = '#F46A1F'
CHAR = '#192C35'
MOSS = '#645F53'
LIGHT = '#FFFFFF'
SANS = ('DMSans-Regular.ttf', 'DM Sans', 'normal', 'normal')
MEDIUM = ('DMSans-Medium.ttf', 'DM Sans', 'normal', '500')
DISPLAY = ('BodoniModa-Regular.ttf', 'Bodoni Moda', 'normal', 'normal')
ITALIC = ('BodoniModa-Italic.ttf', 'Bodoni Moda', 'italic', 'normal')
LANCZOS = Image.Resampling.LANCZOS
BOARDS = []

@lru_cache(maxsize=300)
def font(style, size):
    return ImageFont.truetype(str(ROOT/'fonts'/style[0]), size)

@lru_cache(maxsize=12)
def picture(name):
    return Image.open(ROOT/'images'/f'{name}.jpg').convert('RGB')

class Board:
    def __init__(self, slug, name, channel, width, height, alt, ground=PAPER):
        self.slug, self.width, self.height = slug, width, height
        self.name, self.channel, self.alt = name, channel, alt
        self.raster = Image.new('RGB', (width,height), ground)
        self.pen = ImageDraw.Draw(self.raster)
        self.parts, self.clips = [], []
        self.bounds = []
        self.credits = set()
        self.rect(0,0,width,height,ground)
        BOARDS.append(self)

    def rect(self, x,y,w,h, color):
        self.pen.rectangle((x,y,x+w-1,y+h-1),fill=color)
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def words(self, x, baseline, s, size, style=DISPLAY, color=INK, anchor='start'):
        f = font(style, size)
        a = {'start':'ls','middle':'ms','end':'rs'}[anchor]
        self.pen.text((x,baseline),s,font=f,fill=color,anchor=a)
        bounds = self.pen.textbbox((x,baseline),s,font=f,anchor=a)
        if min(bounds[0],bounds[1]) < -1 or bounds[2] > self.width+1 or bounds[3] > self.height+1:
            raise ValueError((self.slug,s,bounds))
        self.bounds.append([s,*bounds])
        self.parts.append(f'<text x="{x}" y="{baseline}" font-family="{style[1]}" font-style="{style[2]}" font-weight="{style[3]}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    def line(self,x1,y,x2, color=INK, height=2):
        self.rect(x1,y,x2-x1,height,color)

    def photo(self, x,y,w,h, name='studio', focus=(.5,.5), zoom=1):
        """Focus specifies the normalized image point placed at the middle of the frame."""
        if name == 'studio':
            self.credits.add('Anna Atkins, Ferns. Specimen of Cyanotype, 1840s. National Gallery of Art, R. K. Mellon Family Foundation, 2007.15.1. Public domain. https://www.nga.gov/artworks/136477-ferns-specimen-cyanotype')
        else:
            record = {'graves':'Graves_Hall_at_Hope_College', 'dimnent':'Dimnent_Memorial_Chapel', 'van-vleck':'Van_Vleck_Hall_at_Hope_College'}[name]
            self.credits.add('Photo: MSwierenga, May 2023. Campaign crop. https://commons.wikimedia.org/wiki/File:'+record+'.jpg · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/')
        im=picture(name); sw,sh=im.size
        scale=max(w/sw,h/sh)*zoom
        cw,ch=w/scale,h/scale
        sx=min(max(focus[0]*sw-cw/2,0),sw-cw)
        sy=min(max(focus[1]*sh-ch/2,0),sh-ch)
        section=im.transform((w,h),Image.Transform.EXTENT,(sx,sy,sx+cw,sy+ch),Image.Resampling.BICUBIC)
        self.raster.paste(section,(x,y))
        key=f'clip-{len(self.clips)}'
        self.clips.append(f'<clipPath id="{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
        self.parts.append(f'<g clip-path="url(#{key})"><image x="{x-sx*scale:.3f}" y="{y-sy*scale:.3f}" width="{sw*scale:.3f}" height="{sh*scale:.3f}" preserveAspectRatio="none" xlink:href="../images/{name}.jpg"/></g>')

    def mark(self,x,y,s=1,color=ORANGE):
        # The two-lobed open-folio mark follows the original Room to Learn wordmark.
        path='M0 4 Q11 1 20 8 L20 28 Q10 21 0 24Z M24 8 Q33 1 44 4 L44 24 Q34 21 24 28Z'
        self.parts.append(f'<path d="{path}" transform="translate({x} {y}) scale({s})" fill="{color}"/>')
        for points in [[(0,4),(5,3),(10,3),(15,5),(20,8),(20,28),(15,25),(10,23),(5,23),(0,24)],[(24,8),(29,5),(34,3),(39,3),(44,4),(44,24),(39,23),(34,23),(29,25),(24,28)]]:
            self.pen.polygon([(x+a*s,y+b*s) for a,b in points],fill=color)

    def save(self):
        fallback = '@font-face{font-family:"Bodoni Moda";src:url("../fonts/BodoniModa-Regular.ttf")}@font-face{font-family:"Bodoni Moda";font-style:italic;src:url("../fonts/BodoniModa-Italic.ttf")}@font-face{font-family:"DM Sans";src:url("../fonts/DMSans-Regular.ttf")}@font-face{font-family:"DM Sans";font-weight:500;src:url("../fonts/DMSans-Medium.ttf")}'
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" aria-labelledby="title desc"><title id="title">{escape(self.name)}</title><desc id="desc">{escape(self.alt)} {escape(' '.join(sorted(self.credits)))}</desc><defs><style>{fallback}</style>{"".join(self.clips)}</defs>\n'+'\n'.join(self.parts)+'\n</svg>'
        (ROOT/'art'/f'{self.slug}.svg').write_text(svg,encoding='utf-8')
        metadata = Image.Exif()
        metadata[270] = self.alt
        metadata[33432] = ' '.join(sorted(self.credits)).replace('·',' / ')
        self.raster.save(ROOT/'exports'/f'{self.slug}.jpg',quality=89,exif=metadata,subsampling=0,optimize=True,progressive=True)

def strap(b,index,side,fg=INK):
    b.words(61,76,'ROOM TO LEARN',27,MEDIUM,fg)
    b.words(1018,76,side,22,SANS,fg,'end')
    b.line(61,103,1019,fg)

def cover():
    b = Board('pull-01','A closer look','Instagram carousel · cover',1080,1350,
              'Pale fern silhouettes on blue paper above the title A closer look. Detail from Anna Atkins’s cyanotype.')
    b.words(60,65,'ROOM TO LEARN',27,MEDIUM)
    b.words(1018,65,'SCHOLARSHIP FIELD NOTES',22,MEDIUM,INK,'end')
    b.line(60,88,1018)
    b.photo(60,121,958,619,focus=(.51,.37))
    b.words(60,782,'ANNA ATKINS   /   CYANOTYPE, 1840s   /   DETAIL',20,MEDIUM)
    b.words(54,960,'A closer',154)
    b.words(51,1125,'look.',174,ITALIC)
    b.line(60,1172,1018)
    b.words(60,1242,'What can one fern teach us to see?',38,SANS)
    b.words(60,1311,'ART AND NATURAL HISTORY',20,MEDIUM)
    b.words(1018,1311,'01 / 04',21,SANS,INK,'end')

def roller():
    b = Board('pull-02','Held to the light','Instagram carousel · collection plate',1080,1350,
              'The full cyanotype by Anna Atkins on a navy mount, including the handwritten labels at its foot.',INK)
    b.words(60,74,'THE COLLECTION PLATE',24,MEDIUM,PAPER)
    b.words(1018,74,'02 / 04',21,SANS,PAPER,'end')
    b.line(60,99,1018,PAPER)
    b.rect(248,147,584,743,PAPER)
    b.photo(256,155,568,727,focus=(.5,.5))
    b.words(58,997,'Held to the',101,DISPLAY,PAPER)
    b.words(56,1120,'light.',126,ITALIC,PAPER)
    b.line(60,1170,1018,ORANGE,3)
    b.words(60,1230,'Anna Atkins, Ferns. Specimen of Cyanotype, 1840s.',32,SANS,PAPER)
    b.words(60,1300,'NATIONAL GALLERY OF ART   /   2007.15.1',20,MEDIUM,PAPER)

def rework():
    b=Board('pull-03','Look again','Instagram carousel · observation',1080,1350,
            'Three details from the cyanotype isolate a branching stem, a cluster of leaflets and the handwritten label.')
    strap(b,3,'A FIELD GUIDE')
    b.words(54,348,'Look',185)
    b.words(50,540,'again.',200,ITALIC)
    b.words(64,652,'Follow a stem. Count the leaflets.',41,SANS)
    b.words(64,713,'Find the name written in the margin.',41,SANS)
    for x,focus,cap,zoom in [(63,(.47,.74),'The stem',3.1),(388,(.72,.34),'The leaflets',2.8),(713,(.90,.95),'The label',3.4)]:
        b.photo(x,832,306,300,'studio',focus,zoom)
        b.words(x,1180,cap,29,ITALIC)
    b.line(63,1253,1019)
    b.words(63,1311,'ANNA ATKINS   /   FERN STUDIES',20,MEDIUM)
    b.words(1018,1311,'03 / 04',21,SANS,INK,'end')

def final():
    b=Board('pull-04','Make room for curiosity','Instagram carousel · appeal',1080,1350,
            'Navy scholarship appeal above the entrance to Graves Hall in Holland. The title reads “Make room for curiosity.”',INK)
    strap(b,4,'THE HOPE FUND',PAPER)
    b.words(56,329,'Make room',131,DISPLAY,PAPER)
    b.words(56,478,'for curiosity.',119,ITALIC,PAPER)
    b.photo(0,555,1080,397,'graves',(.53,.47))
    b.words(64,1057,'Annual gifts to the Hope Fund',46,SANS,PAPER)
    b.words(64,1123,'support student scholarships.',46,SANS,PAPER)
    b.line(64,1193,1018,ORANGE)
    b.words(64,1277,'Explore scholarship giving',35,MEDIUM,PAPER)
    b.words(1018,1307,'04 / 04',21,SANS,PAPER,'end')
    return b

def feed():
    b=Board('feed','A second look','Instagram feed',1080,1080,
            'A square botanical detail pairs pale fern leaflets with the invitation “Room for a second look.”',PAPER)
    b.photo(0,0,1080,599,focus=(.55,.7),zoom=1.08)
    b.words(55,673,'ROOM TO LEARN',24,MEDIUM)
    b.words(1023,673,'THE HOPE FUND',22,SANS,INK,'end')
    b.words(53,841,'Room for a',125)
    b.words(51,981,'second look.',125,ITALIC)
    b.line(56,1029,1024,INK)
    return b

def stories():
    for slug,num,suffix in [('countdown-3','Three','days'),('countdown-1','One','day')]:
        b=Board(slug,num+' '+suffix+' to Giving Day','Instagram Stories',1080,1920,
                f'{num} {suffix} until Giving Day. A photograph of Hope College sits between two navy panels.',INK)
        b.words(78,296,'ROOM TO LEARN',26,MEDIUM,PAPER)
        b.words(1004,296,'GIVING DAY',26,MEDIUM,PAPER,'end')
        b.line(77,329,1004,ORANGE)
        b.words(65,537,num,164,DISPLAY,PAPER)
        b.words(66,707,suffix+'.',170,ITALIC,PAPER)
        b.photo(76,790,928,591,'van-vleck' if slug=='countdown-3' else 'dimnent',(.5,.46))
        b.words(79,1481,'Until Giving Day',53,DISPLAY,PAPER)
        b.words(79,1565,'Explore the scholarship appeal.',38,SANS,PAPER)
        b.line(78,1637,1002,ORANGE)
    b=Board('story-thanks','A note after Giving Day','Instagram Stories · stewardship',1080,1920,
            'A delicate fern silhouette introduces the donor thank-you.',PAPER)
    b.words(79,302,'STEWARDSHIP LETTER',29,MEDIUM)
    b.line(77,340,1001)
    b.photo(0,411,1080,602,'studio',(.55,.66),1.25)
    b.words(71,1151,'For the gift',106)
    b.words(69,1271,'of curiosity,',110)
    b.words(65,1434,'thank you.',134,ITALIC)
    b.line(78,1509,1002)
    b.words(79,1586,'ROOM TO LEARN',28,MEDIUM)

def landscapes():
    b=Board('alumni','Which room takes you back?','LinkedIn',1200,628,
            'A cropped, warm photograph of Graves Hall accompanies a question for alumni. “Which room takes you back?”')
    b.photo(570,0,630,628,'graves',(.56,.45))
    b.words(43,65,'ROOM TO LEARN  /  ALUMNI',19,MEDIUM)
    b.line(43,91,531)
    b.words(42,226,'Which room',76)
    b.words(42,315,'takes you',85)
    b.words(39,429,'back?',107,ITALIC)
    b.words(43,559,'Revisit a place at Hope.',26,SANS)
    b=Board('field-notes','Field Notes from campus','Facebook · event registration',1200,628,
            'A fern specimen at left introduces Field Notes, a proposed campus gathering.')
    b.photo(0,0,502,628,'studio',(.34,.48),1.18)
    b.words(554,70,'ROOM TO LEARN  /  COMMUNITY',18,MEDIUM)
    b.line(554,97,1155)
    b.words(549,254,'Field Notes',92)
    b.words(550,337,'from campus.',66,ITALIC)
    b.words(554,424,'A gathering about learning,',31,SANS)
    b.words(554,468,'art and scholarships.',31,SANS)
    b.rect(554,518,440,64,INK);b.words(579,562,'Explore event registration',27,MEDIUM,PAPER)
    b=Board('web-hero','Room for a closer look','Website hero',1600,690,
            'An ink-blue scholarship panel faces a tall crop of fern silhouettes.',INK)
    b.photo(749,0,851,690,focus=(.62,.5))
    b.words(60,82,'ROOM TO LEARN',24,MEDIUM,PAPER)
    b.line(60,111,688,ORANGE)
    b.words(51,302,'Room for',124,DISPLAY,PAPER)
    b.words(50,440,'a closer look.',101,ITALIC,PAPER)
    b.words(64,557,'A scholarship appeal from Holland, Michigan.',27,SANS,PAPER)
    b.words(63,640,'EXPLORE THE HOPE FUND',19,MEDIUM,PAPER)
    b=Board('sign','A little more room to learn','Digital signage',1920,1080,
            'A Giving Day sign pairs oversized blue lettering on cream with Dimnent Memorial Chapel.')
    b.photo(1075,0,845,1080,'dimnent',(.4,.43))
    b.words(84,123,'ROOM TO LEARN',35,MEDIUM)
    b.words(989,123,'GIVING DAY',29,MEDIUM,INK,'end')
    b.line(83,161,989)
    b.words(70,413,'A little',186)
    b.words(70,622,'more room',169)
    b.words(68,816,'to learn.',166,ITALIC)
    b.rect(0,911,1075,169,ORANGE)
    b.words(81,1014,'The Hope Fund supports student scholarships.',38,MEDIUM)

def ads():
    b=Board('display-300x250','Make room for a closer look','Display ad',300,250,
            'A cyanotype detail sits above a scholarship headline and an Explore giving action.')
    b.photo(0,0,300,100,'studio',(.44,.75),1.62)
    b.words(14,123,'ROOM TO LEARN',12,MEDIUM)
    b.words(13,164,'A closer look.',35,ITALIC)
    b.words(14,193,'An appeal for scholarships.',16,SANS)
    b.rect(13,210,140,29,INK);b.words(22,230,'Explore giving',15,MEDIUM,PAPER)
    b=Board('leaderboard-728x90','Make room for curiosity','Leaderboard',728,90,
            'Fern detail, “Room for curiosity.” and an “Explore giving” call to action form a horizontal ad.',INK)
    b.photo(0,0,151,90,'studio',(.36,.37),1.45)
    b.words(169,23,'ROOM TO LEARN',11,MEDIUM,PAPER)
    b.words(166,65,'Room for curiosity.',37,ITALIC,PAPER)
    b.rect(543,22,166,46,ORANGE);b.words(626,51,'Explore giving',16,MEDIUM,INK,'middle')
    b=Board('mobile-320x50','Explore scholarships','Mobile banner',320,50,
            'A narrow orange banner reads “Room to Learn. Explore giving.”',ORANGE)
    b.words(11,31,'Room to Learn.',25)
    b.line(198,8,199,INK,34)
    b.words(207,31,'Explore giving',15,MEDIUM)

def previews():
    cover=BOARDS[0].raster.copy();cover.thumbnail((860,1075));cover.save(ROOT/'previews'/'studio-cover.webp',quality=85,method=6)
    # Three true, independently rendered social boards mounted as a continuous print proof.
    sheet=Image.new('RGB',(1584,760),'#d9d4c8')
    for index,xy in [(0,(39,50)),(1,(548,50)),(2,(1057,50))]:
        pic=BOARDS[index].raster.copy();pic.thumbnail((487,609),LANCZOS)
        sheet.paste(pic,xy)
    d=ImageDraw.Draw(sheet)
    d.line((39,698,1543,698),fill='#898c83',width=1)
    d.text((39,727),'ROOM TO LEARN  /  SCHOLARSHIP FIELD NOTES',font=font(MEDIUM,15),fill=INK,anchor='ls')
    d.text((1543,727),'SOCIAL CAMPAIGN  ·  FIRST THREE PLATES',font=font(SANS,15),fill=INK,anchor='rs')
    sheet.save(ROOT/'previews'/'press-sequence.webp',quality=85,method=6)
    for slug,limit in [('alumni',850),('field-notes',850),('sign',1050),('countdown-3',600)]:
        p=next(b for b in BOARDS if b.slug==slug).raster.copy();p.thumbnail((limit,limit*2),LANCZOS);p.save(ROOT/'previews'/f'{slug}.webp',method=6,quality=83)

def main():
    for d in ('art','exports','previews','images'): (ROOT/d).mkdir(exist_ok=True)
    cover();roller();rework();final();feed();stories();landscapes();ads()
    for b in BOARDS: b.save()
    previews()
    records=[dict(slug=b.slug,title=b.name,channel=b.channel,width=b.width,height=b.height,alt=b.alt) for b in BOARDS]
    (ROOT/'source'/'editions.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (ROOT/'asset-list.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)

if __name__=='__main__': main()
