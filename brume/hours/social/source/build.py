"""Rebuild the editable social art, final JPEGs, delivery sheet and motion film.

Run in this checkout with Python 3, Pillow, Playwright + Chromium, and FFmpeg.
Use --film to also render the 12-second film. All artwork coordinates are pixels.
"""
import argparse
import base64
import csv
import io
import math
import os
import shutil
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlencode
from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright

SOCIAL = Path(__file__).resolve().parent.parent
BRUME = SOCIAL.parent.parent
PLATES = BRUME / "images" / "plates"
FONTS = BRUME.parent / "assets" / "fonts"
EXPORTS = SOCIAL / "exports"
INK, CHALK, SIGNAL, MULBERRY = "#151523", "#F5F4EE", "#D8F36A", "#392536"
PALE = "#DAD6CD"
BRAND = "DM Sans"
DISPLAY = "Barlow Condensed"
SERIF = "Newsreader"
MONO = "IBM Plex Mono"

FONT_FILES = [
    (BRAND, "100 900", "normal", "713ca32c3c8b2ada"),
    (DISPLAY, "800", "normal", "488e956feb1421c4"),
    (MONO, "400", "normal", "7e3d7e3c7de8e8f7"),
    (SERIF, "400", "italic", "209250f6d2782849"),
]

@dataclass
class Master:
    slug: str
    size: tuple
    channel: str
    caption: str
    alt: str
    finish: str
    content: str
    @property
    def filename(self):
        w, h = self.size
        return f"brume-hours-{self.slug}-{w}x{h}"
    @property
    def url(self):
        if self.channel == "Carousel":
            # An organic carousel has one profile URL for the complete sequence.
            return "https://jocelyn-martinez-ui.github.io/brume/hours/?" + urlencode({
                "utm_source":"instagram", "utm_medium":"organic_social", "utm_campaign":"borrowed_hours",
                "utm_content":"carousel_evening_comparison", "finish":"amber", "light":"evening"}) + "#compare"
        medium = "paid_social" if self.channel in {"Square", "Landscape", "Film"} else "organic_social"
        return "https://jocelyn-martinez-ui.github.io/brume/hours/?" + urlencode({
            "utm_source": "meta" if self.channel == "Landscape" else "instagram", "utm_medium": medium,
            "utm_campaign": "borrowed_hours", "utm_content": self.slug, "finish": self.finish}) + "#compare"

def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

def rule(x1, y1, x2, y2, color, weight=2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{weight}"/>'

def text(x,y,label,size,color=INK,font=BRAND,weight=400,tracking=0,anchor="start",italic=False):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{tracking}" text-anchor="{anchor}" '
            f'font-style="{"italic" if italic else "normal"}">{escape(label)}</text>')

def brand(x,y,size=57,color=INK):
    return text(x,y,"BRUME",size,color,weight=800,tracking=-size*.076)

def mono(x,y,label,size=27,color=INK,anchor="start"):
    return text(x,y,label,size,color,MONO,tracking=.2,anchor=anchor)

def heading(x,y,label,size,color=INK):
    return text(x,y,label,size,color,DISPLAY,800,-size*.035)

def poetic(x,y,label,size,color=INK):
    return text(x,y,label,size,color,SERIF,tracking=-size*.022,italic=True)

def group(name, *shapes):
    return f'<g aria-label="{escape(name)}"><title>{escape(name)}</title>' + "".join(shapes) + "</g>"

@lru_cache(maxsize=128)
def plate_bytes(name, w, h, xfocus=.5, yfocus=.5):
    path=(PLATES / f"{name}.webp") if "/" not in name else BRUME / "images" / f"{name}.webp"
    with Image.open(path) as im:
        crop=ImageOps.fit(im.convert("RGB"), (w,h),Image.Resampling.LANCZOS,centering=(xfocus,yfocus))
        buf=io.BytesIO()
        crop.save(buf,format="JPEG",quality=91,optimize=True,subsampling=0)
        return buf.getvalue()

def photo(name,x,y,w,h,focus=(.5,.5),clip=None):
    data=base64.b64encode(plate_bytes(name,w,h,*focus)).decode()
    image=f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/jpeg;base64,{data}"/>'
    if clip:
        image=f'<defs><clipPath id="lens"><circle cx="{clip[0]}" cy="{clip[1]}" r="{clip[2]}"/></clipPath></defs><g clip-path="url(#lens)">{image}</g>'
    return group(f"Photographic plate / {name}",image)

def clock(cx,cy,r,h,m,color=INK,face=True):
    """A working clock diagram. Hour and minute hands encode the printed time."""
    lines=[]
    def point(deg,radius):
        a=math.radians(deg-90)
        return round(cx+math.cos(a)*radius,1), round(cy+math.sin(a)*radius,1)
    if face:
        for i in range(12):
            lines.append(rule(*point(i*30,r-8),*point(i*30,r),color,3))
    lines.append(rule(cx,cy,*point((h%12)*30+m*.5,r*.53),color,5))
    lines.append(rule(cx,cy,*point(m*6,r*.83),color,3))
    lines.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{color}"/>')
    return group("Clock / observation time",*lines)

def cue(x,y,label,color=CHALK):
    return group("Call to action",text(x,y,label,33,color,weight=650,tracking=-.7),rule(x,y+12,x+62,y+12,color,3))

def stamp(x,y,time,size,color):
    return heading(x,y,time,size,color)

def doc(w,h,content,title):
    css=[]
    for fam,wt,style,file in FONT_FILES:
        data=base64.b64encode((FONTS / (file+".woff2")).read_bytes()).decode()
        css.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{wt};font-style:{style};}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
            f'<style>{"".join(css)}</style>{content}</svg>')

def portrait_plum():
    return "".join([
        rect(0,0,1080,1350,INK),rect(0,0,1080,394,SIGNAL),
        brand(48,76),mono(1025,73,"BORROWED HOURS",27,anchor="end"),
        stamp(37,353,"20:15",335,INK),clock(951,286,77,20,15),
        photo("hero",0,394,1080,695,(.6,.5)),
        mono(48,1154,"PLUM  /  EVENING",27,SIGNAL),
        poetic(44,1251,"One light still on.",87,CHALK),
        cue(694,1292,"Explore Plum")])

def portrait_amber():
    return "".join([
        rect(0,0,1080,1350,CHALK), brand(50,83),mono(1028,80,"BORROWED HOURS",28,anchor="end"),
        rule(49,108,1031,108,INK),
        photo("afternoon",49,139,793,908,(.64,.5)),
        '<g transform="translate(985 1003) rotate(-90)">'+stamp(0,0,"16:40",274,INK)+'</g>',
        mono(48,1108,"AMBER  /  AFTERNOON",27),poetic(44,1219,"The long shadow.",92),
        cue(48,1300,"Compare finishes",INK)])

def square_clock():
    return "".join([
        rect(0,0,1080,1080,MULBERRY),brand(48,86,65,CHALK),
        mono(1030,79,"BORROWED HOURS",27,CHALK,"end"),
        photo("register/plum-evening",170,188,740,740,(.5,.56),(540,558,350)),
        clock(540,558,387,20,15,SIGNAL,True).split('<line x1="540"')[0]+'</g>',
        stamp(38,943,"20:15",181,CHALK),mono(1028,905,"PLUM  /  EVENING",26,SIGNAL,"end"),
        rule(48,967,1032,967,CHALK,1.7),cue(48,1033,"See Plum after dark")])

def square_room():
    return "".join([
        rect(0,0,1080,1080,INK),photo("architecture",0,0,1080,645,(.52,.48)),
        rect(0,645,1080,435,SIGNAL),mono(48,707,"16:40  /  AMBER",27),brand(815,712,55),
        heading(44,846,"Give the room",152),poetic(45,964,"an hour.",117),cue(655,1004,"Compare finishes",INK)])

def story(finish):
    is_ivory=finish=="ivory"
    time,name,src,focus,color,bg,first,second=(
        ("07:10","Ivory","morning",(.21,.5),INK,CHALK,"When the window","comes awake.") if is_ivory
        else ("20:15","Plum","evening",(.56,.52),CHALK,MULBERRY,"When the room","draws close."))
    return "".join([rect(0,0,1080,1920,bg),brand(71,310,67,color),
        mono(997,303,"BORROWED HOURS",30,color,"end"), rule(72,346,1008,346,color,1.8),
        stamp(65,532,time,225,color),clock(922,449,75,int(time[:2]),int(time[3:]),color),
        photo(src,0,579,1080,665,focus),
        mono(72,1316,name.upper()+"  /  TABLE LIGHT",29,color), poetic(68,1416,first,87,color),poetic(68,1501,second,87,color),
        cue(73,1614,"Explore "+name,color)])

def landscape(finish):
    if finish=="ivory":
        return "".join([rect(0,0,1200,628,CHALK),photo("morning",440,0,760,628,(.21,.6)),
            brand(36,73,61),mono(38,130,"BORROWED HOURS",23),stamp(28,349,"07:10",167,INK),
            poetic(36,434,"First light.",76),mono(38,506,"IVORY  /  MORNING",23),cue(38,580,"Explore Ivory",INK)])
    return "".join([rect(0,0,1200,628,INK),photo("hero",0,0,690,628,(.89,.55)),rect(690,0,510,628,MULBERRY),
        brand(728,81,63,CHALK),mono(728,140,"BORROWED HOURS",24,CHALK),stamp(722,339,"20:15",174,SIGNAL),
        poetic(727,443,"Still warm.",73,CHALK),mono(728,507,"PLUM  /  EVENING",23,CHALK),cue(728,578,"Explore Plum")])

def specimen_register(finish, x, y, width, height):
    master = SOCIAL.parent / "anatomy" / "identity" / (finish.lower() + ".svg")
    path = ElementTree.parse(master).getroot().find("{http://www.w3.org/2000/svg}path")
    return (f'<svg x="{x}" y="{y}" width="{width}" height="{height}" viewBox="0 0 216 100">'
            f'<path d="{path.attrib["d"]}" fill="none" stroke="{path.attrib["stroke"]}" stroke-width="2.6"/></svg>')


def carousel(n):
    w,h=1080,1350
    if n==1:
        return "".join([rect(0,0,w,h,INK),brand(51,87,63,CHALK),mono(1026,81,"01 / 05",28,SIGNAL,"end"),
            heading(41,274,"Borrowed",182,CHALK),poetic(43,422,"hours.",164,SIGNAL),
            photo("architecture",0,482,w,675,(.58,.55)),rule(50,1209,1030,1209,CHALK,1.5),
            text(49,1287,"Follow one lamp through the day.",42,CHALK,weight=500)])
    if n in [2,3,4]:
        name,time,stage,src,detail,head,focus=({
            2:("Ivory","07:10","MORNING","morning","detail","Light through milk glass.",(.21,.6)),
            3:("Amber","16:40","AFTERNOON","afternoon","shadow","Gold spills onto stone.",(.64,.58)),
            4:("Plum","20:15","EVENING","evening","profile","A rim in the dark.",(.55,.5))
        })[n]
        bg=[CHALK,SIGNAL,MULBERRY][n-2]; color=CHALK if n==4 else INK
        return "".join([rect(0,0,w,h,bg),brand(49,85,62,color),mono(1029,81,f"0{n} / 05",27,color,"end"),
            stamp(40,325,time,256,color),mono(1029,300,stage,28,color,"end"),
            photo(src,0,365,838,715,focus),photo(detail,850,365,230,715,(.47,.5)),
            mono(49,1151,name.upper()+"  /  RIBBED GLASS",27,color),poetic(46,1262,head,77,color)])
    # Close on a controlled observation. The three crops use an identical frame and hour.
    column = 340
    specimens = []
    for index, (finish, tint, foreground) in enumerate([
        ("Ivory", "#E3E8D9", "#253528"), ("Amber", "#D8A56E", "#2E271C"), ("Plum", "#501F36", "#F4F2E9")
    ]):
        x = 22 + index * 348
        specimens.append(group(
            f"{finish} / 20:15",
            photo("register/" + finish.lower() + "-evening", x, 495, column, 448),
            rect(x, 943, column, 106, tint),
            text(x + 16, 1014, finish, 49, foreground, BRAND, 650, -1.7),
            specimen_register(finish, x + 216, 970, 101, 50),
        ))
    return "".join([
        rect(0,0,w,h,CHALK),brand(48,86,65),mono(1028,81,"05 / 05",27,INK,"end"),
        rule(49,109,1031,109,INK,1.7),
        heading(42,268,"One hour.",178),poetic(44,398,"Three finishes.",142),
        mono(48,463,"20:15  /  EVENING",29),*specimens,
        text(49,1158,"Compare finishes",73,INK,BRAND,650,-2.9),
        rule(49,1193,1030,1193,INK,2),mono(49,1264,"STUDIO COMPARISON",27),mono(1028,1264,"LINK IN PROFILE",27,INK,"end"),
    ])


def masters():
    frames=[
        Master("portrait-plum",(1080,1350),"Portrait","The sun has gone. A thin band of light stays under the dome. See Plum in the evening.","A plum glass lamp sits beneath a diagonal beam. Large chartreuse type marks 20:15.","plum",portrait_plum()),
        Master("portrait-amber",(1080,1350),"Portrait","Follow the shadow across the ledge. Compare Amber at three hours of the day.","Amber glass rests on a ledge in warm sun beside a vertical 16:40 timestamp.","amber",portrait_amber()),
        Master("square-plum",(1080,1080),"Square","After dark, the rim draws a line across the room. Explore the Plum glass finish.","A circular clock aperture frames the lit Plum table lamp at 20:15.","plum",square_clock()),
        Master("square-amber",(1080,1080),"Square","Late sun turns the concrete warm. See how Amber changes with the room.","A small Amber lamp stands in a tall concrete alcove above the words Give the room an hour.","amber",square_room()),
        Master("story-ivory",(1080,1920),"Story","Start the morning with Ivory. Explore the finish in three room lights.","The Ivory lamp sits beside rippled window glass. An analog clock shows 07:10.","ivory",story("ivory")),
        Master("story-plum",(1080,1920),"Story","See the last band of light under the Plum dome.","Plum glows beside a window at night. An analog clock shows 20:15.","plum",story("plum")),
        Master("landscape-ivory",(1200,628),"Landscape","First light picks out the edge of the Ivory shade. Explore Ivory.","Ivory stands beside a reeded window. A cream text panel reads 07:10, First light.","ivory",landscape("ivory")),
        Master("landscape-plum",(1200,628),"Landscape","A shaft of light crosses the wall. Plum holds the last reflection. Explore the finish.","A wine-colored lamp in a grazing beam sits beside the words 20:15, Still warm.","plum",landscape("plum")),
    ]
    labels=["Borrowed hours. Follow one lamp through the day.","Ivory at 07:10. Light through milk glass.","Amber at 16:40. Gold spills onto stone.","Plum at 20:15. A rim in the dark.","One hour. Three finishes. Compare Ivory, Amber and Plum at 20:15 using the profile link."]
    alts=["An Amber lamp in a high concrete alcove beneath the title Borrowed hours.","Ivory beside a window, paired with a detail of its opal shade and metal collar.","An Amber lamp in afternoon sun, paired with bands of refracted light on stone.","A lamp glows at dusk beside a narrow study of its dark Plum silhouette.","Ivory, Amber and Plum stand side by side at 20:15. A ribbed oval with a high, middle or low break identifies each finish. The text reads “Compare finishes.”"]
    for n,(label,alt,finish) in enumerate(zip(labels,alts,["ivory","ivory","amber","plum","plum"]),1):
        frames.append(Master(f"carousel-{n:02d}",(1080,1350),"Carousel",label,alt,finish,carousel(n)))
    return frames

FILM = Master("film-borrowed-hours",(1080,1920),"Film",
    "07:10 in Ivory. 16:40 in Amber. 20:15 in Plum. Pick a finish and change the hour.",
    "Three room portraits move from a pale window to afternoon sun to a wine-colored lamp at night. The end card invites viewers to compare finishes.",
    "plum","")
SHOTS=[
    ("07:10","IVORY","morning",.22,CHALK,INK,"The window opens."),
    ("16:40","AMBER","afternoon",.65,SIGNAL,INK,"The shadow stretches."),
    ("20:15","PLUM","evening",.56,MULBERRY,CHALK,"The rim stays lit."),
]

def film_overlay(shot):
    time,finish,src,focus,bg,fg,line=shot
    return "".join([rect(0,0,1080,516,bg),rect(0,1336,1080,584,bg),
        brand(71,313,68,fg),mono(1007,308,"BORROWED HOURS",29,fg,"end"),
        rule(72,350,1008,350,fg,2),mono(72,451,finish+"  /  TABLE LIGHT",31,fg),
        stamp(61,1519,time,219,fg),poetic(70,1621,line,74,fg)])

def film_end():
    return "".join([rect(0,0,1080,1920,INK),brand(71,310,69,CHALK),mono(1008,305,"GLASS TABLE LIGHTS",27,SIGNAL,"end"),
        heading(63,561,"Borrowed",194,CHALK),poetic(65,718,"hours.",172,SIGNAL),
        photo("register/ivory-evening",0,815,356,488),photo("register/amber-evening",362,815,356,488),
        photo("register/plum-evening",724,815,356,488),mono(72,1390,"IVORY   /   AMBER   /   PLUM",29,CHALK),
        text(69,1492,"Which glass fits your evening?",57,CHALK,weight=500,tracking=-2),
        cue(72,1611,"Compare finishes",SIGNAL)])

def screenshot(page,path,size,svg,transparent=False):
    page.set_viewport_size({"width":size[0],"height":size[1]})
    # Inline SVG makes text faces available to Chromium's FontFaceSet.
    page.set_content('<!doctype html><style>*{margin:0}svg{display:block}</style>'+svg)
    page.evaluate("document.fonts.ready")
    page.locator("svg").screenshot(path=str(path),omit_background=transparent,
        **({"type":"jpeg","quality":90} if path.suffix==".jpg" else {}))

def make_film(page,temp):
    overlays=[]; sources=[]
    for idx,shot in enumerate(SHOTS):
        path=temp/f"film-{idx}.png"
        screenshot(page,path,FILM.size,doc(*FILM.size,film_overlay(shot),shot[1]),True)
        overlays.append(Image.open(path).convert("RGBA"))
        with Image.open(PLATES/(shot[2]+".webp")) as im:
            sources.append(im.convert("RGB"))
    end=temp/"end.jpg"
    screenshot(page,end,FILM.size,doc(*FILM.size,film_end(),"Borrowed hours end card"))
    endcard=Image.open(end).convert("RGB")
    poster=EXPORTS/(FILM.filename+"-poster.jpg")
    fps=24; per_shot=66; duration=12
    path=EXPORTS/(FILM.filename+".mp4")
    ffmpeg=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s","1080x1920","-r",str(fps),"-i","-","-an","-c:v","libx264","-preset","medium",
        "-crf","20","-threads","3","-pix_fmt","yuv420p","-movflags","+faststart",str(path)],stdin=subprocess.PIPE)
    layer_boxes = [(0,0,1080,516),(0,1336,1080,1920)]
    static_layers=[[overlay.crop(box).convert("RGB") for box in layer_boxes] for overlay in overlays]
    def build_scene(idx,n):
        if idx==3: return endcard.copy()
        src=sources[idx]
        t=min(1,max(0,n/(per_shot-1)))
        ease=.5-.5*math.cos(math.pi*t)
        zoom=1.016+.06*ease
        sw,sh=src.size
        crop_w=min(sw,sh*1080/820)/zoom
        crop_h=crop_w*820/1080
        left=(sw-crop_w)*SHOTS[idx][3]
        top=(sh-crop_h)*(.48+.12*ease)
        view=src.transform((1080,820),Image.Transform.EXTENT,(left,top,left+crop_w,top+crop_h),Image.Resampling.BICUBIC)
        frame=Image.new("RGB",(1080,1920));frame.paste(static_layers[idx][0],(0,0));frame.paste(view,(0,516));frame.paste(static_layers[idx][1],(0,1336))
        return frame
    for tick in range(duration*fps):
        idx=min(3,tick//per_shot);n=tick-idx*per_shot
        frame=build_scene(idx,n)
        if idx and n<11:
            previous=build_scene(idx-1,per_shot-1)
            t=(n+1)/11
            # A traveling photographic splice reveals the next observation.
            edge=round(1080*(.5-.5*math.cos(math.pi*t)))
            previous.paste(frame.crop((0,0,edge,1920)),(0,0))
            if 0<edge<1080:ImageDraw.Draw(previous).rectangle((edge-3,0,edge+2,1920),fill=SIGNAL)
            frame=previous
        if tick==17:frame.save(poster,quality=89,optimize=True)
        ffmpeg.stdin.write(frame.tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():raise RuntimeError("FFmpeg export failed")

def write_delivery(frames):
    with (SOCIAL/"placements.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f);writer.writerow(["Placement","File","Caption","Alt or description","Click-through destination","Publishing note"])
        for frame in [*frames,FILM]:
            mechanism={"Portrait":"Organic feed: use campaign profile link.","Story":"Set the native link sticker beside the printed CTA.","Carousel":"Publish slides 01–05 in order. Set this one profile URL for the carousel.","Film":"Place the native paid CTA below the end card.","Square":"Set the destination on the native paid CTA.","Landscape":"Set the destination on the native paid CTA."}[frame.channel]
            writer.writerow([frame.channel,frame.filename+(".mp4" if frame.channel=="Film" else ".jpg"),frame.caption,frame.alt,frame.url,mechanism])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--film",action="store_true");args=parser.parse_args()
    frames=masters()
    EXPORTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as play:
        temp=Path(tmp)
        browser=play.chromium.launch(executable_path=os.environ.get("BRUME_CHROME") or shutil.which("chromium") or None,args=["--no-sandbox","--disable-gpu"])
        page=browser.new_page(device_scale_factor=1)
        with zipfile.ZipFile(SOCIAL/"source"/"brume-hours-social-editable.zip","w",zipfile.ZIP_DEFLATED,compresslevel=8) as archive:
            for frame in frames:
                svg=doc(*frame.size,frame.content,frame.caption)
                archive.writestr(frame.filename+".svg",svg)
                screenshot(page,EXPORTS/(frame.filename+".jpg"),frame.size,svg)
            archive.writestr("film/end-card.svg",doc(*FILM.size,film_end(),"End card"))
            for shot in SHOTS:
                archive.writestr("film/"+shot[1].lower()+"-type-overlay.svg",doc(*FILM.size,film_overlay(shot),shot[1]))
        write_delivery(frames)
        if args.film:make_film(page,temp)
        browser.close()

if __name__=="__main__":
    main()
