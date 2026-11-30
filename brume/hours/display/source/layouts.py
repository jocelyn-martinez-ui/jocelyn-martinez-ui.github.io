"""Native-pixel artwork for Borrowed hours. Text coordinates are baselines."""
INK, PAPER, SIGNAL, MULBERRY = "#151523", "#F5F4EE", "#D8F36A", "#392536"
QUIET = "#CDD0CF"
PRIMARY = {"300x250", "728x90", "300x600"}
EDITIONS = {"300x250":"plum","728x90":"amber","300x600":"ivory","320x50":"ivory",
            "336x280":"amber","160x600":"plum","970x250":"ivory"}
FORMATS = list(EDITIONS)

def field(name,x,y,w,h,color):
    return dict(kind="rect",name=name,x=x,y=y,w=w,h=h,color=color)

def type_(name,x,y,copy,font,size,color,tracking=0):
    return dict(kind="text",name=name,x=x,y=y,text=copy,font=font,size=size,color=color,tracking=tracking)

def photo(name,x,y,w,h,src,focus=(.5,.5),intro=None):
    return dict(kind="photo",name=name,x=x,y=y,w=w,h=h,src=src,focus=focus,intro=intro)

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
    lines=["Borrowed","hours."] if variant=="a" else ["Three","finishes."]
    title=" ".join(lines)
    if key=="300x250":
        return [field("Ink ground",0,0,w,h,INK),
            photo("Plum evening plate",0,0,300,157,"plates/hero",(.70,.59),"plates/evening"),
            field("Masthead strip",0,0,94,25,INK), brand(8,18,19,PAPER),
            field("Clock field",0,112,106,45,MULBERRY),time(9,146,"20:15",38,PAPER),
            headline(11,196,title,41,PAPER),meta(12,228,"PLUM GLASS",11,PAPER),
            *button(165,205,123,32)]
    if key=="728x90":
        return [field("Ink ground",0,0,w,h,INK),field("Masthead ground",0,0,108,90,PAPER),
            brand(10,42,29,INK),meta(11,65,"LIGHTING",11,INK),
            photo("Amber afternoon plate",108,0,171,90,"plates/afternoon",(.72,.58),"plates/shadow"),
            headline(296,46,title,45,PAPER),meta(297,70,"16:40  /  AMBER GLASS",11,SIGNAL),
            field("Action ground",567,0,161,90,SIGNAL),
            type_("Action label",581,51,"Compare finishes","sans",16,INK)]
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
        return [field("Paper ground",0,0,w,h,PAPER),brand(6,24,19,INK),meta(7,40,"07:10",10,INK),
            photo("Ivory miniature",72,0,63,50,"register/ivory-morning",(.50,.58)),
            headline(142,23,"Ivory at dawn.",22,INK),type_("Product",143,40,"Glass table light","sans",10.5,INK),
            field("Action ground",259,0,61,50,SIGNAL),type_("Action label",265,30,"Explore","sans",13,INK)]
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
