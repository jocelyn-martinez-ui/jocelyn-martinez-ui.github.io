#!/usr/bin/env python3
"""Build VERDANT HOUR's self-contained editable SVG identity and applications.

Run from either the portfolio checkout or the standalone brand kit. Photographs
are original AI-generated unbranded scenes. Typography and labels remain live
SVG text. Raster previews are generated separately with render_previews.py.
"""
from pathlib import Path
import base64
import html
import json

PROJECT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT/'assets'
FONT_ROOT = PROJECT.parent/'assets'/'fonts'
if not (FONT_ROOT/'0aa0ffe3a23ad8fb.woff2').exists():
    FONT_ROOT = PROJECT/'fonts'
FOREST='#263F31'; SAGE='#A4AB8C'; PAPER='#F1E9DA'; CLAY='#B56845'; OCHRE='#C2A66E'
SERIF='Newsreader,Georgia,serif'; SANS="'DM Sans',Arial,sans-serif"
VARIANTS=[
    {'id':'dawn','name':'Dawn','descriptor':['Citrus &','green tea'],'edition':'THE MORNING EDITION','line':['First light.','Fresh page.'],'accent':OCHRE,'ink':FOREST,'prompt':'What deserves your attention today?'},
    {'id':'noon','name':'Noon','descriptor':['Garden','mint'],'edition':'THE MIDDAY EDITION','line':['A moment','in the middle.'],'accent':SAGE,'ink':FOREST,'prompt':'What can you make more room for?'},
    {'id':'dusk','name':'Dusk','descriptor':['Spiced','rooibos'],'edition':'THE EVENING EDITION','line':['Close the day','gently.'],'accent':CLAY,'ink':PAPER,'prompt':'What would you like to carry into tomorrow?'}
]
def b64(path,mime): return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
FONT_CSS=''.join([
    "@font-face{font-family:Newsreader;font-style:normal;font-weight:100 900;src:url('"+b64(FONT_ROOT/'0aa0ffe3a23ad8fb.woff2','font/woff2')+"') format('woff2');}",
    "@font-face{font-family:Newsreader;font-style:italic;font-weight:100 900;src:url('"+b64(FONT_ROOT/'38d7d7c69927c40b.woff2','font/woff2')+"') format('woff2');}",
    "@font-face{font-family:'DM Sans';font-style:normal;font-weight:100 900;src:url('"+b64(FONT_ROOT/'713ca32c3c8b2ada.woff2','font/woff2')+"') format('woff2');}",
    'text{font-kerning:normal;font-optical-sizing:none;text-rendering:geometricPrecision;}'
])
PHOTOS={n:b64(ASSETS/(n+'-photo.jpg'),'image/jpeg') for n in ['packs','ritual']}
SEQ=0

def rect(x,y,w,h,fill,stroke=None,sw=1,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" opacity="{opacity}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '')+'/>'
def line(x1,y1,x2,y2,c=FOREST,sw=1,opacity=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" opacity="{opacity}"/>'
def text(x,y,s,size=32,c=FOREST,font=SERIF,italic=False,anchor='start',spacing=0,weight=400):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{c}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}"'+(' font-style="italic"' if italic else '')+'>'+html.escape(s)+'</text>'
def label(x,y,s,size=28,c=FOREST,anchor='start',spacing=1.8):
    return text(x,y,s,size,c,SANS,anchor=anchor,spacing=spacing,weight=500)
def group(s,x=0,y=0,scale=1): return f'<g transform="translate({x} {y}) scale({scale})">{s}</g>'
def path(d,c=FOREST,sw=5,fill='none'):
    return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def mark(x,y,size,c=FOREST):
    # A closed leaf crossed by a measured vertical stem and three short veins.
    p=path('M128 24C193 92 193 164 128 232C63 164 63 92 128 24Z',c,7)
    p+=path('M128 54V206M128 104L101 82M128 138L158 112M128 172L98 146',c,6)
    return group(p,x,y,size/256)
def phase(x,y,size,which,c=FOREST):
    p=''
    if which=='dawn': p=path('M27 72H101M38 65A27 27 0 0 1 92 65M64 19V10M27 36L20 29M101 36L108 29',c,4)
    elif which=='noon':
        p=f'<circle cx="64" cy="64" r="27" fill="none" stroke="{c}" stroke-width="4"/>'
        p+=path('M64 12V3M64 116V125M12 64H3M116 64H125M27 27L20 20M101 27L108 20M27 101L20 108M101 101L108 108',c,4)
    else: p=path('M27 59H101M38 65A27 27 0 0 0 92 65M64 111V120M27 93L20 100M101 93L108 100',c,4)
    return group(p,x,y,size/128)
def wordmark(x,y,size=85,c=FOREST,anchor='start'):
    return text(x,y,'VERDANT',size,c,anchor=anchor,spacing=1.2)+text(x,y+size*1.02,'HOUR',size,c,anchor=anchor,spacing=1.2)
def photo(name,x,y,w,h,source=(0,0,1536,1024)):
    global SEQ;SEQ+=1
    sx,sy,sw,sh=source;sc=max(w/sw,h/sh)
    px=x-sx*sc+(w-sw*sc)/2;py=y-sy*sc+(h-sh*sc)/2
    clip=f'crop-{SEQ}'
    return f'<defs><clipPath id="{clip}" clipPathUnits="userSpaceOnUse">{rect(x,y,w,h,"white")}</clipPath></defs><g clip-path="url(#{clip})"><use xlink:href="#photo-{name}" transform="translate({px} {py}) scale({sc})"/></g>'
def svg(title,w,h,content,photos=()):
    definitions=''.join(f'<image id="photo-{n}" width="1536" height="1024" xlink:href="{PHOTOS[n]}"/>' for n in dict.fromkeys(photos))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(title)}</title><desc id="desc">VERDANT HOUR. A self-initiated fictional tea and journaling identity. Editable artwork and original AI-generated concept photography. No manufactured product or health outcome is represented.</desc>
<defs><style>{FONT_CSS if '<text ' in content else ''}</style>{definitions}</defs>{content}</svg>'''
MANIFEST=[]
def save(name,w,h,content,photos=(),title=None):
    ASSETS.mkdir(parents=True,exist_ok=True)
    (ASSETS/(name+'.svg')).write_text(svg(title or ('VERDANT HOUR — '+name.replace('-',' ')),w,h,content,photos),encoding='utf-8')
    MANIFEST.append({'file':name+'.svg','width':w,'height':h,'photos':list(photos),'text':'editable','external_references':False})

def label_art(v):
    a=[rect(0,0,600,1200,PAPER),rect(24,24,552,1152,'none',FOREST,1.4),mark(247,69,106)]
    a+=[wordmark(300,255,54,anchor='middle'),line(74,357,526,357,FOREST,1.5)]
    a+=[text(300,555,v['name'],151,anchor='middle'),text(300,671,v['descriptor'][0],46,anchor='middle'),text(300,727,v['descriptor'][1],46,anchor='middle')]
    a+=[rect(24,824,552,170,v['accent']),phase(55,857,97,v['id'],v['ink']),label(182,919,v['edition'],28,v['ink'],spacing=.5)]
    a+=[text(300,1068,v['line'][0],42,italic=True,anchor='middle'),text(300,1122,v['line'][1],42,italic=True,anchor='middle')]
    return ''.join(a)
LABEL_X=[214,646,1073]
def full_pack_scene():
    p=photo('packs',0,0,1536,1024)
    for x,v in zip(LABEL_X,VARIANTS): p+=group(label_art(v),x,270,.4)
    return p
def product(v,i):
    # Crop the authored photographic scene, not the raster source. The SVG
    # retains the entire original scene and editable label compositions.
    global SEQ;SEQ+=1
    ident=f'product-clip-{SEQ}';source_x=[105,540,965][i];scale=800/460
    return f'<defs><clipPath id="{ident}" clipPathUnits="userSpaceOnUse">{rect(0,0,800,1200,"white")}</clipPath></defs><g clip-path="url(#{ident})">'+group(full_pack_scene(),-source_x*scale,-155*scale,scale)+'</g>'

def kettle(x,y,size,c=FOREST):
    p=path('M50 78C30 96 28 166 44 190H168C183 165 184 118 164 95L199 80L191 58L155 80C129 60 75 60 50 78Z',c,5)
    p+=path('M55 81C48 12 159 8 165 81M82 55H133M104 54V43M47 190H168',c,5)
    return group(p,x,y,size/230)
def cup(x,y,size,c=FOREST):
    p=path('M43 78H161L152 173C136 197 71 197 53 173ZM164 91C219 79 215 155 157 151M34 210H179M78 26C99 39 65 53 87 64M121 20C143 36 108 48 130 64',c,5)
    return group(p,x,y,size/230)
def page_icon(x,y,size,c=FOREST):
    p=path('M46 29H181V213H46ZM76 73H152M76 104H152M76 135H136M76 166H118',c,5)
    return group(p,x,y,size/230)
PANELS=[
    ('prepare','Prepare',OCHRE,'01',kettle,['Choose a tea.','Set out a cup.','Make a little space.'],['A place to begin.']),
    ('pour','Pour',SAGE,'02',cup,['Let the making','be part of','the moment.'],['Take your time.']),
    ('notice','Notice',CLAY,'03',page_icon,['Take one small sip.','Write one honest line.'],['What deserves','attention today?'])
]
def panel(p):
    ident,name,accent,number,icon,copy,end=p
    a=[rect(0,0,600,1000,PAPER),rect(0,0,600,16,accent),label(54,82,'THE EVERYDAY RITUAL',26,spacing=2),label(546,82,number,26,anchor='end'),line(54,120,546,120,FOREST,1.3)]
    a+=[text(54,260,name,106),icon(185,319,230),label(54,618,'A SMALL INVITATION',24,spacing=1.6)]
    for i,s in enumerate(copy):a.append(text(54,687+i*49,s,35,font=SANS))
    for i,s in enumerate(end):a.append(text(54,896+i*49,s,43,italic=True))
    return ''.join(a)

def build():
    # Every flat label has one stable type hierarchy and one meaningful color band.
    for i,v in enumerate(VARIANTS):
        save('label-'+v['id'],600,1200,label_art(v))
        save('product-'+v['id'],800,1200,product(v,i),['packs'])

    hero=[rect(0,0,1600,1000,FOREST),rect(598,0,1002,1000,PAPER),mark(70,55,102,PAPER),label(78,216,'DAWN / NOON / DUSK',25,PAPER,spacing=3)]
    hero+=[wordmark(70,408,98,PAPER),line(78,621,513,621,OCHRE,1.5),text(78,728,'A small ritual.',58,PAPER,italic=True),text(78,797,'A fuller day.',58,PAPER,italic=True),label(78,933,'TEA & EVERYDAY RITUALS',24,PAPER,spacing=2)]
    hero+=[text(660,108,'Three moments.',58),text(660,173,'One daily practice.',61,italic=True),group(full_pack_scene(),598,230,1002/1536),label(675,949,'PREPARE',25,spacing=2),label(1072,949,'POUR',25,anchor='middle',spacing=2),label(1520,949,'NOTICE',25,anchor='end',spacing=2)]
    save('hero',1600,1000,''.join(hero),['packs'])

    packaging=group(full_pack_scene(),0,0,1600/1536)
    packaging+=label(65,80,'VERDANT HOUR / PACKAGING FAMILY',28,spacing=2)
    packaging+=rect(0,943,1600,157,FOREST)+text(65,1042,'Three moments. One system.',73,PAPER)+label(1535,1039,'DAWN / NOON / DUSK',26,PAPER,'end',2)
    save('packaging-family',1600,1100,packaging,['packs'])

    # A brand board with the exact wordmark, complete palette, type samples,
    # original photography and the three moment symbols used on the labels.
    board=[rect(0,0,1600,1600,PAPER),label(75,84,'VERDANT HOUR / THE IDENTITY',29,spacing=2),label(1525,84,'BOTANICAL TEA + DAILY PAGES',25,anchor='end',spacing=1.2),line(75,128,1525,128,FOREST,1.3)]
    board+=[rect(75,176,850,465,FOREST),mark(110,315,180,PAPER),wordmark(335,352,106,PAPER),text(340,558,'A small ritual. A fuller day.',37,PAPER,italic=True),photo('ritual',980,176,545,465),label(980,688,'WARM LIGHT / TACTILE MATERIALS',22,spacing=1)]
    palette=[('Forest',FOREST),('Sage',SAGE),('Parchment',PAPER),('Clay',CLAY),('Ochre',OCHRE)]
    board+=[label(75,728,'A PALETTE WITH A JOB TO DO',26,spacing=2)]
    for i,(name,c) in enumerate(palette):
        x=75+i*290;board+=[rect(x,769,290,113,c,FOREST if c==PAPER else None,.7),text(x,932,name,35),label(x,978,c,27,spacing=1)]
    board+=[line(75,1022,1525,1022,FOREST,1.2),label(75,1082,'TYPE HIERARCHY',26),text(75,1201,'Dawn',108),text(75,1273,'Citrus & green tea',47),text(75,1335,'First light. Fresh page.',42,italic=True),label(75,1440,'NEWSREADER / DISPLAY + ITALIC',25,spacing=1),label(75,1494,'DM SANS / FUNCTIONAL DETAILS',25,spacing=1)]
    board+=[line(825,1082,825,1510,FOREST,1,.35),label(902,1082,'THREE MOMENTS, CLEARLY CODED',25,spacing=1)]
    for i,v in enumerate(VARIANTS):
        x=900+i*214;board+=[phase(x+31,1137,132,v['id']),text(x+97,1340,v['name'],45,anchor='middle'),rect(x,1374,193,28,v['accent'])]
    board+=[text(902,1488,'The word and symbol always travel together.',27,font=SANS)]
    save('brand-board',1600,1600,''.join(board),['ritual'])

    # The three-panel guide is the second application; root owns the digital third.
    for p in PANELS: save('ritual-panel-'+p[0],600,1000,panel(p))
    flat=''.join(group(panel(p),600*i,0,1) for i,p in enumerate(PANELS))
    flat+=line(600,0,600,1000,FOREST,1,.22)+line(1200,0,1200,1000,FOREST,1,.22)
    save('ritual-guide-flat',1800,1000,flat)
    guide=[rect(0,0,1600,1100,FOREST),label(75,82,'THE EVERYDAY RITUAL',28,PAPER,spacing=2),text(75,186,'Prepare. Pour. Notice.',98,PAPER)]
    for i,p in enumerate(PANELS):
        x=75+i*495;guide+=[rect(x+9,273,460,766,'#182B20',opacity=.4),group(panel(p),x,264,460/600)]
    save('ritual-guide',1600,1100,''.join(guide))

    # Actual label hierarchy, not an abstract moodboard explanation.
    detail=[rect(0,0,1600,1100,PAPER),label(75,82,'THE PACKAGING SYSTEM',28,spacing=2),text(75,177,'A shared grid. Three moments.',88)]
    detail+=[group(label_art(VARIANTS[0]),90,255,.63)]
    for y in [427,605,706,844]: detail.append(line(496,y,594,y,FOREST,1.5,.6))
    detail+=[label(632,381,'FIXED / BRAND SIGNATURE',25,spacing=1.3),text(632,438,'A recognizable place to return.',47)]
    detail+=[label(632,540,'VARIABLE / MOMENT',25,spacing=1.3)]
    for i,v in enumerate(VARIANTS):
        x=632+i*298;detail+=[text(x,619,v['name'],72),rect(x,650,238,17,v['accent'])]
    detail+=[label(632,739,'VARIABLE / BLEND DIRECTION',25,spacing=1.3),text(632,803,'Citrus & green tea',32,font=SANS),text(956,803,'Garden mint',32,font=SANS),text(1250,803,'Spiced rooibos',32,font=SANS)]
    detail+=[label(632,897,'SHARED / THE EVERYDAY RITUAL',25,spacing=1.3),text(632,974,'Prepare. Pour. Notice.',65,italic=True),text(632,1042,'Color supports the name; it never replaces it.',29,font=SANS)]
    save('system-detail',1600,1100,''.join(detail))

    for reverse in [False,True]:
        c=PAPER if reverse else FOREST;suffix='-reversed' if reverse else ''
        save('wordmark'+suffix,1000,300,mark(23,46,190,c)+text(245,191,'VERDANT HOUR',83,c,spacing=1.4))
        save('mark'+suffix,256,256,mark(0,0,256,c))
    data={'project':'VERDANT HOUR','edition':'Three moments / revised identity','tagline':'A small ritual. A fuller day.','palette':dict(palette),'fonts':['Newsreader','DM Sans'],'ritual':['Prepare','Pour','Notice'],'variants':VARIANTS,'assets':MANIFEST,'scope':'Self-initiated fictional brand concept; original AI-generated blank product scenes; editable authored labels and typography; no health efficacy, client, research, commercial or manufacturing claims.'}
    (ASSETS/'ASSET_MANIFEST.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(MANIFEST,indent=2))

if __name__=='__main__':build()
