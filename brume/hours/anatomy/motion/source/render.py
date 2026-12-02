"""Rebuild both silent BRUME film edits from the original mark, locally held
campaign fonts and photographic plates. Requires Pillow with WOFF2 support,
NumPy and FFmpeg. Run from any directory; see motion/README.md for switches.
"""
import argparse
from functools import lru_cache
import math
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

MOTION = Path(__file__).resolve().parents[1]
BRUME = MOTION.parents[2]
EXPORTS = MOTION / "exports"
SOCIAL = BRUME / "hours/social/exports"
FONTS = BRUME.parent / "assets/fonts"
FPS = 24
PAPER = (245,242,233)
INK = (23,20,28)
SIGNAL = (216,243,106)
FACES = {"display":"488e956feb1421c4","italic":"209250f6d2782849","sans":"713ca32c3c8b2ada","mono":"7e3d7e3c7de8e8f7"}
STATES = [
    ("Borrowed hours", "The anatomy", "of light.", "One mark, three glass finishes.",(39,30,47),(212,157,180),(244,219,208)),
    ("Ivory    /    07:10", "Ivory", "diffuses.", "Milk glass softens the edge of the light.",(36,38,42),(209,205,179),(249,248,226)),
    ("Amber    /    16:40", "Amber", "transmits.", "A clear rib carries a narrower band of light.",(46,30,27),(201,127,67),(254,224,165)),
    ("Plum    /    20:15", "Plum", "holds.", "A bright line stays under the dark rim.",(38,22,36),(177,97,117),(244,196,168)),
]
RIBS = [tuple(map(float, r)) for r in re.findall(
    r"M([\d.]+) ([\d.]+)V45 M([\d.]+) 45V57 M[\d.]+ 57V([\d.]+)",
    (BRUME / "identity/register.svg").read_text())]
assert len(RIBS) == 21


@lru_cache(maxsize=64)
def face(role, size, weight=400):
    f = ImageFont.truetype(str(FONTS/(FACES[role]+".woff2")),size)
    if role == "sans":
        try: f.set_variation_by_axes([weight])
        except (ValueError, OSError): pass
    return f


def mix(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def label(draw, xy, text, font, fill, anchor="lt"):
    draw.text(xy,text,font=font,fill=fill,anchor=anchor,stroke_width=0)


def wordmark(draw,x,y,size,color):
    f=face("sans",size,800)
    for char in "BRUME":
        draw.text((round(x),y),char,font=f,fill=color,anchor="lt")
        x += f.getlength(char)-size*.075


def phase(t):
    for border, previous, after in [(4,0,1),(9,1,2),(14,2,3),(19,3,0)]:
        if border-.45 < t < border+.45:
            return previous, after, ease((t-border+.45)/.9)
    i=0 if t<4 or t>=19 else (1 if t<9 else 2 if t<14 else 3)
    return i,i,0


@lru_cache(maxsize=4)
def background(state):
    # The same diagonal architectural light direction is held through all four states.
    y,x=np.mgrid[:180,:320]
    diagonal=np.exp(-((y-(.26*x+33))/19)**2)
    glow=np.exp(-(((x-244)/84)**2+((y-87)/52)**2))
    base=np.array([17,16,23],dtype=np.float32)
    field=np.array(STATES[state][4],dtype=np.float32)
    arr=base[None,None,:]+(field-base)[None,None,:]*((.66*glow+.22*diagonal)[:,:,None])
    return Image.fromarray(np.uint8(arr)).resize((1280,720),Image.Resampling.BICUBIC)


@lru_cache(maxsize=4)
def headers(state):
    layer=Image.new("RGBA",(569,460))
    d=ImageDraw.Draw(layer)
    st=STATES[state]
    label(d,(0,0),st[0].upper(),face("mono",19),SIGNAL)
    label(d,(0,68),st[1],face("display",106 if state==0 else 124),PAPER)
    label(d,(4,178),st[2],face("italic",113 if state!=2 else 98),PAPER)
    label(d,(1,361),st[3],face("sans",22),PAPER)
    return layer


def lens(frame,t,body,bright,base):
    d=ImageDraw.Draw(frame)
    angle=-.205
    cs,sn=math.cos(angle),math.sin(angle)
    def at(x,y):
        return (round(927+(x-106)*3.05*cs-(y-50)*3.05*sn),
                round(352+(x-106)*3.05*sn+(y-50)*3.05*cs))
    theta=2*math.pi*t/24
    beam=102+93*math.sin(theta)
    offset=1.65*math.sin(theta*2)
    def panel(x1,y1,x2,y2,col):
        d.polygon([at(x1,y1),at(x2,y1),at(x2,y2),at(x1,y2)],fill=col)
    # Every segment inherits its center and height from the public BRUME register.
    # Narrow specular faces share one moving light source. The product is never warped.
    for i,(x,top,mid,bot) in enumerate(RIBS):
        step=RIBS[i+1][0]-x if i+1<len(RIBS) else 14
        width=step*.78
        delta=.25+.75*math.exp(-((x-beam)/52)**2)
        for start,end,dx,light in [(top,45,0,.91),(45,57,mid-x+offset,1.0),(57,bot,0,.76)]:
            if end <= start: continue
            xx=x+dx
            for j in range(10):
                u=(j+.5)/10
                ridge=.14+.51*math.exp(-((u-.67)/.19)**2)+.15*u
                val=min(1,ridge*light*(.5+.50*delta))
                col=mix(base,body,val)
                if j==7: col=mix(col,bright,delta*.67)
                if j==8: col=mix(col,bright,delta*.22)
                panel(xx+width*j/10,start,xx+width*(j+1)/10,end,col)
            # A thin highlight on the edge, plus glints above/below the displaced band.
            panel(xx+width*.72,start,xx+width*.80,min(end,start+.55),mix(body,bright,.72))
            if end==45 or start==57:
                panel(xx,start if start==57 else end-.36,xx+width,end if end==45 else start+.36,mix(body,bright,.20+.47*delta))
    # Singular bright seam where the original mark has its stepped register.
    for x,top,mid,bot in RIBS:
        s=math.exp(-((x-beam)/16)**2)
        if s>.08:
            a,b=at(x,44.9),at(x+(mid-x)*.72,44.9)
            d.line([a,b],fill=mix(base,bright,s*.73),width=1)


def study_frame(t):
    i,j,a=phase(t)
    st,other=STATES[i],STATES[j]
    bg=background(i).copy() if i==j else Image.blend(background(i),background(j),a)
    lens(bg,t,mix(st[5],other[5],a),mix(st[6],other[6],a),mix(st[4],other[4],a))
    d=ImageDraw.Draw(bg)
    wordmark(d,58,47,42,PAPER)
    label(d,(1222,53),"LIGHTING STUDIO",face("mono",17),PAPER,"rt")
    d.line((58,107,1222,107),fill=(73,68,75))
    # Split the italic line for a short optical offset as the light crosses the pane.
    head=headers(i) if i==j else Image.blend(headers(i),headers(j),a)
    hx,hy=59,167
    bg.paste(head,(hx,hy),head)
    if i!=j:
        band=head.crop((0,213,head.width,222))
        bg.paste(band,(hx+round(math.sin(math.pi*a)*4),hy+213),band)
    d=ImageDraw.Draw(bg)
    d.line((58,626,1222,626),fill=(78,72,80))
    label(d,(58,650),"THE LIGHT REGISTER",face("mono",16),PAPER)
    label(d,(1222,650),"BRUME  /  BORROWED HOURS",face("mono",16),PAPER,"rt")
    return bg


@lru_cache(maxsize=3)
def square_plate(finish,hour):
    return Image.open(BRUME/f"images/register/{finish}-{hour}.webp").convert("RGB")


VERTICAL_SCENES=[
    ("ivory","morning","07:10","Soft at the edge.",(230,228,214),(30,29,33)),
    ("amber","afternoon","16:40","Light through the ribs.",(224,182,130),(39,32,30)),
    ("plum","evening","20:15","A line under the rim.",(64,35,49),PAPER),
]


@lru_cache(maxsize=4)
def portrait_card(index):
    W,H=1080,1920
    if index==3:
        out=Image.new("RGB",(W,H),INK);d=ImageDraw.Draw(out)
        wordmark(d,74,169,74,PAPER)
        label(d,(75,348),"BORROWED HOURS",face("mono",29),SIGNAL)
        label(d,(71,447),"Which glass",face("display",155),PAPER)
        label(d,(70,598),"fits your evening?",face("italic",106),PAPER)
        for i,(finish,*_) in enumerate(VERTICAL_SCENES):
            photo=square_plate(finish,"evening").resize((326,326),Image.Resampling.LANCZOS)
            px=39+i*339
            out.paste(photo,(px,898))
            label(d,(px+3,1251),finish.title(),face("sans",39,650),PAPER)
        d.line((76,1453,1004,1453),fill=(108,99,104),width=2)
        d.rounded_rectangle((76,1503,557,1632),radius=0,fill=SIGNAL)
        label(d,(315,1564),"Compare finishes",face("sans",43,650),INK,"mm")
        return out
    finish,hour,clock,line,paper,ink=VERTICAL_SCENES[index]
    out=Image.new("RGB",(W,H),paper)
    d=ImageDraw.Draw(out)
    wordmark(d,76,169,74,ink)
    label(d,(1000,194),"BORROWED HOURS",face("mono",27),ink,"rt")
    d.line((76,287,1004,287),fill=mix(paper,ink,.45),width=2)
    label(d,(72,333),clock,face("display",174),ink)
    label(d,(1000,402),hour.upper(),face("mono",30),ink,"rt")
    # Fixed crop across all three references. The repeated object reads as one product.
    photo=square_plate(finish,hour).crop((0,87,716,682)).resize((1080,897),Image.Resampling.LANCZOS)
    out.paste(photo,(0,534))
    d=ImageDraw.Draw(out)
    label(d,(77,1493),finish.upper()+"  /  RIBBED GLASS",face("mono",32),ink)
    label(d,(72,1572),line,face("italic",83),ink)
    return out


def portrait_frame(t):
    # Small adjacent strips change over a short shutter, then hold the whole product still.
    borders=[2.8,5.6,8.4]
    i=sum(t>=v for v in borders)
    if i==0 or t-borders[i-1]>=.54: return portrait_card(i)
    old=portrait_card(i-1)
    nxt=portrait_card(i)
    f=old.copy()
    q=(t-borders[i-1])/.54
    for n in range(len(RIBS)):
        lo=round(n*1080/len(RIBS));hi=round((n+1)*1080/len(RIBS))
        v=ease((q-.42*n/(len(RIBS)-1))/.58)
        cut=round(lo+(hi-lo)*v)
        if cut>lo: f.paste(nxt.crop((lo,0,cut,1920)),(lo,0))
    return f


def render(name,frame,duration,size,poster,poster_time):
    encode = subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{size[0]}x{size[1]}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","21","-threads","2","-pix_fmt","yuv420p","-movflags","+faststart",str(name)],stdin=subprocess.PIPE)
    try:
        for tick in range(round(duration*FPS)):
            img=frame(tick/FPS)
            encode.stdin.write(img.tobytes())
            if tick==round(poster_time*FPS):
                img.save(poster,quality=89,optimize=True)
    finally: encode.stdin.close()
    if encode.wait(): raise RuntimeError("FFmpeg export failed")


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--only",choices=["study","portrait","proof"],default=None)
    args=p.parse_args()
    EXPORTS.mkdir(parents=True,exist_ok=True)
    if args.only in (None,"study"):
        path=EXPORTS/"anatomy-of-light-24s.mp4"
        render(path,study_frame,24,(1280,720),EXPORTS/"anatomy-poster.jpg",0)
        # This 3 s motion detail is a single soft pass, played only on request.
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(path),"-ss","9.5","-t","3","-vf",
            "fps=8,scale=384:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=3",
            "-loop","-1",str(EXPORTS/"amber-register-detail.gif")],check=True)
    if args.only in (None,"portrait"):
        stem="brume-hours-film-borrowed-hours-1080x1920"
        render(SOCIAL/(stem+".mp4"),portrait_frame,12,(1080,1920),SOCIAL/(stem+"-poster.jpg"),.6)
    if args.only in (None,"study","proof"):
        # Single still supplies the registered positions and reading order of all five beats.
        tiles=Image.new("RGB",(1200,675),INK)
        frames=[0,6.5,11.5,16.5]
        for index,t in enumerate(frames):
            im=study_frame(t).resize((600,337),Image.Resampling.LANCZOS)
            tiles.paste(im,((index%2)*600,(index//2)*338))
        tiles.save(EXPORTS/"study-score.webp",quality=88,method=6)


if __name__=="__main__": main()
