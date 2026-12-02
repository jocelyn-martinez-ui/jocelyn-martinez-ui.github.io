"""Native-pixel artwork for Borrowed hours. Text coordinates are baselines."""
from math import sin, pi, sqrt

INK, PAPER, SIGNAL, MULBERRY = "#151523", "#F5F4EE", "#D8F36A", "#392536"
QUIET = "#CDD0CF"
PRIMARY = {"300x250", "728x90", "300x600"}
MOTION = PRIMARY | {"320x50"}
EDITIONS = {"300x250":"plum","728x90":"amber","300x600":"ivory","320x50":"ivory",
            "336x280":"amber","160x600":"plum","970x250":"ivory"}
FORMATS = list(EDITIONS)

def field(name,x,y,w,h,color):
    return dict(kind="rect",name=name,x=x,y=y,w=w,h=h,color=color)

def type_(name,x,y,copy,font,size,color,tracking=0):
    return dict(kind="text",name=name,x=x,y=y,text=copy,font=font,size=size,color=color,tracking=tracking)

def photo(name,x,y,w,h,src,focus=(.5,.5),intro=None):
    return dict(kind="photo",name=name,x=x,y=y,w=w,h=h,src=src,focus=focus,intro=intro)

def register(name, x, y, width, height, finish, color, count=13):
    """An elliptical field of ribs interrupted at the edition's signature height."""
    band = {"ivory":.32, "amber":.51, "plum":.68}[finish]
    offset = width * .045
    segments = []
    for index in range(count):
        t = (index + .5) / count
        left = x + t * (width - offset)
        radius = .5 * sqrt(1 - (2*t - 1)**2)
        top, bottom = y + height*(.5-radius), y + height*(.5+radius)
        split, end = y + height*band, y + height*(band+.13)
        for a,b,move in [(top,min(bottom,split),0),
                         (max(top,split),min(bottom,end),offset),
                         (max(top,end),bottom,0)]:
            if b > a: segments.append((round(left+move,2),round(a,2),round(b,2)))
    return dict(kind="register", name=name, x=x, y=y, segments=segments,
                color=color, stroke=max(.75, width/(count*2.25)))

def plum_section():
    # A magnified rib field. Each independently drawn rib takes the same angled cut.
    left, top, width, height = 90, 0, 210, 159
    groups = [field("Plum optical study ground",left,top,width,height,"#542F43")]
    for name,color,stroke,highlight_offset in [
            ("Rib shadows","#362435",5.0,0), ("Light passing through glass","#BC8590",2.2,2.8),
            ("Bright edge","#F0C4BB",.9,4.4)]:
        segments = []
        for index in range(23):
            fraction = (index + .45) / 23
            x = left + width*(fraction**1.12) + highlight_offset
            if x >= left+width-2: continue
            rise = sin(pi*fraction)
            split = 41 + 58*fraction - 13*rise
            end = split + 22 + 6*rise
            middle = min(left+width-2, x+2+4*rise)
            segments.extend([(x,0,split),(middle,split,end),(x,end,height)])
        groups.append(dict(kind="register", name=name, x=left, y=top,
                           segments=segments, color=color, stroke=stroke))
    return groups

def brand(x,y,sz,color):
    return type_("BRUME wordmark",x,y,"BRUME","brand",sz,color,-sz*.072)

def time(x,y,copy,size,color):
    return type_("Local hour",x,y,copy,"clock",size,color,-size*.024)

def meta(x,y,copy,size,color):
    return type_("Edition caption",x,y,copy,"mono",size,color)

def headline(x,y,copy,size,color):
    return type_("Campaign headline",x,y,copy,"display",size,color,-size*.019)

def button(x,y,w,h,copy="Compare finishes"):
    # The whole unit has the same click target as this visible action.
    return [field("Action ground",x,y,w,h,SIGNAL),
            type_("Action label",x+10,y+h/2+4.5,copy,"sans",13,INK)]

def create(key, variant="a"):
    w,h=map(int,key.split("x"))
    lines=["Three","finishes."] if variant=="b" else ["Borrowed","hours."]
    title=" ".join(lines)
    if key=="300x250":
        image = [photo("Plum in the evening beam",90,0,210,159,"plates/hero",(.87,.62),
                       "plates/evening")]
        if variant=="c":
            image = plum_section()
        return [field("Warm paper",0,0,w,h,PAPER),
            field("Plum specimen margin",0,0,90,159,MULBERRY), *image,
            brand(10,25,21,PAPER),
            register("Plum light register",12,48,61,38,"plum","#E5B3BA"),
            meta(11,114,"PLUM",12,PAPER), time(10,145,"20:15",24,PAPER),
            headline(11,201,title,46,INK),
            type_("Product",13,233,"Glass table light","sans",14,INK),
            *button(159,212,130,31)]
    if key=="728x90":
        return [field("Warm paper",0,0,w,h,PAPER),
            photo("Amber table light",0,0,173,90,"plates/afternoon",(.73,.63)),
            photo("Ribbed foot / transmitted light",175,0,85,90,"plates/macro",(.65,.55),
                  "plates/shadow"),
            brand(276,27,22,INK),meta(364,25,"GLASS TABLE LIGHT",11,INK),
            headline(274,73,title,43,INK),
            meta(563,27,"AMBER  /  16:40",12,INK),
            field("Action ground",558,40,154,36,SIGNAL),
            type_("Action label",573,63,"Compare finishes","sans",15,INK)]
    if key=="300x600":
        return [field("Ink ground",0,0,w,h,INK),
            brand(16,37,31,PAPER),meta(237,32,"BR-02",12,SIGNAL),
            field("Header rule",16,51,268,1,"#60616A"),
            headline(13,119,lines[0],78,PAPER),headline(13,181,lines[1],78,PAPER),
            photo("Ivory morning plate",0,201,300,251,"plates/morning",(.17,.71),"plates/detail"),
            field("Hour ticket",0,407,143,45,SIGNAL),time(13,440,"07:10",38,INK),
            meta(17,478,"IVORY  /  MORNING",12,SIGNAL),
            type_("Sensory observation",16,509,"An opal dome holds the first","sans",17,PAPER),
            type_("Sensory observation",16,531,"window in its curve.","sans",17,PAPER),
            *button(16,550,139,35)]
    if key=="320x50":
        return [field("Warm paper",0,0,w,h,PAPER),
            photo("Ivory / matched room",0,0,63,50,"register/ivory-morning",(.50,.58),
                  "register/ivory-afternoon"),
            brand(71,22,19,INK),
            register("Ivory light register",139,9,23,12,"ivory","#54584F",8),
            type_("Product",71,40,"Ivory glass table light","sans",12.5,INK),
            field("Action ground",205,0,115,50,SIGNAL),
            type_("Action label",212,30,"Compare finishes","sans",12.3,INK)]
    if key=="336x280":
        return [field("Paper ground",0,0,w,h,PAPER),brand(13,29,25,INK),meta(258,24,"16:40",14,INK),
            photo("Amber in a window recess",0,40,158,205,"plates/afternoon",(.68,.61)),
            meta(171,65,"AMBER  /  BR-03",11,INK),
            headline(169,114,"A longer",37,INK),headline(169,146,"shadow.",37,INK),
            type_("Observation",171,182,"Honey gathers","sans",15,INK),
            type_("Observation",171,202,"at the rim.","sans",15,INK),
            field("Edition ground",0,245,158,35,INK),meta(10,267,"BORROWED HOURS",11,PAPER),
            *button(158,245,178,35)]
    if key=="160x600":
        return [field("Mulberry ground",0,0,w,h,MULBERRY),brand(11,32,26,PAPER),
            meta(12,64,"BR-01  /  PLUM",11,SIGNAL),
            headline(9,126,"Night",66,PAPER),headline(9,179,"light.",66,PAPER),
            photo("Plum portrait",0,202,160,241,"plates/hero",(.855,.66)),
            time(9,490,"20:15",54,PAPER),
            type_("Observation",12,517,"A wine-dark dome.","sans",13,PAPER),
            type_("Observation",12,536,"A lit edge.","sans",13,PAPER),
            *button(10,554,140,35)]
    if key=="970x250":
        return [field("Ink ground",0,0,w,h,INK),brand(16,34,29,PAPER),
            headline(13,105,"Borrowed",71,PAPER),headline(13,160,"hours.",71,PAPER),
            type_("Product",17,186,"One table light. Three finishes.","sans",15,PAPER),
            *button(17,204,136,33),
            photo("Ivory in morning light",282,0,215,205,"plates/morning",(.125,.66)),
            photo("Amber in afternoon light",499,0,237,205,"plates/afternoon",(.69,.60)),
            photo("Plum in evening light",738,0,232,205,"plates/hero",(.86,.63)),
            time(291,237,"07:10",29,SIGNAL),meta(405,235,"IVORY",13,PAPER),
            time(509,237,"16:40",29,SIGNAL),meta(637,235,"AMBER",13,PAPER),
            time(748,237,"20:15",29,SIGNAL),meta(892,235,"PLUM",13,PAPER)]
    raise ValueError(key)
