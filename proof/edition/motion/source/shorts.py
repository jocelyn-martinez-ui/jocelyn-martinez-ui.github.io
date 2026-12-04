"""Five 24-fps adaptations of The Turning Edge. All coordinates are in design pixels."""
import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = "#191a17"
BONE = "#f2eee4"
RED = "#ff5635"
DARK_RED = "#852619"
ROOT = Path(__file__).resolve().parent
PLATES = {
    "acetate.jpg": "image/assets/acetate-source.jpg",
    "issue-cover.webp": "journal/pages/01.webp",
    "issue-p10.webp": "journal/pages/10.webp",
    "issue-p11.webp": "journal/pages/11.webp",
}
FONTS = {
    "display": ("NimbusSans-Bold.otf", "LiberationSans-Bold.ttf"),
    "roman": ("NimbusSans-Regular.otf", "LiberationSans-Regular.ttf"),
    "italic": ("P052-Italic.otf", "LiberationSerif-Italic.ttf"),
}


@lru_cache(maxsize=6)
def plate(name):
    local = ROOT / "plates" / name
    path = local if local.exists() else ROOT.parent.parent / PLATES[name]
    with Image.open(path) as im:
        return im.convert("RGB")


@lru_cache(maxsize=192)
def typeface(family, px):
    dirs = [Path("/usr/share/fonts/opentype/urw-base35"), Path("/usr/share/fonts/truetype/liberation2"),
            Path("/usr/share/fonts/truetype/liberation"), Path("/Library/Fonts"),
            Path.home() / "Library/Fonts", Path("C:/Windows/Fonts")]
    if os.environ.get("PROOF_FONTS"):
        dirs.insert(0, Path(os.environ["PROOF_FONTS"]))
    for file in FONTS[family]:
        for folder in dirs:
            if (folder / file).is_file():
                return ImageFont.truetype(str(folder / file), px)
    raise FileNotFoundError(f"Install {FONTS[family][0]} or set PROOF_FONTS")


def ease(frame, first, last):
    t = max(0., min(1., (frame - first) / (last - first)))
    return t * t * (3. - 2. * t)


def mix(a, b, t):
    return a + (b - a) * t


class Sheet:
    def __init__(self, width, height, design_width, ground):
        self.image = Image.new("RGB", (width, height), ground)
        self.draw = ImageDraw.Draw(self.image)
        self.s = width / design_width
        self.w, self.h = design_width, height / self.s

    def xy(self, x, y):
        return (round(x * self.s), round(y * self.s))

    def label(self, x, baseline, text, size, colour=INK, family="display"):
        self.draw.text(self.xy(x, baseline), text, fill=colour,
                       font=typeface(family, max(1, round(size * self.s))), anchor="ls")

    def poly(self, points, colour):
        self.draw.polygon([self.xy(x, y) for x, y in points], fill=colour)

    def rect(self, x0, y0, x1, y1, colour):
        self.draw.rectangle((self.xy(x0, y0), self.xy(x1, y1)), fill=colour)

    def photo(self, name, x, y, width, height):
        size = self.xy(width, height)
        if min(size) > 0:
            self.image.paste(raster(name, *size), self.xy(x, y))


@lru_cache(maxsize=9)
def raster(name, width, height):
    return plate(name).resize((width, height), Image.Resampling.LANCZOS)


@lru_cache(maxsize=3)
def acetate_crop(width, height):
    # The original plate's diagonal red contact edge intersects the lower mask.
    im = plate("acetate.jpg")
    h = im.height * .90
    w = h * width / height
    left = max(0, min(im.width - w, im.width * .535 - w / 2))
    return im.resize((width, height), Image.Resampling.LANCZOS, box=(left, 0, left+w, h))


def spread(c, spine, y, pw, ph, turn):
    """A single hinged leaf: its reverse becomes the cover when it crosses the spine."""
    if turn <= 0:
        c.photo("issue-p10.webp", spine-pw, y, pw, ph)
        c.photo("issue-p11.webp", spine, y, pw, ph)
        return
    if turn >= 1:
        c.rect(spine + 2, y + 4, spine + pw + 4, y + ph + 5, DARK_RED)
        c.rect(spine + 1, y + 1, spine + pw + 2, y + ph + 2, "#d2c7b2")
        c.photo("issue-cover.webp", spine, y, pw, ph)
        return
    # Stationary right leaf. The turning face is projected as a sheared plane;
    # the spine is pinned, while the free edge rises at mid-turn.
    c.photo("issue-p11.webp", spine, y, pw, ph)
    angle = math.pi * turn
    dx = -pw * math.cos(angle)
    lift = ph * .065 * math.sin(angle)
    face = "issue-p10.webp" if dx < 0 else "issue-cover.webp"
    source = plate(face)
    outw, outh = c.xy(abs(dx), ph + lift)
    if outw < 2:
        x, py = c.xy(spine, y)
        c.draw.line((x, py, x, round(py+ph*c.s)), fill=BONE, width=max(1,round(2*c.s)))
        return
    lpx = lift * c.s
    phpx = ph * c.s
    # On the left face only the outer (left) edge is lifted, and vice versa.
    coefficient = lpx/outw if dx < 0 else -lpx/outw
    y_intercept = 0 if dx < 0 else lpx
    inverse = (source.width / outw, 0, 0,
               -coefficient*source.height/phpx, source.height/phpx, -y_intercept*source.height/phpx)
    projected = source.transform((outw, outh), Image.Transform.AFFINE, inverse,
                                 Image.Resampling.BICUBIC, fillcolor=(0, 0, 0))
    if turn > .5:
        projected = Image.blend(projected, Image.new("RGB", projected.size, INK),
                                .36 * math.sin(angle)**2)
    mask = Image.new("L", (outw, outh), 0)
    heretop = (0 if dx < 0 else lpx, lpx if dx < 0 else 0)
    ImageDraw.Draw(mask).polygon([(0,heretop[0]),(outw,heretop[1]),
                                  (outw,heretop[1]+phpx),(0,heretop[0]+phpx)],fill=255)
    c.image.paste(projected, c.xy(spine + min(dx,0), y-lift), mask)


def launch(c, frame):
    if frame < 66:
        top = c.h * .73
        advance = ease(frame, 37, 66)
        end_l, end_r = mix(top, -3, advance), mix(top - 163, -170, advance)
        if end_l > 0:
            plate_h = c.xy(0,top)[1]
            c.image.paste(acetate_crop(c.image.width,plate_h), (0,0))
            c.poly([(0,end_l), (c.w,end_r), (c.w,c.h), (0,c.h)],RED)
        c.label(52, 1032, "Turn.", 155, INK, "italic")
        return
    closing = ease(frame, 145, 201)
    recenter = ease(frame, 201, 246)
    enter = ease(frame, 66, 88)
    pw = mix(300, 411, recenter)
    ph = pw * 1102 / 777
    cx = mix(344, 337 - pw / 2, recenter)
    y = mix(388, 270, recenter) + (1 - enter)*765
    if frame < 215:
        c.label(52, 1032, "Turn.", 155, INK, "italic")
    if frame >= 215:
        # A fixed baseline lets the call to action appear in the place the imperative occupied.
        reveal = ease(frame, 215, 246)
        c.label(57, 1000, "Read the issue.", 80, INK, "italic")
        if reveal < 1:
            c.rect(0, 918, 720 * (1-reveal), 1029, RED)
    spread(c,cx,y,pw,ph,closing)


def hermite(t, start, end, m0, m1):
    return (2*t**3-3*t*t+1)*start + (t**3-2*t*t+t)*m0 + (-2*t**3+3*t*t)*end + (t**3-t*t)*m1


def square(c, frame):
    bw = 287; bh = bw * 1102 / 777
    x, y = (c.w - bw)/2, 62
    c.rect(x+3, y+4, x+bw+5, y+bh+5, "#090a09")
    c.rect(x+2, y+2, x+bw+2, y+bh+2, "#948d7e")
    c.photo("issue-cover.webp", x, y, bw, bh)
    if frame <= 47:
        t = min(1.,max(0., (frame-18)/29))
        dx = hermite(t, 0, bw+5, 0, 29*10.0)
    else:
        t = min(1.,max(0., (frame-47)/22))
        dx = hermite(t,bw+5,c.w - x + 13,22*10.0,0)
    if frame < 69:
        left=x-3+dx; right=left+bw+6
        fy = y + bh * .535
        # The creased tail relaxes as the band slips off the fore edge.
        tab = 12*(1-ease(frame,18,47))
        c.poly([(left,fy),(right,fy),(right,fy+69),(left,fy+69)], RED)
        c.poly([(right,fy),(right+tab,fy-5),(right+tab,fy+62),(right,fy+69)],DARK_RED)
        for j in range(5):
            xx=right-12-j*5
            c.draw.line([c.xy(xx,fy+2),c.xy(xx,fy+66)],fill="#b93a25",width=max(1,round(c.s)))
    c.label(70, 580, "Read the issue.", 82, BONE, "italic")
    reveal=ease(frame,29,78)
    if reveal < 1:
        c.rect(64 + 610 * reveal, 486, c.w, 625, INK)


# Common near/far vertices define both neighbours at every turning crease.
# Cubic rails model the curl of the printed stock between those vertices.
def strip_surface(opening):
    neutral = [((23,8),(52,2)), ((56,41),(87,32)), ((16,62),(47,54)), ((40,96),(70,83))]
    tight = [((29,22),(56,15)), ((46,44),(73,36)), ((33,56),(60,48)), ((42,80),(69,72))]
    stations = [(tuple(mix(v,t,opening) for v,t in zip(a,c)),
                 tuple(mix(v,t,opening) for v,t in zip(b,d))) for (a,b),(c,d) in zip(neutral,tight)]
    return stations


def rail(start, end, bend, steps=23):
    x0,y0=start; x1,y1=end
    # Bow a plane around its normal. The same endpoints stay pinned at each crease.
    dx,dy=x1-x0,y1-y0; length=math.hypot(dx,dy)
    nx,ny=-dy/length,dx/length
    return [(mix(x0,x1,i/steps)+nx*bend*4*(i/steps)*(1-i/steps),
             mix(y0,y1,i/steps)+ny*bend*4*(i/steps)*(1-i/steps)) for i in range(steps+1)]


def strip(c, cx, cy, size, opening, mode):
    stations=strip_surface(opening)
    colours = [(RED,"#ad3724"),("#9b3021","#63241c"),(INK,"#655b50")]
    if mode=="reverse":
        colours=[(BONE,"#a99d87"),("#7d261b","#51231b"),(INK,"#978474")]
    def locate(p):
        return c.xy(cx + (p[0]-50)*size/100,cy+(p[1]-50)*size/100)
    # Draw every plane in the same order it passes the viewer on the flat cover.
    for i,bends in enumerate(((-3.8,-8.5),(2.3,3.2),(8.5,4.3))):
        a,b=stations[i];d,e=stations[i+1]
        near,far=rail(a,d,bends[0]),rail(b,e,bends[1])
        base,line=colours[i]
        c.draw.polygon([locate(p) for p in near+far[::-1]],fill=base)
        count = (23,14,20)[i] if mode=="reverse" else (17,11,13)[i]
        for j in range(1,count):
            t=j/count
            pts=[locate((mix(l[0],r[0],t),mix(l[1],r[1],t))) for l,r in zip(near,far)]
            c.draw.line(pts,fill=line,width=max(1,round(c.s*size/560)),joint="curve")


def loop(c, frame):
    # Position and velocity agree across the cut, including the two still shoulders.
    u=(1-math.cos(2*math.pi*(frame%96)/96))/2
    phase=u*u*(3-2*u)
    strip(c,295,283,462,phase,"normal")
    c.label(37,557,"PROOF.",29,INK)


def fold_poster(c, frame):
    # The title is printed on the ground; the turning strip passes in front.
    c.label(42,181,"Keep",143,INK)
    c.label(160,302,"the fold.",141,INK,"italic")
    opening=1-ease(frame,26,112)
    strip(c,376,608,658,opening,"reverse")
    c.label(42,907,"PROOF.",36,INK)


def type_intervals(c, frame):
    # Use a single live R throughout. Its left edge and baseline are the anchors.
    # The R enters an optically set word as the view pulls back.
    zoom=ease(frame,66,121)
    size=mix(670,224,zoom)
    baseline=mix(515,343,zoom)
    f=typeface("display",max(1,round(size*c.s)))
    glyphs="PROOF."
    increments=[f.getlength(ch)/c.s for ch in glyphs]
    spread=mix(18,-9,ease(frame,130,175))
    final_x=(c.w - sum(increments)-spread*(len(glyphs)-1))/2
    rx=mix(114,final_x+increments[0]+spread,zoom)
    dx=(1-ease(frame,14,57))*38;dy=-(1-ease(frame,14,57))*12
    if dx > .05:
        c.label(rx+dx,baseline+dy,"R",size,RED)
    c.label(rx,baseline,"R",size,INK)
    if zoom>0:
        # The companion characters slide into the same impression from the margins.
        x=rx-increments[0]-spread
        for i,ch in enumerate(glyphs):
            if i!=1:
                xoff=(-1 if i==0 else 1) * (1-zoom)*c.w
                c.label(x+xoff,baseline,ch,size,INK)
            x+=increments[i]+spread
    if frame<66:
        c.label(722,428,"Type",47,INK,"italic")
        c.label(722,482,"intervals",47,INK,"italic")


DESIGN_WIDTHS={"launch-story":720,"read-the-issue":720,"identity-loop":600,"type-intervals":960,"fold-poster":720}
GROUNDS={"launch-story":RED,"read-the-issue":INK,"identity-loop":BONE,"type-intervals":BONE,"fold-poster":RED}
SCENES={"launch-story":launch,"read-the-issue":square,"identity-loop":loop,"type-intervals":type_intervals,"fold-poster":fold_poster}


def short_frame(name, width, height, index):
    """Return the named adaptation at an integer 24 fps frame index, in RGB."""
    canvas=Sheet(width,height,DESIGN_WIDTHS[name],GROUNDS[name])
    SCENES[name](canvas,index)
    return canvas.image
