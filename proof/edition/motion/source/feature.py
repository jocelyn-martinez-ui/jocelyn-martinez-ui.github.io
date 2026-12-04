"""Picture plates of The Turning Edge. Coordinates are in a 960 × 540 design space.

Call feature_frame(name, width, height, progress) at the output size. The caption,
sound and editorial timelines live separately. No intermediate movie is enlarged.
"""
from functools import lru_cache
from pathlib import Path
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

SOURCE = Path(__file__).resolve().parent
PROOF = SOURCE.parents[2]
ASSETS = {
    'acetate.jpg': PROOF / 'edition/image/assets/acetate-source.jpg',
    'issue-cover.webp': PROOF / 'edition/journal/pages/01.webp',
    'spread-material.webp': PROOF / 'edition/journal/spread-material.webp',
    'issue-still-life.webp': PROOF / 'assets/issue-still-life-1536.webp',
}
INK, BONE, RED, ACID = (25, 26, 23), (242, 238, 228), (255, 86, 53), (225, 241, 78)
TABLE = (197, 185, 168)
SIZES = {'open': 72, 'look': 96, 'crop': 120, 'register': 144,
         'space': 120, 'trim': 144, 'issue': 96, 'end': 72}
FONT_FILES = {'sans': ('NimbusSans-Regular.otf', 'LiberationSans-Regular.ttf'),
              'bold': ('NimbusSans-Bold.otf', 'LiberationSans-Bold.ttf'),
              'italic': ('P052-Italic.otf', 'LiberationSerif-Italic.ttf')}

@lru_cache(maxsize=8)
def plate(name):
    packed = SOURCE / 'plates' / name
    with Image.open(packed if packed.exists() else ASSETS[name]) as im:
        return im.convert('RGB')

@lru_cache(maxsize=60)
def font(family, size):
    roots = [Path(os.environ.get('PROOF_FONTS', '/usr/share/fonts/opentype/urw-base35')),
             Path('/usr/share/fonts/opentype/urw-base35'), Path('/usr/share/fonts/truetype/liberation'),
             Path('/usr/share/fonts/truetype/liberation2'), Path('/Library/Fonts'),
             Path.home()/'Library/Fonts', Path('C:/Windows/Fonts')]
    for name in FONT_FILES[family]:
        for root in roots:
            if (root/name).is_file():
                return ImageFont.truetype(str(root/name), size)
    raise FileNotFoundError('Install the URW Base 35 families or set PROOF_FONTS.')

def blend(a, b, t):
    return a + (b-a)*t

def mix_colour(a, b, t):
    return tuple(round(blend(x,y,t)) for x,y in zip(a,b))

def ease(frame, first, last):
    t = min(1., max(0., (frame-first)/(last-first)))
    return t*t*(3-2*t)

def crop_image(image, width, height, fx, fy, zoom):
    ratio = width / height
    crop_w = min(image.width, image.height * ratio) / zoom
    crop_h = crop_w / ratio
    left = min(image.width-crop_w, max(0., image.width*fx-crop_w/2))
    top = min(image.height-crop_h, max(0., image.height*fy-crop_h/2))
    return image.resize((width,height), Image.Resampling.BICUBIC,
                        box=(left,top,min(image.width,left+crop_w),min(image.height,top+crop_h)))

@lru_cache(maxsize=8)
def acetate(width,height,alternate=False):
    image = crop_image(plate('acetate.jpg'), width,height, .36 if alternate else .55,
                       .69 if alternate else .39, 1.85 if alternate else 1.23)
    if alternate:
        return ImageOps.colorize(ImageOps.grayscale(image), INK, BONE)
    return image

# These curves follow the PROOF print wordmark. A neutral stem is exactly
# three tenths of a cap height; the aperture can therefore become that stem.
P = ((0,0), (5.1,0), ('C',10.2,0,10.2,6.7,5.1,6.7), (3,6.7), (3,10), (0,10))
COUNTER = ((3,2.3), (4.9,2.3), ('C',6.8,2.3,6.8,4.45,4.9,4.45), (3,4.45))
LEG = ((4.1,6.35), (6.95,5.45), (10.1,10), (6.6,10))
F = ((0,0),(8,0),(8,2.5),(3,2.5),(3,4.1),(7.4,4.1),(7.4,6.55),(3,6.55),(3,10),(0,10))
ADVANCE = [0,9.4,19.9,30.25,41.15,50.6]
WORD = 'PROOF.'

def outline(contour, k):
    pts = []
    for p in contour:
        if p[0] == 'C':
            x,y = pts[-1]
            steps = 42
            for n in range(1,steps+1):
                t = n/steps; v=1-t
                pts.append((v**3*x + 3*v*v*t*p[1] + 3*v*t*t*p[3] + t**3*p[5],
                            v**3*y + 3*v*v*t*p[2] + 3*v*t*t*p[4] + t**3*p[6]))
        else:
            pts.append(p)
    return [(round(x*k),round(y*k)) for x,y in pts]

@lru_cache(maxsize=32)
def glyph(letter, pixels):
    # Only the small glyph box is supersampled. Antialiasing also survives
    # the sharp, almost edge-on dimensions of a plate meeting its impression.
    k = pixels / 10 * 2
    size=(math.ceil(10.2*k)+2, 2*pixels+2)
    im=Image.new('L',size);d=ImageDraw.Draw(im)
    if letter in 'PR':
        d.polygon(outline(P,k),fill=255);d.polygon(outline(COUNTER,k),fill=0)
        if letter=='R':d.polygon(outline(LEG,k),fill=255)
    elif letter=='O':
        d.ellipse((0,0,round(10*k),round(10*k)),fill=255)
        d.ellipse((round(2.84*k),round(2.3*k),round(7.16*k),round(7.7*k)),fill=0)
    elif letter=='F':d.polygon(outline(F,k),fill=255)
    else:
        d.rectangle((0,round(7.5*k),round(2.5*k),round(10*k)),fill=255)
    return im.resize(((size[0]+1)//2,(size[1]+1)//2),Image.Resampling.LANCZOS)

class Screen:
    def __init__(self,width,height,colour):
        self.w,self.h=width,height
        self.s=width/960
        self.im=Image.new('RGB',(width,height),colour)

    def xy(self,x,y):
        return round(x*self.s),round(y*self.h/540)

    def box(self,box):
        return (*self.xy(*box[:2]),*self.xy(*box[2:]))

    def px(self,n):
        return max(1,round(n*self.s))

    def polygon_mask(self,points):
        mask=Image.new('L',self.im.size)
        ImageDraw.Draw(mask).polygon([self.xy(*p) for p in points],fill=255)
        return mask

    def photo_mask(self,name,points):
        if name=='alternate':pic=acetate(self.w,self.h,True)
        else:pic=acetate(self.w,self.h)
        self.im.paste(pic,(0,0),self.polygon_mask(points))

    def text(self,x,y,value,size,fill=INK,family='sans',anchor='lt'):
        ImageDraw.Draw(self.im).text(self.xy(x,y),value,font=font(family,self.px(size)),fill=fill,anchor=anchor)

    def letter(self,ch,x,y,cap,fill,limit=None):
        xx,yy=self.xy(x,y); mask=glyph(ch,self.px(cap)); w,h=mask.size
        r = w if limit is None else min(w,max(0,round(limit*self.s)))
        if r<1:return
        if r<w:mask=mask.crop((0,0,r,h))
        if isinstance(fill,Image.Image):fill=fill.crop((xx,yy,xx+r,yy+h))
        self.im.paste(fill,(xx,yy,xx+r,yy+h),mask)

def aperture(c,frame):
    widen=ease(frame,20,63)
    xt=blend(243,144,widen);xb=blend(564,510,widen)
    c.photo_mask('colour',[(xt,0),(960,0),(960,540),(xb,540)])

def opening_text(c):
    c.text(37,32,'PROOF.',22,BONE,'bold')
    c.text(34,305,'A margin',71,BONE,'bold')
    c.text(66,384,'of error.',78,BONE,'italic')

def opening(c,f):
    aperture(c,f)
    opening_text(c)

def observation(c,f):
    # Both windows are portions of a photographic field fixed to the screen.
    # Its image cannot drift when the window changes aspect ratio.
    separate=ease(f,5,32); select=ease(f,37,78)
    c.im.paste(mix_colour(INK,BONE,separate),(0,0,c.w,c.h))
    if 0 < separate < 1 or (separate==1 and select<1):
        center=242-92*select
        half=164*separate*(1-select)
        if half>.3:
            c.photo_mask('alternate',[(center-half,91),(center+half,91),
                                      (center+half,467),(center-half,467)])
    st=[(144,0),(960,0),(960,540),(510,540)]
    pair=[(512,42),(853,42),(853,495),(512,495)]
    final=[(288,48),(414,48),(414,468),(288,468)]
    moving=[]
    for s,p,e in zip(st,pair,final):
        moving.append(tuple(blend(blend(x,y,separate),z,select) for x,y,z in zip(s,p,e)))
    c.photo_mask('colour',moving)
    if f<5:opening_text(c)
    if 21<=f<64:
        xx,yy=moving[0]
        ImageDraw.Draw(c.im).rectangle(c.box((xx,yy-8,xx+42,yy-3)),fill=ACID)

def photographic_letter(c,f):
    limit=126 + 300*ease(f,15,93)
    c.letter('R',288,48,420,acetate(c.w,c.h),limit)

def registration(c,f):
    if f>=98:
        c.im.paste(INK,(0,0,c.w,c.h))
        c.letter('R',288,48,420,BONE)
        return
    split=ease(f,0,23)
    travel=51*split-19*ease(f,40,51)-32*ease(f,70,98)
    c.letter('R',288+travel,48-travel*.25,420,RED)
    if split<1:
        source=acetate(c.w,c.h)
        if split:
            source=Image.blend(source,Image.new('RGB',source.size,INK),split)
        c.letter('R',288,48,420,source)
    else:c.letter('R',288,48,420,INK)

def word(c,x,y,cap,colour,dot=None,secondary_gap=0):
    for i,ch in enumerate(WORD):
        c.letter(ch,x+ADVANCE[i]*cap/10+(secondary_gap if i>=2 else 0),y,cap,
                 dot if ch=='.' and dot else colour)

def intervals(c,f):
    position=ease(f,4,39)
    size=blend(420,151,position)
    origin=(76,178)
    r_x=origin[0]+ADVANCE[1]*151/10
    c.letter('R',blend(288,r_x,position),blend(48,origin[1],position),size,BONE)
    reveal=ease(f,29,63)
    extra=52*(1-ease(f,64,94))
    if reveal:
        for i,ch in enumerate(WORD):
            if i==1:continue
            x=origin[0]+ADVANCE[i]*151/10+(extra if i>=2 else 0)
            c.letter(ch,x,origin[1],151,RED if ch=='.' else BONE,156*reveal)

def sized_asset(name,size):
    return plate(name).resize(size,Image.Resampling.LANCZOS)

@lru_cache(maxsize=6)
def spread_pages(size):
    source=plate('spread-material.webp')
    middle=source.width//2
    return (source.crop((0,0,middle,source.height)).resize(size,Image.Resampling.LANCZOS),
            source.crop((middle,0,source.width,source.height)).resize(size,Image.Resampling.LANCZOS),
            sized_asset('issue-cover.webp',size))

def page_warp(dest, source, quad, shade):
    # The four altered corners describe a single printed sheet. A projective
    # inverse map preserves the straight gutter and the foreshortened far edge.
    points=np.asarray(quad,dtype=np.float64)
    left,top=np.floor(points.min(axis=0)).astype(int)
    right,bottom=np.ceil(points.max(axis=0)).astype(int)
    w,h=right-left,bottom-top
    if w<2 or h<2:return
    points-=np.array((left,top))
    pairs=[]
    target=[(0,0),(source.width,0),(source.width,source.height),(0,source.height)]
    for (x,y),(u,v) in zip(points,target):
        pairs.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
    coeff=np.linalg.solve(np.array(pairs),np.asarray(target).ravel())
    im=source.transform((w,h),Image.Transform.PERSPECTIVE,tuple(coeff),Image.Resampling.BICUBIC)
    if shade<.999:im=im.point([round(x*shade) for x in range(256)]*3)
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).polygon([tuple(p) for p in points],fill=255)
    dest.paste(im,(left,top),mask)

@lru_cache(maxsize=5)
def tabletop(width,height):
    # A matte ground. The gradual falloff and shadow agree on a light from
    # upper left; the table stays fixed as the page rotates above it.
    xs=np.linspace(0,1,width)[None,:];ys=np.linspace(0,1,height)[:,None]
    lum=10.5*(.72-xs*.66-ys*.48)
    arr=np.clip(np.array(TABLE)+lum[:,:,None],0,255).astype('uint8')
    return Image.fromarray(arr)

def print_turn(c,f):
    s=c.s
    x,y=480,68
    ph=402;pw=ph*148/210
    w,h=c.xy(pw,ph)
    left,right,cover=spread_pages((w,h))
    # Type lands in the physical masthead before the cover starts turning.
    dive=ease(f,0,29)
    if dive<1:
        if dive>0:c.im=Image.blend(c.im,tabletop(c.w,c.h),dive)
        # Paper and type arrive by separate, measurable operations. Cover
        # reaches its exact inked size just before the hinge is released.
        if dive>.20:
            opacity=ease(f,7,26)
            paper=cover.copy()
            # Hide the printed word while the vector impression travels.
            if f<24:
                draw=ImageDraw.Draw(paper)
                draw.rectangle((round(w*.055),round(h*.104),round(w*.948),round(h*.228)),fill=cover.getpixel((round(w*.05),round(h*.104))))
            c.im.paste(paper,c.xy(x,y),Image.new('L',paper.size,round(255*opacity)))
        if f<25:
            target_x=x+pw*.073
            target_y=y+ph*.124
            target_cap=pw*.82/5.31
            word(c,blend(76,target_x,dive),blend(178,target_y,dive),blend(151,target_cap,dive),
                 mix_colour(BONE,INK,dive),mix_colour(RED,INK,dive))
        return

    c.im=tabletop(c.w,c.h).copy()
    phi=math.pi*ease(f,34,111)
    sin_phi,cos_phi=math.sin(phi),math.cos(phi)
    depth=1/(1-.14*sin_phi)
    outer_x=x+pw*cos_phi*depth
    lift=-15*sin_phi
    top_y=y+ph*(1-depth)/2+lift
    bot_y=top_y+ph*depth
    shadow=Image.new('L',c.im.size)
    sd=ImageDraw.Draw(shadow)
    back_left=x+min(0,outer_x-x)
    sd.rectangle(c.box((back_left+4,y+5,x+pw+5,y+ph+6)),fill=80)
    if sin_phi>.015:
        sd.polygon([c.xy(*p) for p in [(x,y+3),(outer_x+16*sin_phi,top_y+10*sin_phi),
                                          (outer_x+16*sin_phi,bot_y+10*sin_phi),(x,y+ph+4)]],
                   fill=round(65+52*sin_phi))
    shadow=shadow.filter(ImageFilter.GaussianBlur(max(1,3.4*s)))
    c.im.paste(INK,(0,0,c.w,c.h),shadow)
    c.im.paste(right,c.xy(x,y))
    if cos_phi>=.9999:c.im.paste(cover,c.xy(x,y))
    elif cos_phi<=-.9999:c.im.paste(left,c.xy(x-pw,y))
    elif abs(outer_x-x)<.6:
        ImageDraw.Draw(c.im).line([c.xy(x,top_y),c.xy(x,bot_y)],fill=BONE,width=c.px(1.4))
    else:
        if cos_phi>0:
            pts=[(x,y),(outer_x,top_y),(outer_x,bot_y),(x,y+ph)];face=cover
        else:
            pts=[(outer_x,top_y),(x,y),(x,y+ph),(outer_x,bot_y)];face=left
        page_warp(c.im,face,[c.xy(*p) for p in pts],1-.32*sin_phi)
    if cos_phi<-.99:
        ImageDraw.Draw(c.im).line((c.xy(x,y),c.xy(x,y+ph)),fill=(35,34,29),width=c.px(.7))

@lru_cache(maxsize=3)
def portrait(width,height):
    im=Image.new('RGB',(width,height),INK)
    p=plate('issue-still-life.webp')
    w=round(height*p.width/p.height)
    im.paste(p.resize((w,height),Image.Resampling.LANCZOS),((width-w)//2,0))
    return im

def publication(c,f):
    # An unbroken four-second full-height object portrait. Neutral side masks
    # preserve the entire published cover and the adjacent printed spread.
    c.im=portrait(c.w,c.h).copy()

def invitation(c,f):
    # The near-black spine of the previous composition becomes the type colour.
    settled=ease(f,2,20)
    word(c,38,155,165,INK)
    c.text(43,366,'Read Issue 01.',42,INK,'italic')
    if settled<1:
        extent=round((1-settled)*c.h)
        ImageDraw.Draw(c.im).rectangle((0,0,c.w,extent),fill=INK)

SCENES={'open':(INK,opening),'look':(INK,observation),'crop':(BONE,photographic_letter),
        'register':(BONE,registration),'space':(INK,intervals),'trim':(INK,print_turn),
        'issue':(INK,publication),'end':(RED,invitation)}

def feature_frame(scene,width,height,progress):
    background,draw=SCENES[scene]
    c=Screen(width,height,background)
    draw(c,min(SIZES[scene]-1,max(0,progress*(SIZES[scene]-1))))
    return c.im
