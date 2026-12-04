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

def prepare_inks():
    detail = ImageOps.grayscale(picture('studio'))
    ink = ImageOps.colorize(detail, '#11283b', '#f2e5c7', '#65737b')
    ink.save(ROOT/'images'/'studio-ink.jpg', quality=88, optimize=True, progressive=True)

class Board:
    def __init__(self, slug, name, channel, width, height, alt, ground=PAPER):
        self.slug, self.width, self.height = slug, width, height
        self.name, self.channel, self.alt = name, channel, alt
        self.raster = Image.new('RGB', (width,height), ground)
        self.pen = ImageDraw.Draw(self.raster)
        self.parts, self.clips = [], []
        self.bounds = []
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
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" aria-labelledby="title desc"><title id="title">{escape(self.name)}</title><desc id="desc">{escape(self.alt)}</desc><defs><style>{fallback}</style>{"".join(self.clips)}</defs>\n'+'\n'.join(self.parts)+'\n</svg>'
        (ROOT/'art'/f'{self.slug}.svg').write_text(svg,encoding='utf-8')
        self.raster.save(ROOT/'exports'/f'{self.slug}.jpg',quality=89,subsampling=0,optimize=True,progressive=True)

def strap(b,index,side,fg=INK):
    b.words(61,76,'ROOM TO LEARN',27,MEDIUM,fg)
    b.words(1018,76,side,22,SANS,fg,'end')
    b.line(61,103,1019,fg)

def cover():
    b=Board('pull-01','The second pull','Instagram carousel · cover',1080,1350,
            'A printmaker draws a brayer across a carved block. A paper panel reads “The second pull. One more chance to learn from the first.”')
    b.rect(0,0,1080,103,INK); b.mark(59,35,1.1)
    b.words(130,69,'ROOM TO LEARN',27,MEDIUM,PAPER)
    b.words(1020,69,'SCHOLARSHIP FIELD NOTES',22,MEDIUM,PAPER,'end')
    b.photo(0,103,1080,660,focus=(.62,.52))
    b.words(61,934,'The second',148)
    b.words(55,1100,'pull.',174,ITALIC)
    b.line(61,1163,1018)
    b.words(61,1228,'One more chance to learn from the first.',37,SANS)
    b.words(61,1311,'AN ANNUAL GIVING EDITION',20,MEDIUM)
    b.words(1018,1311,'01 / 04',21,SANS,INK,'end')
    return b

def roller():
    b=Board('pull-02','Ink meets paper','Instagram carousel · detail',1080,1350,
            'A blue-toned close view of the roller and carved leaf. The title reads “Ink meets paper.”',INK)
    b.photo(0,0,1080,792,'studio-ink',(.47,.75),1.84)
    b.rect(56,58,186,56,PAPER); b.words(75,96,'STUDIO DETAIL',18,MEDIUM)
    b.words(56,940,'Ink meets',121,DISPLAY,PAPER)
    b.words(56,1073,'paper.',142,ITALIC,PAPER)
    b.line(58,1124,1020,ORANGE,3)
    b.words(60,1193,'A light pass leaves the grooves untouched.',35,SANS,PAPER)
    b.words(60,1245,'A heavier hand changes the image.',35,SANS,PAPER)
    b.words(60,1310,'SCHOLARSHIP FIELD NOTES',20,MEDIUM,PAPER)
    b.words(1018,1310,'02 / 04',21,SANS,PAPER,'end')
    return b

def rework():
    b=Board('pull-03','Look again','Instagram carousel · observation',1080,1350,
            'Look again. Three tightly cropped details show the rack, the block and the hand. A line of copy describes the next impression.',ORANGE)
    strap(b,3,'THE WORKBENCH')
    b.words(54,373,'Look',185)
    b.words(50,565,'again.',200,ITALIC)
    b.words(64,670,'An uneven edge can teach you where',42,SANS)
    b.words(64,727,'to press on the next impression.',42,SANS)
    for x,focus,cap in [(63,(.36,.33),'The rack'),(388,(.27,.75),'The cut'),(713,(.57,.81),'The hand')]:
        b.photo(x,845,306,295,'studio',focus,2.78)
        b.words(x,1186,cap,28,SANS)
    b.line(63,1253,1019)
    b.words(63,1311,'ROOM TO LEARN',20,MEDIUM)
    b.words(1018,1311,'03 / 04',21,SANS,INK,'end')
    return b

def final():
    b=Board('pull-04','Make room for practice','Instagram carousel · appeal',1080,1350,
            'Navy scholarship appeal with a strip of the workbench and the words “Make room for practice.”',INK)
    strap(b,4,'THE HOPE FUND',PAPER)
    b.words(56,329,'Make room',131,DISPLAY,PAPER)
    b.words(56,478,'for practice.',132,ITALIC,PAPER)
    b.photo(0,555,1080,397,focus=(.51,.77),zoom=1.27)
    b.words(64,1057,'Annual gifts to the Hope Fund',46,SANS,PAPER)
    b.words(64,1123,'support student scholarships.',46,SANS,PAPER)
    b.line(64,1193,1018,ORANGE)
    b.words(64,1277,'Explore scholarship giving',35,MEDIUM,PAPER)
    b.words(1018,1307,'04 / 04',21,SANS,PAPER,'end')
    return b

def feed():
    b=Board('feed','At the workbench','Instagram feed',1080,1080,
            'A square printmaking poster pairs a brayer detail with “Room for a second try.”',PAPER)
    b.photo(0,0,1080,599,focus=(.55,.7),zoom=1.08)
    b.words(55,673,'ROOM TO LEARN',24,MEDIUM)
    b.words(1023,673,'THE HOPE FUND',22,SANS,INK,'end')
    b.words(53,841,'Room for a',125)
    b.words(51,981,'second try.',135,ITALIC)
    b.line(56,1029,1024,INK)
    return b

def stories():
    for slug,num,suffix in [('countdown-3','Three','days'),('countdown-1','One','day')]:
        b=Board(slug,num+' '+suffix+' to Giving Day','Instagram Stories',1080,1920,
                f'{num} {suffix} until Giving Day. A vertical printmaker portrait sits between two navy panels.',INK)
        b.words(78,296,'ROOM TO LEARN',26,MEDIUM,PAPER)
        b.words(1004,296,'GIVING DAY',26,MEDIUM,PAPER,'end')
        b.line(77,329,1004,ORANGE)
        b.words(65,537,num,164,DISPLAY,PAPER)
        b.words(66,707,suffix+'.',170,ITALIC,PAPER)
        b.photo(76,790,928,591,focus=(.57,.54))
        b.words(79,1481,'Until Giving Day',53,DISPLAY,PAPER)
        b.words(79,1565,'Explore the scholarship appeal.',38,SANS,PAPER)
        b.line(78,1637,1002,ORANGE)
    b=Board('story-thanks','A note after Giving Day','Instagram Stories · stewardship',1080,1920,
            'A dark photographic detail frames the words “For the next impression, thank you.”',PAPER)
    b.words(79,302,'STEWARDSHIP LETTER',29,MEDIUM)
    b.line(77,340,1001)
    b.photo(0,411,1080,602,'studio-ink',(.48,.76),1.72)
    b.words(71,1151,'For the next',106)
    b.words(69,1271,'impression,',110)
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
    b=Board('field-notes','Field Notes from the studio','Facebook · event registration',1200,628,
            'A cropped impression at left meets a paper letterpress-style invitation to Field Notes, a proposed community event.')
    b.photo(0,0,502,628,'studio-ink',(.35,.73),1.53)
    b.words(554,70,'ROOM TO LEARN  /  COMMUNITY',18,MEDIUM)
    b.line(554,97,1155)
    b.words(549,254,'Field Notes',92)
    b.words(550,337,'from the studio.',66,ITALIC)
    b.words(554,424,'A gathering about learning,',31,SANS)
    b.words(554,468,'practice and scholarships.',31,SANS)
    b.rect(554,518,440,64,INK);b.words(579,562,'Explore event registration',27,MEDIUM,PAPER)
    b=Board('web-hero','Room for a second try','Website hero',1600,690,
            'An ink-blue title panel joins an uninterrupted studio photograph at the face and brayer.',INK)
    b.photo(749,0,851,690,focus=(.62,.5))
    b.words(60,82,'ROOM TO LEARN',24,MEDIUM,PAPER)
    b.line(60,111,688,ORANGE)
    b.words(51,302,'Room for',124,DISPLAY,PAPER)
    b.words(50,440,'a second try.',114,ITALIC,PAPER)
    b.words(64,557,'A scholarship appeal from the workbench.',27,SANS,PAPER)
    b.words(63,640,'EXPLORE THE HOPE FUND',19,MEDIUM,PAPER)
    b=Board('sign','A little more room to learn','Digital signage',1920,1080,
            'A Giving Day sign pairs oversized blue lettering on cream with a close crop of the printmaker.')
    b.photo(1075,0,845,1080,focus=(.58,.51))
    b.words(84,123,'ROOM TO LEARN',35,MEDIUM)
    b.words(989,123,'GIVING DAY',29,MEDIUM,INK,'end')
    b.line(83,161,989)
    b.words(70,413,'A little',186)
    b.words(70,622,'more room',169)
    b.words(68,816,'to learn.',166,ITALIC)
    b.rect(0,911,1075,169,ORANGE)
    b.words(81,1014,'The Hope Fund supports student scholarships.',38,MEDIUM)

def ads():
    b=Board('display-300x250','Make room for a second try','Display ad',300,250,
            'A brayer detail sits above a short scholarship headline, with a single “Explore giving” action.')
    b.photo(0,0,300,100,'studio',(.44,.75),1.62)
    b.words(14,123,'ROOM TO LEARN',12,MEDIUM)
    b.words(13,164,'A second try.',37,ITALIC)
    b.words(14,193,'An appeal for scholarships.',16,SANS)
    b.rect(13,210,140,29,INK);b.words(22,230,'Explore giving',15,MEDIUM,PAPER)
    b=Board('leaderboard-728x90','Make room for practice','Leaderboard',728,90,
            'Worktable detail, “Room for practice.” and an “Explore giving” call to action form a horizontal ad.',INK)
    b.photo(0,0,151,90,'studio-ink',(.46,.76),1.6)
    b.words(169,23,'ROOM TO LEARN',11,MEDIUM,PAPER)
    b.words(166,65,'Room for practice.',38,ITALIC,PAPER)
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
    d.text((1543,727),'SOCIAL CAMPAIGN  ·  FIRST THREE IMPRESSIONS',font=font(SANS,15),fill=INK,anchor='rs')
    sheet.save(ROOT/'previews'/'press-sequence.webp',quality=85,method=6)
    for slug,limit in [('alumni',850),('field-notes',850),('sign',1050),('countdown-3',600)]:
        p=next(b for b in BOARDS if b.slug==slug).raster.copy();p.thumbnail((limit,limit*2),LANCZOS);p.save(ROOT/'previews'/f'{slug}.webp',method=6,quality=83)

def main():
    for d in ('art','exports','previews','images'): (ROOT/d).mkdir(exist_ok=True)
    prepare_inks();cover();roller();rework();final();feed();stories();landscapes();ads()
    for b in BOARDS: b.save()
    previews()
    records=[dict(slug=b.slug,title=b.name,channel=b.channel,width=b.width,height=b.height,alt=b.alt) for b in BOARDS]
    (ROOT/'source'/'editions.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (ROOT/'asset-list.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)

if __name__=='__main__': main()
