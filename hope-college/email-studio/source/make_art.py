"""Editable layered SVG illustrations and 2x PNG email fallbacks. Requires Inkscape + Pillow."""
import subprocess
from html import escape
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
N, O, P, S, B, W = "#002244", "#F46A1F", "#FAF8F1", "#D5E3E6", "#5482AB", "#FFFFFF"


def path(d, fill="none", stroke="none", width=1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def line(x1,y1,x2,y2,c=N,w=1):
    return path(f"M{x1} {y1}L{x2} {y2}",stroke=c,width=w)


def rect(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def circle(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def g(parts, transform=""):
    return f'<g transform="{transform}">' + "".join(parts) + '</g>'


def layer(name, parts):
    return f'<g id="{name.replace(" ","-")}" inkscape:groupmode="layer" inkscape:label="{name}">{"".join(parts)}</g>'


def book(x,y,scale=1,paper=P,crease=N):
    # Facing leaves meet at the gutter; three contours below show the depth of the page block.
    parts = [path("M-108 3 Q-56 -17 0 13 Q53 -17 107 4 L101 28 Q49 8 0 36 Q-53 8 -104 27 Z",N),
             path("M-105 -1 Q-55 -20 0 9 Q53 -20 105 -1 L101 20 Q49 5 0 29 Q-53 4 -102 20 Z",paper,N,1.4),
             path("M-96 -12 Q-47 -32 0 8 Q46 -35 97 -13 L100 15 Q48 0 0 25 Q-51 0 -100 15 Z",paper,N,1.5),
             path("M0 8 L0 25",stroke=crease,width=1.2)]
    for i in range(3):
        y_i=-7+i*5
        parts += [path(f"M-86 {y_i} Q-51 {y_i-12} -15 {y_i+12}",stroke=B,width=.85),
                  path(f"M14 {y_i+12} Q50 {y_i-12} 84 {y_i}",stroke=B,width=.85)]
    return g(parts, f"translate({x} {y}) scale({scale})")


def envelope(x,y,scale=1,open_=True):
    parts=[]
    if open_:
        parts += [path("M-70 -21 L0 -69 L71 -21 L0 1 Z", S,N,1.5),
                  path("M-50 -29 L42 -47 L47 5 L-43 20 Z", O,N,1.5),
                  line(-34,-21,24,-32,N,1.2),line(-32,-14,7,-21,N,1.2),
                  path("M-70 -22 L0 7 L71 -22 L69 44 L-68 44 Z", P,N,1.5),
                  path("M-68 44 L-14 -1 M12 -1 L69 44",stroke=N,width=1.3)]
    else:
        parts += [path("M-70 -28 L70 -28 L70 40 L-70 40Z", N), path("M-70 -28 L0 12 L70 -28 M-70 40 L-16 2 M18 2 L70 40",stroke=S,width=1.6)]
    return g(parts,f"translate({x} {y}) scale({scale})")


def pencil(x,y,angle=0):
    return g([path("M0 0L84 0L94 3L84 6H0Z",O,N,1.2),line(10,3,81,3,N,.8),line(83,0,83,6,N,1),path("M89 1.5L95 3L89 4.5Z",N)],f"translate({x} {y}) rotate({angle})")


def launch():
    background=[rect(0,0,600,152,S),circle(476,64,91,O),path("M0 128L600 77V152H0Z",P),path("M0 145L600 94",stroke=N,width=1)]
    details=[path("M-13 107L210 34 L217 38 L-6 115 Z",N),path("M-12 116L210 43",stroke=B,width=.85)]
    # Tall, turning leaves, building into the same gutter as the spread underneath.
    shapes=[book(340,103,1.78)]
    for i in range(9):
        shapes.append(path(f"M340 118 Q{304-i*2.3} {47-i*3} {249-i*4.7} {19+i*1.9} Q{281-i*3} {77+i*.9} 340 118Z", P,N,1.2))
    shapes += [path("M340 118 Q332 53 342 5 Q347 50 340 118Z",P,N,1.6),pencil(462,105,-12)]
    return background,details,shapes


def scholarships():
    bg=[rect(0,0,600,152,P),rect(0,129,600,23,S),line(0,129,600,129,N,1.4)]
    frame=[rect(58,-15,191,128,N),rect(63,-11,181,119,P),rect(80,-2,147,90,S),
           path("M80 73L109 27L156 53L191 8L227 46V88H80Z",N),circle(137,16,23,O),
           path("M80 82 Q115 55 154 76T227 69",stroke=P,width=1.5),
           rect(270,63,54,31,N),rect(271,63,52,29,P)]
    for i,x2 in enumerate([311,300,315,304]):
        frame.append(line(277,69+i*4,x2,69+i*4,N,1))
    return bg,frame,[book(451,119,.82),pencil(485,143,0)]


def giving_day():
    bg=[rect(0,0,600,152,S),circle(556,-17,115,O),rect(0,135,600,17,P),line(0,136,600,136,N,1)]
    archs=[]
    for x,w in [(73,109),(246,113),(426,109)]:
        archs += [path(f"M{x} 135V67a{w/2} {w/2} 0 0 1 {w} 0v68Z",N),
                  path(f"M{x+12} 135V67a{(w-24)/2} {(w-24)/2} 0 0 1 {w-24} 0v68Z",P)]
        for n in [5,7]:
            archs.append(path(f"M{x+n} 134V66a{(w-n*2)/2} {(w-n*2)/2} 0 0 1 {w-n*2} 0",stroke=S,width=.75))
    objects=[book(127,102,.36),
             path("M274 83L285 65H301L315 83Z",O,N,1.3),line(294,83,294,118,N,2),path("M281 118Q294 111 306 118Z",N),
             path("M452 129L471 64L498 130 M475 73L485 131",stroke=N,width=2),
             path("M457 68L492 68L499 107H450Z",S,N,1.2),path("M455 102L478 78L493 101Z",O,N,1)]
    return bg,archs,objects


def reminder():
    bg=[rect(0,0,600,152,N),path("M0 151L600 98V152H0Z",B),circle(500,-21,108,O)]
    slips=[]
    for i in range(5):
        x,y=66+13*i,73-5*i
        slips.extend([path(f"M{x} {y}l164 -29 15 64 -164 29Z",P,N,1.4),
                      line(x+16,y+15,x+127,y-5,N,1),line(x+17,y+21,x+98,y+7,B,.9)])
    clock=[circle(414,81,57,N),circle(414,78,55,P),circle(414,78,48,S)]
    import math
    for i in range(12):
        a=i*math.pi/6
        clock.append(line(414+math.sin(a)*41,78-math.cos(a)*41,414+math.sin(a)*45,78-math.cos(a)*45,N,1.2))
    clock.extend([path("M414 45V78L440 92",stroke=N,width=3),circle(414,78,3.7,O)])
    return bg,slips,clock


def year_end():
    bg=[rect(0,0,600,152,S),path("M0 21 L600 136 V152H0Z",P),line(0,23,600,138,N,.9)]
    paper=[g([rect(0,0,170,108,P),path("M0 0H170V108H0Z",stroke=N,width=1.5),
              rect(16,15,43,4,O),path("M16 30H108M16 38H138M16 46H137M16 54H101 M16 67H131M16 75H119",stroke=N,width=1.3),
              path("M2 91L168 86",stroke=B,width=.9)],"translate(113 32) rotate(-14)")]
    pieces=[envelope(365,82,1.07,False),
            g([rect(0,0,39,49,P),rect(4,4,31,41,O),circle(19,25,10,P),line(3,1,37,1,N,1)],"translate(438 41) rotate(8)"),
            pencil(451,113,-14)]
    return bg,paper,pieces


def alumni():
    bg=[rect(0,0,600,152,S),rect(0,125,600,27,P),line(0,124,600,124,N,1)]
    scene=[path("M230 123V64A76 76 0 0 1 382 64V123Z",N),
           path("M239 122V64A67 67 0 0 1 373 64V122Z",P),
           path("M240 83Q269 66 300 80T372 71V122H239Z",S),
           path("M241 96Q282 79 316 88T371 85V121H240Z",B),
           circle(335,38,15,O),
           path("M302 -2V122 M240 64H373",stroke=N,width=3)]
    extra=[book(191,120,.75),pencil(372,132,-8),rect(37,132,72,3,N),rect(41,136,68,4,O)]
    return bg,scene,extra


def thank_you():
    bg=[rect(0,0,600,152,P),circle(495,52,114,S),path("M0 135Q167 105 338 129T600 114",stroke=N,width=1)]
    leaves=[]
    for i in range(5):
        leaves.append(path(f"M{59+i*3} 141Q{79+i*10} {62+i*4} {152+i*9} {32+i*5} Q{126+i*8} {78+i*3} {59+i*3} 141Z",S,N,1))
    card=envelope(337,92,1.18)
    post=[]
    for i in range(4):
        post.append(path(f"M420 {60+i*6} Q432 {52+i*6} 446 {60+i*6} T472 {60+i*6}",stroke=N,width=1))
    return bg,leaves,[card,*post]


def monthly():
    bg=[rect(0,0,600,152,N),circle(486,1,99,O),rect(0,126,600,26,S),line(0,127,600,127,P,2)]
    books=[]
    heights=[75,78,88,80,92,95,91,100,90,85,100,90]
    for i,h in enumerate(heights):
        x=88+i*34
        body=O if i==0 else [P,S,B][i%3]
        books += [path(f"M{x} 126L{x-1} {126-h} L{x+21} {126-h-3}L{x+23} 126Z",body,N,1.3),
                  line(x+4,126-h+9,x+17,126-h+7,N,1),line(x+5,117,x+17,117,N,1),
                  line(x+5,113,x+17,113,N,.7)]
    return bg,[],books


def main():
    # The editable vector alternates have their own subjects and naming order.
    illustrations = [
        ('launch', launch, 'An open book, its pages fanning across a reading table.'),
        ('scholarships', scholarships, 'A framed print and a museum label alongside an open museum notebook.'),
        ('giving-day', giving_day, 'Three open doorways lead to books, a desk lamp and an easel.'),
        ('reminder', reminder, 'A stack of paper slips next to an afternoon clock.'),
        ('year-end', year_end, 'An unfolded letter with a dark blue envelope and an orange postage mark.'),
        ('alumni', alumni, 'A campus notebook below an arched window looking out on a field.'),
        ('thank-you', thank_you, 'An open envelope with a folded orange note inside.'),
        ('monthly', monthly, 'Twelve slim books on a shelf with the first volume picked out in orange.'),
    ]
    for slug, make, description in illustrations:
        b,d,a=make()
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
               'width="1200" height="304" viewBox="0 0 600 152"><title>' + escape(description) + '</title>' +
               layer("Ground",b) + layer("Setting",d) + layer("Subject",a) + '</svg>')
        svg=svg.replace("http://www.inkscape.org/namespaces/inkscape","http://www.inkscape.org/namespaces/inkscape")
        source=ROOT/"assets"/(slug + ".svg")
        dest=source.with_suffix(".png")
        source.write_text(svg + "\n")
        subprocess.run(["inkscape",str(source),"--export-type=png","--export-filename="+str(dest)],check=True,stdout=subprocess.DEVNULL)
        with Image.open(dest) as img:
            out=img.convert("RGB").quantize(colors=96)
            out.save(dest,optimize=True)
    print(f"Rendered {len(illustrations)} vector masters and 2x email PNGs.")


if __name__=="__main__":
    main()
