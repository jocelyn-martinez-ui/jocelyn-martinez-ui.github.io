"""Render PROOF's camera-free motion edition. Python 3, Pillow, NumPy, FFmpeg."""
import argparse
import math
import os
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT.parent.parent / "assets"
PLATES = ROOT / "source" / "plates"
FPS, RATE = 24, 48000
INK, BONE, ORANGE, LIME = "#191a17", "#f2eee4", "#ff5635", "#e1f14e"
MUTED = "#aaad9f"
FAMILIES = {
    "bold": ("NimbusSans-Bold.otf", "LiberationSans-Bold.ttf"),
    "sans": ("NimbusSans-Regular.otf", "LiberationSans-Regular.ttf"),
    "italic": ("P052-Italic.otf", "LiberationSerif-Italic.ttf"),
    "mono": ("NimbusMonoPS-Regular.otf", "LiberationMono-Regular.ttf"),
}
FONT_ROOTS = [Path("/usr/share/fonts/opentype/urw-base35"), Path("/usr/share/fonts/truetype/liberation2"),
              Path("/Library/Fonts"), Path.home() / "Library/Fonts", Path("C:/Windows/Fonts")]
if os.environ.get("PROOF_FONTS"):
    FONT_ROOTS.insert(0, Path(os.environ["PROOF_FONTS"]))

@lru_cache(maxsize=192)
def font(family, size):
    for name in FAMILIES[family]:
        for folder in FONT_ROOTS:
            if (folder / name).is_file():
                return ImageFont.truetype(str(folder / name), size)
    raise FileNotFoundError("Install URW Base 35 fonts or set PROOF_FONTS. See README.")

def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)

def register(t):
    return 1 - smooth((t - .17) / .55)

def rgb(value):
    return tuple(bytes.fromhex(value.lstrip("#")))

@lru_cache(maxsize=16)
def plate(name):
    path = PLATES / (name + (".jpg" if name == "acetate" else ".webp"))
    if not path.exists():
        if name == "acetate": path = ROOT.parent / "image/assets/acetate-source.jpg"
        elif name == "issue-cover": path = ROOT.parent / "journal/pages/01.webp"
        else: path = ASSETS / (name + ".webp")
    return Image.open(path).convert("RGB")

class Frame:
    def __init__(self, width, height, base):
        self.im = Image.new("RGB", (width, height), base)
        self.scale = width / (960 if width > height else 600)
        self.w, self.h = width / self.scale, height / self.scale
        self.tall = width <= height
        self.d = ImageDraw.Draw(self.im)

    def xy(self, *values):
        return tuple(round(v * self.scale) for v in values)

    def text(self, x, y, line, size, color=INK, family="sans", anchor="lt"):
        self.d.text(self.xy(x, y), line, fill=color, font=font(family, max(1,round(size*self.scale))), anchor=anchor)

    def rule(self, x0, y0, x1, y1, color=INK, weight=1):
        self.d.line(self.xy(x0,y0,x1,y1), fill=color, width=max(1,round(weight*self.scale)))

    def box(self, rect, color):
        self.d.rectangle(self.xy(*rect), fill=color)

    def polygon(self, pts, color):
        self.d.polygon([self.xy(*p) for p in pts], fill=color)

    def photo(self, box, source, center=(.5,.5), zoom=1, grade=None):
        x,y,r,b = self.xy(*box)
        if r<=x or b<=y:
            return
        p = plate(source)
        ratio=(r-x)/(b-y)
        cw=min(p.width,p.height*ratio)/zoom
        ch=cw/ratio
        cx=max(cw/2,min(p.width-cw/2,center[0]*p.width))
        cy=max(ch/2,min(p.height-ch/2,center[1]*p.height))
        sample=p.resize((r-x,b-y),Image.Resampling.BICUBIC,
                        box=(max(0,cx-cw/2),max(0,cy-ch/2),min(p.width,cx+cw/2),min(p.height,cy+ch/2)))
        if grade:
            sample=ImageOps.colorize(ImageOps.grayscale(sample),rgb(INK),rgb(grade))
        self.im.paste(sample,(x,y))

    def crop_marks(self, rect, color, length=12, gap=4):
        x,y,r,b=rect
        for xx,sx in [(x,-1),(r,1)]:
            for yy,sy in [(y,-1),(b,1)]:
                self.rule(xx+sx*gap,yy,xx+sx*(gap+length),yy,color)
                self.rule(xx,yy+sy*gap,xx,yy+sy*(gap+length),color)

    def skin(self, title, color=INK):
        w,h=self.w,self.h
        self.text(29,22,"PROOF  /  MOTION EDITION",12,color,"mono")
        self.text(w-29,22,title,12,color,"mono","rt")
        self.rule(29,45,w-29,45,color)

def ribbon(c,x,y,s,shift=0):
    # Three panels of one folded strip. Coordinates share the turnover seam.
    for pts,col,dx in [
        ([(0,0),(48,-17),(19,49),(-29,66)],ORANGE,shift),
        ([(19,49),(54,72),(6,89),(-29,66)],"#b73a26",0),
        ([(6,89),(54,72),(31,125),(-17,142)],INK,-shift)]:
        c.polygon([(x+(a+dx)*s,y+b*s) for a,b in pts],col)

def open_title(c,t):
    w,h=c.w,c.h
    edge=.505*w if not c.tall else 0
    if c.tall:
        c.photo((0,h*.48,w,h),"acetate",(.54,.50),1.03+.04*t)
    else:
        c.photo((edge,0,w,h),"acetate",(.56+.02*t,.50),1.06+.04*t)
    c.text(30,26,"PROOF  /  A STUDIO FILM",13,BONE,"mono")
    c.rule(30,52,(w-30 if c.tall else edge-30),52,BONE)
    y=h*.21 if c.tall else 142
    c.text(25,y,"A margin",77 if c.tall else 75,BONE,"bold")
    c.text(33,y+83,"of error.",82,BONE,"italic")
    if not c.tall:
        c.text(30,h-46,"A film for Issue 01",19,BONE)
    # The colored paper edge advances to reveal the photograph and then settles.
    sweep=1-smooth(t/.38)
    if c.tall:
        c.box((0,h*.48,w,h*.48+6+sweep*h*.32),ORANGE)
    else:
        c.box((edge,0,edge+5+sweep*w*.33,h),ORANGE)

def observe(c,t):
    w,h=c.w,c.h;c.skin("OBSERVATION",BONE)
    c.text(29,69,"Where does the eye stop?",38 if c.tall else 44,BONE,"italic")
    top=h*.27 if c.tall else 146
    bottom=h*.74 if c.tall else 410
    widths=(.30,.27,.43); cur=29
    centers=[(.1,.75),(.53,.57),(.85,.64)]
    labels=["Sheet edge","Contact strip","Open spread"]
    for i,frac in enumerate(widths):
        ww=(w-58-16)*frac
        c.photo((cur,top,cur+ww,bottom),"hero-studio",centers[i],1.58 if i==2 else 1.9,
                grade=BONE if i<2 else None)
        col=LIME if i==2 else BONE
        c.text(cur,bottom+17,"0"+str(i+1),15,col,"mono")
        if not c.tall:
            c.text(cur+31,bottom+16,labels[i],15,col)
        if i==2:
            onset=smooth((t-.15)/.5)
            c.rule(cur,top-6,cur+ww*onset,top-6,LIME,4)
        cur+=ww+8
    c.text(29,h-35,"One tabletop, three possible beginnings.",17,BONE)

def compose(c,t):
    w,h=c.w,c.h;c.skin("COMPOSITION")
    if c.tall:
        rect=(w*.29,h*.39,w*.86,h*.79); x,y=29,91
    else:
        rect=(w*.55,96,w*.86,h-53); x,y=29,139
    c.text(x,y,"The frame",57 if c.tall else 66,INK,"bold")
    c.text(x+3,y+72,"selects.",68,INK,"italic")
    c.text(x,h-61,"A tighter crop brings the",17,INK)
    c.text(x,h-39,"fold ahead of the tabletop.",17,INK)
    # Fixed aperture, image moves behind it. Crop marks describe that aperture.
    p=smooth(t/.8)
    c.photo(rect,"detail-spread",(.51+.14*p,.59),1.02+.42*p)
    c.crop_marks(rect,INK)
    c.box((rect[0],rect[1],rect[0]+7,rect[3]),ORANGE)

def type_register(c,t):
    w,h=c.w,c.h;c.skin("REGISTRATION")
    x=w*.08;y=h*.175
    size=round(min(w*.54,h*.64))
    offset=register(t)*w*.085
    c.text(x+offset,y-8*register(t),"R",size,BONE,"bold")
    c.text(x,y,"R",size,INK,"bold")
    xtext=w*.56 if not c.tall else w*.50
    labely=h*.37
    c.text(xtext,labely,"Two plates.",35 if not c.tall else 28,INK,"bold")
    c.text(xtext,labely+42,"One edge.",39 if not c.tall else 31,INK,"italic")
    q=h-74;c.rule(29,q,w-29,q,INK)
    c.text(29,q+16,"Simulated plate displacement",16,INK)
    c.text(w-29,q+16,("Aligned" if offset<.5 else "Offset"),16,INK,"bold","rt")

def space(c,t):
    w,h=c.w,c.h;c.skin("REVISION",BONE)
    c.text(29,78,"Give the line room.",40 if not c.tall else 35,BONE,"italic")
    sz=round(min(c.w*.2,c.h*.39))
    y=h*.38
    word="TYPE"; letterfont=font("bold",round(sz*c.scale));x=28
    spacing=-sz*.068+smooth((t-.15)/.63)*sz*.20
    for char in word:
        c.text(x,y,char,sz,BONE,"bold")
        adv=letterfont.getlength(char)/c.scale
        x+=adv+spacing
    c.rule(29,h-74,w-29,h-74,LIME,2)
    c.text(29,h-55,"The letters stay. Their intervals change.",17,BONE)

def trim(c,t):
    w,h=c.w,c.h
    rect=(0,0,w,h*.68) if c.tall else (0,0,w*.62,h)
    c.photo(rect,"hero-studio",(.61,.61),1.23+.07*smooth(t))
    x,y=(29,h*.72) if c.tall else (w*.66,56)
    c.text(x,y,"REPRODUCTION",14,INK,"mono")
    c.text(x,y+56,"Keep the",49,INK,"bold")
    c.text(x,y+112,"fold.",56,INK,"italic")
    if not c.tall:
        c.text(x,h-78,"An edge can disappear",17,INK)
        c.text(x,h-54,"while the fold still reads.",17,INK)
    x0,y0,x1,y1=rect
    b=(x0+(x1-x0)*.23,y0+(y1-y0)*.17,x0+(x1-x0)*.80,y0+(y1-y0)*.85)
    c.crop_marks(b,LIME,15,4)
    start=(x1-x0)*.09
    # The guides move to the final crop while the camera holds.
    d=(1-smooth(t/.63))*start
    c.rule(b[0]-d,y0,b[0]-d,y1,BONE,1)
    c.rule(b[2]+d,y0,b[2]+d,y1,BONE,1)

def release(c,t):
    w,h=c.w,c.h;c.skin("PUBLICATION")
    base=w*.59 if not c.tall else w*.52
    top=h*.17 if not c.tall else h*.22
    bh=h*.69 if not c.tall else min(h*.49,w*.69)
    bw=bh*148/210
    r=base+bw; b=top+bh
    c.text(29,h*.23,"Issue 01",54 if not c.tall else 43,INK,"bold")
    c.text(30,h*.41,"Between",39 if not c.tall else 30,INK,"italic")
    c.text(30,h*.41+46,"Intention",39 if not c.tall else 30,INK,"italic")
    c.text(30,h*.41+92,"and Execution",39 if not c.tall else 30,INK,"italic")
    c.box((base-6,top+5,r+7,b+8),INK)
    c.box((base-3,top+2,r+4,b+4),BONE)
    cover=plate("issue-cover")
    size=c.xy(bw,bh);p=cover.resize(size,Image.Resampling.LANCZOS)
    c.im.paste(p,c.xy(base,top))
    curtain=(1-smooth(t/.38))*bh
    if curtain>1: c.box((base,top,r,top+curtain),ORANGE)
    c.text(29,h-(126 if h>w*1.35 else 49),"Read the journal  /  PROOF",18,INK)

def end(c,t):
    w,h=c.w,c.h
    y=h*.32 if c.tall else h*.30
    c.text(29,30,"INDEPENDENT DESIGN JOURNAL",14,INK,"mono")
    c.rule(29,59,w-29,59)
    c.text(22,y,"PROOF.",round(w*.205),INK,"bold")
    c.rule(29,h-85,w-29,h-85)
    c.text(29,h-65,"The Art of Creative Production",19,INK)
    c.text(w-29,h-62,"ISSUE 01",15,INK,"mono","rt")

def loop(c,t):
    w,h=c.w,c.h
    phase=1-math.cos(t*2*math.pi)
    ribbon(c,w*.42,h*.22,min(w,h)*.0033,phase*9)
    c.rule(27,h-93,w-27,h-93)
    c.text(26,h-63,"PROOF.",30,INK,"bold")
    c.text(w-27,h-58,"Moving identity",18,INK,"italic","rt")

SCENES={"open":(INK,open_title),"look":(INK,observe),"crop":(BONE,compose),
        "register":(ORANGE,type_register),"space":(INK,space),"trim":(BONE,trim),
        "issue":(BONE,release),"end":(ORANGE,end),"loop":(BONE,loop)}
# Durations are exact integer frames at 24 fps.
SEQUENCES={
 "release-film":((1280,720),[("open",108),("look",108),("crop",108),("register",120),
                             ("space",120),("trim",120),("issue",108),("end",72)]),
 "launch-story":((720,1280),[("open",60),("crop",78),("register",72),("issue",102),("end",48)]),
 "read-the-issue":((720,720),[("register",48),("issue",72),("end",24)]),
 "identity-loop":((600,600),[("loop",96)]),
 "type-intervals":((960,540),[("register",108),("space",108)]),
 "fold-poster":((720,960),[("trim",96),("issue",72)])}

def frame(scene,width,height,progress):
    color,fn=SCENES[scene]; c=Frame(width,height,color);fn(c,progress)
    return c.im

def sound(segments,file):
    """Original mathematical synthesis only: resonant ticks, low tones, filtered paper noise."""
    rng=np.random.default_rng(20261202)
    duration=sum(n for _,n in segments)/FPS
    pcm=np.zeros((round(duration*RATE),2),dtype=np.float32)
    def add(time,duration,kind,freq,level,pan):
        start=int(time*RATE);length=min(len(pcm)-start,int(duration*RATE))
        if length<=0: return
        t=np.arange(length)/RATE
        if kind=="paper":
            noise=rng.normal(0,1,length)
            noise=np.r_[0,np.diff(np.convolve(noise,np.ones(9)/9,mode="same"))]
            sig=noise*np.sin(np.pi*t/duration)**2*3
        elif kind=="tap":
            sig=(np.sin(2*np.pi*freq*t)+.28*np.sin(2*np.pi*2.69*freq*t))*np.exp(-t*32)*(1-np.exp(-t*750))
        else:
            env=np.minimum(1,t/.12)*np.minimum(1,(duration-t)/.22)
            sig=(np.sin(2*np.pi*freq*t)+.14*np.sin(2*np.pi*2*freq*t))*env*np.exp(-t*2.0)
        pcm[start:start+length,:]+=level*sig[:,None]*np.array([math.sqrt(1-pan),math.sqrt(pan)])
    cursor=0
    for i,(scene,fr) in enumerate(segments):
        dur=fr/FPS;root=[73.416,82.407,98.,110.,98.,87.307,73.416,65.406][i%8]
        add(cursor+.02,min(1.45,dur*.70),"tone",root,.19,.48)
        add(cursor+.03,.25,"tap",root*8,.18,.25+(i%3)*.22)
        add(cursor+dur*.18,min(.92,dur*.38),"paper",0,.19,.28)
        if scene in ("register","space","loop","trim"):
            for f,j in [(0.24,0),(0.45,1),(0.68,2)]:
                add(cursor+dur*f,.20,"tap",root*(4+j),.16,.24+j*.23)
        cursor+=dur
    amp=np.max(np.abs(pcm))
    if amp: pcm*=.72/amp
    with wave.open(str(file),"wb") as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(RATE)
        f.writeframes((pcm*32767).astype("<i2").tobytes())

def encode_frames(name,seq,size,path,master=False):
    width,height=size; audio=name not in ("identity-loop","fold-poster","type-intervals") and not master
    with tempfile.TemporaryDirectory() as tmp:
        cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pixel_format","rgb24",
             "-video_size",f"{width}x{height}","-framerate",str(FPS),"-i","pipe:0"]
        if audio:
            wav=Path(tmp)/"mix.wav";sound(seq,wav);cmd+=["-i",str(wav),"-c:a","aac","-b:a","64k" if name == "release-film" else "80k"]
        cmd+=["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-threads","2","-preset","medium","-crf","26" if name == "release-film" else "25",
              "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-movflags","+faststart",str(path)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for scene,frames in seq:
                for i in range(frames):
                    # Sample [0,1) for seamless periodic loops. Non-periodic shots settle on the last frame.
                    progress=i/(frames if scene=="loop" else max(1,frames-1))
                    proc.stdin.write(frame(scene,width,height,progress).tobytes())
            proc.stdin.close()
            if proc.wait(): raise RuntimeError("FFmpeg failed")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("versions",nargs="*",help="See SEQUENCES in this file; default all.")
    ap.add_argument("--shots",action="store_true",help="Generate independent editorial media and WAV for the XML.")
    args=ap.parse_args()
    if args.shots:
        folder=ROOT/"edit-media";folder.mkdir(exist_ok=True)
        size,seq=SEQUENCES["release-film"];sound(seq,folder/"original-mix.wav")
        for scene,frames in seq: encode_frames(scene,[(scene,frames)],size,folder/(scene+".mp4"),True)
        return
    (ROOT/"renders").mkdir(exist_ok=True);(ROOT/"stills").mkdir(exist_ok=True)
    for name in args.versions or SEQUENCES:
        size,seq=SEQUENCES[name]; frame(seq[0][0],*size,.85).save(ROOT/"stills"/(name+".webp"),quality=84)
        encode_frames(name,seq,size,ROOT/"renders"/(name+".mp4"))
    if "release-film" not in (args.versions or SEQUENCES): return
    size,seq=SEQUENCES["release-film"]
    for scene,fr in seq:
        frame(scene,640,360,.78).save(ROOT/"stills"/(scene+".webp"),quality=82)

if __name__=="__main__": main()
