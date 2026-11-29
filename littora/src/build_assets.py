#!/usr/bin/env python3
"""Rebuild LITTORA's editable, self-contained SVG masters (standard library only).

Optional arguments select individual SVG filenames; without them all are rebuilt.
Photography is embedded unchanged. Important type and every graphic are live SVG.
"""
from pathlib import Path
from html import escape
import base64
import sys

BASE=Path(__file__).resolve().parents[1]
A=BASE/'assets'
F=A/'fonts'
ONLY=set(sys.argv[1:])
TEAL='#214E54'; SHELL='#F3EEE5'; SAND='#D7C5AF'; MIST='#9CAFAE'; INK='#2C3937'; PAPER='#FCFAF6'

def data(path,mime):return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
FONT_CSS=''.join([
 '@font-face{font-family:"Littora Serif";font-style:normal;font-weight:300 700;src:url("'+data(F/'d9ec821052ff94a7.woff2','font/woff2')+'") format("woff2");}',
 '@font-face{font-family:"Littora Serif";font-style:italic;font-weight:400;src:url("'+data(F/'5128fdadd428a9c2.woff2','font/woff2')+'") format("woff2");}',
 '@font-face{font-family:"Littora Sans";font-style:normal;font-weight:100 900;src:url("'+data(F/'713ca32c3c8b2ada.woff2','font/woff2')+'") format("woff2");}'
])
PHOTO={name:data(A/(name+'-source.jpg'),'image/jpeg') for name in ['coast','materials']}

def R(x,y,w,h,c,stroke=None,sw=1):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '')+'/>'
def L(x1,y1,x2,y2,c=TEAL,sw=1.5,opacity=1):
 return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" opacity="{opacity}"/>'
def T(x,y,s,size=32,c=INK,serif=False,italic=False,anchor='start',track=0,weight=400):
 return f'<text x="{x}" y="{y}" fill="{c}" font-family="{"Littora Serif" if serif else "Littora Sans"}" font-size="{size}" font-style="{"italic" if italic else "normal"}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{track}">{escape(s)}</text>'
def P(x,y,ss,size=32,c=INK,serif=False,italic=False,leading=None,anchor='start',track=0):
 return ''.join(T(x,y+i*(leading or size*1.4),s,size,c,serif,italic,anchor,track) for i,s in enumerate(ss))
def pic(name,x,y,w,h,align='xMidYMid'):
 return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" overflow="hidden"><image width="{w}" height="{h}" xlink:href="{PHOTO[name]}" preserveAspectRatio="{align} slice"/></svg>'
def group(content,x=0,y=0,scale=1):return f'<g transform="translate({x} {y}) scale({scale})">'+''.join(content)+'</g>'
def horizon(x,y,w,c=TEAL,sw=1.7):return L(x,y,x+w,y,c,sw)
def mark(x,y,scale=1,c=TEAL):
 return f'<g transform="translate({x} {y}) scale({scale})" stroke="{c}" stroke-width="2.4" fill="none" stroke-linecap="round"><path d="M-58 0 C-47 -51 47 -51 58 0"/><path d="M-89 0 H89"/><path d="M-52 19 C-27 8 -8 8 16 19 C34 28 45 28 59 19"/></g>'
def word(x,y,size=110,c=TEAL,anchor='middle',track=10):return T(x,y,'LITTORA',size,c,True,False,anchor,track)
def label(x,y,s,c=TEAL,anchor='start'):return T(x,y,s.upper(),28,c,False,False,anchor,1.7)
def arrow(x,y,direction='right',size=64,c=TEAL):
 sign=1 if direction=='right' else -1
 return f'<g transform="translate({x} {y}) scale({sign} 1)" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="square"><path d="M{-size/2} 0 H{size/2} M{size/2-22} -22 L{size/2} 0 L{size/2-22} 22"/></g>'
def sheet(name,w,h,parts,title,desc,bg=None):
 if ONLY and name not in ONLY:return
 body=(R(0,0,w,h,bg) if bg else '')+''.join(parts)
 style=FONT_CSS if '<text ' in body else ''
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><style>{style}</style><filter id="paper-shadow" x="-20%" y="-20%" width="150%" height="150%"><feDropShadow dx="8" dy="12" stdDeviation="10" flood-color="#263532" flood-opacity=".11"/></filter></defs>{body}</svg>'
 tmp=A/(name+'.tmp');tmp.write_text(svg,encoding='utf-8');tmp.replace(A/name)
 print(name,w,h)

# Identity masters, light and reversed. The thin rule is also used on every application.
for suffix,colour in [('',TEAL),('-reversed',SHELL)]:
 sheet('wordmark'+suffix+'.svg',1000,280,[mark(500,65,.8,colour),word(500,217,130,colour,track=17)],'LITTORA wordmark','Editable serif wordmark and optical horizon/tide symbol.')
 sheet('mark'+suffix+'.svg',256,256,[mark(128,128,1.25,colour)],'LITTORA horizon mark','An original horizon arc, a level rule and a quiet tidal curve.')

# A complete invitation. The rule separates the expressive invitation from practical copy.
INV=[mark(450,132,1.0),word(450,282,104,track=13),label(450,349,'Coastal creative retreats',anchor='middle'),
 P(450,547,['A little closer','to quiet.'],105,TEAL,True,True,116,'middle'),horizon(90,755,720),
 P(90,838,['A day for writing, making,','and noticing what is here.'],37,TEAL,False,False,54),
 P(90,1026,['Bring a notebook. Bring your curiosity.','We will leave room for the rest.'],30,TEAL,False,False,45),
 T(90,1150,'AN INVITATION FROM LITTORA',23,TEAL,False,False,'start',2)]
sheet('invitation.svg',900,1200,INV,'LITTORA invitation','A self-initiated invitation master. Expressive headline above a horizon rule; useful introductory information below.',SHELL)

SCHEDULE=[word(82,137,82,anchor='start',track=9),T(82,230,'A day by the water.',72,TEAL,True,True),
 T(82,290,'Illustrative retreat programme',28,TEAL),horizon(82,348,736)]
for y,time,title,detail in [(435,'09:00','Arrive + settle','Meet at the welcome table.'),(580,'09:30','Shoreline notes','A slow walk and close observation.'),(725,'11:00','Make in the studio','Explore paper, marks, and found shapes.'),(870,'13:00','Pause for lunch','An unhurried break.'),(1015,'14:00','Keep what matters','Write, reflect, and share if you wish.')]:
 SCHEDULE += [T(82,y,time,32,TEAL),T(240,y,title,40,TEAL,True),T(240,y+46,detail,27,TEAL),L(240,y+78,818,y+78,TEAL,.8,.2)]
sheet('schedule.svg',900,1200,SCHEDULE,'LITTORA illustrative daily schedule','An editable fictional schedule with times, activity names and short arrival instructions. It is not an operating retreat schedule.',PAPER)

# Journal cover: the horizon is a real boundary between the identity and the personal title.
COVER=[mark(450,150,1.1),word(450,296,106,track=15),label(450,364,'A coastal field journal',anchor='middle'),horizon(86,438,728),
 P(450,654,['Keep what','stays with you.'],98,TEAL,True,True,111,'middle'),
 T(86,1040,'NAME',24,TEAL,False,False,'start',2),L(188,1040,814,1040,TEAL,1,.5),T(450,1150,'A LITTLE CLOSER TO QUIET.',25,TEAL,False,False,'middle',2)]
sheet('journal-cover.svg',900,1200,COVER,'LITTORA journal cover','Editable journal cover with horizon rule, personal name line and the title Keep what stays with you.',SHELL)

# New photographic hero. The exact editable artwork follows the photographed paper planes.
hero=[pic('materials',0,-33.333,1600,1066.667)]
book_print=[mark(450,190,.85),word(450,340,100,track=13),horizon(90,430,720),P(450,650,['Keep what','stays with you.'],90,TEAL,True,True,105,'middle'),T(450,1050,'A COASTAL FIELD JOURNAL',24,TEAL,False,False,'middle',2.4)]
invite_print=[mark(360,165,.7),word(360,315,84,track=10),P(360,610,['A little','closer','to quiet.'],100,TEAL,True,True,115,'middle'),horizon(80,1030,560),P(80,1110,['Writing. Making.','Unhurried days.'],33,TEAL,False,False,52)]
hero += [f'<g transform="translate(0 -33.333) scale(1.0416667)"><g transform="matrix(.67444 -.08111 .08 .71333 736 104)">'+''.join(book_print)+'</g><g transform="matrix(.41528 -.07222 .08472 .44236 226 296)">'+''.join(invite_print)+'</g></g>']
sheet('hero.svg',1600,1000,hero,'LITTORA — a little closer to quiet','Original concept stationery on limestone. Exact editable Littora typography is placed on the notebook and invitation; the photograph is AI-generated.')

# A restrained, varied identity board, with proof of the rule rather than decorative filler.
board=[label(64,62,'LITTORA / Coastal creative retreats'),horizon(64,92,1472,TEAL,1),
 R(64,132,948,354,PAPER),mark(538,244,.85),word(538,390,131,track=18),
 R(1044,132,492,354,TEAL),mark(1290,270,1.65,SHELL),label(1290,428,'The horizon mark',SHELL,'middle'),
 pic('coast',64,526,640,626),label(752,565,'Cormorant Garamond'),P(752,690,['Open space.','Clear intent.'],101,TEAL,True,False,111),
 label(752,959,'DM Sans / Information'),horizon(752,1002,784),T(752,1070,'09:30',35,TEAL),T(922,1070,'Shoreline notes',39,TEAL,True),T(922,1120,'A slow walk and close observation.',28,TEAL),
 T(64,1257,'A horizon to return to.',61,TEAL,True,True),T(752,1254,'Invitation · arrival · making · keepsake',29,TEAL)]
for i,(name,colour) in enumerate([('Tidal teal',TEAL),('Shell',SHELL),('Sand',SAND),('Mist',MIST),('Ink',INK)]):
 x=64+i*298
 board += [R(x,1324,274,130,colour,TEAL if colour==SHELL else None,.5),T(x,1501,name,31,TEAL),T(x,1547,colour,27,TEAL)]
sheet('brand-board.svg',1600,1600,board,'LITTORA identity system','Primary and reversed identity, mineral coastal photography, live typography, an actual schedule hierarchy, and a five-color palette.',SHELL)

# Welcome presentation: flat, readable artwork demonstrates a practical set.
welcome=[label(70,72,'The first welcome'),T(1530,72,'INVITATION + PROGRAMME',26,TEAL,False,False,'end',1.3),
 '<g filter="url(#paper-shadow)">'+group([R(0,0,900,1200,SHELL)]+INV,110,142,.6)+'</g>',
 '<g filter="url(#paper-shadow)">'+group([R(0,0,900,1200,PAPER)]+SCHEDULE,950,142,.6)+'</g>',
 horizon(720,142,150),T(795,214,'One',46,TEAL,True,True,'middle'),T(795,270,'steady',46,TEAL,True,True,'middle'),T(795,326,'anchor.',46,TEAL,True,True,'middle'),
 T(70,953,'The invitation opens the story. The programme makes the day easy to follow.',30,TEAL)]
sheet('welcome-set.svg',1600,1000,welcome,'LITTORA welcome set','An invitation and a readable illustrative schedule use a shared horizon rule and typographic hierarchy.',SAND)

# Two useful, different interior spreads, supplied both flat and in presentation format.
spread1=[R(0,0,1800,1200,PAPER),L(900,0,900,1200,TEAL,1,.15),label(82,99,'Littora / Field notes'),label(982,99,'Observation'),horizon(82,173,736),horizon(982,173,736),
 T(82,323,'Arrive.',128,TEAL,True,True),P(82,420,['Write what you can hear.','Begin with the smallest sound.'],37,TEAL,False,False,54),
 T(982,323,'Look again.',116,TEAL,True,True),P(982,420,['Give each space a word,','a sketch, or a small detail.'],37,TEAL,False,False,54)]
for y in [573,657,741,825,909,993]:spread1 += [L(82,y,818,y,TEAL,1,.24)]
for x,y,title in [(982,550,'A colour'),(1368,550,'A line'),(982,834,'A texture'),(1368,834,'A movement')]:
 spread1 += [T(x,y,title,34,TEAL,True),R(x,y+35,350,210,'none',MIST,1)]
spread1 += [T(82,1120,'Stay with the ordinary.',32,TEAL,True,True),T(1718,1120,'There is enough here.',32,TEAL,True,True,'end')]
sheet('journal-interior-01.svg',1800,1200,spread1,'LITTORA journal — observation spread','Guided listening lines and four labeled observation spaces make the first spread useful for writing and sketching.')
spread2=[R(0,0,1800,1200,PAPER),L(900,0,900,1200,TEAL,1,.15),label(82,99,'Littora / Field notes'),label(982,99,'Keeping'),horizon(82,173,736),horizon(982,173,736),
 P(82,315,['Let your','hands lead.'],111,TEAL,True,True,117),P(82,534,['A shape, a phrase, a mark.','Begin without deciding where it goes.'],33,TEAL,False,False,49),R(82,650,736,378,'none',MIST,1),
 P(982,315,['What stays','with you?'],111,TEAL,True,True,117)]
for y,title in [(579,'A thought to take home'),(773,'A habit to make room for'),(967,'A place to return to')]:
 spread2 += [T(982,y,title,34,TEAL,True),L(982,y+58,1718,y+58,TEAL,1,.24),L(982,y+112,1718,y+112,TEAL,1,.24)]
spread2 += [T(82,1120,'No finished idea required.',32,TEAL,True,True),T(1718,1160,'Your own words are enough.',30,TEAL,True,True,'end')]
sheet('journal-interior-02.svg',1800,1200,spread2,'LITTORA journal — making and keeping spread','An open creative canvas is paired with three reflective prompts for deciding what to take home.')
for name,spread,caption in [('journal-spread-01.svg',spread1,'Arrival becomes attention.'),('journal-spread-02.svg',spread2,'Making becomes a keepsake.')]:
 parts=['<g filter="url(#paper-shadow)">'+group(spread,170,52,.7)+'</g>',T(70,961,caption,35,TEAL,True,True)]
 sheet(name,1600,1000,parts,'LITTORA field journal',caption+' Editable journal spread with a real sequence of prompts and useful spaces.',SAND)

# Three functional sign masters. The same horizon becomes a directional anchor.
ARRIVAL=[word(70,119,69,anchor='start',track=7),T(70,281,'Welcome.',95,TEAL,True),horizon(70,352,460),T(70,435,'Start here',63,TEAL,True,True),P(70,535,['Please begin at the','welcome table.'],32,TEAL,False,False,48),arrow(490,760,'right',70),T(70,774,'ARRIVAL',26,TEAL,False,False,'start',2)]
STUDIO=[word(72,117,70,anchor='start',track=7),T(72,280,'Making studio',105,TEAL,True),horizon(72,350,756),arrow(777,350,'right',78),T(72,430,'Workshops + materials',36,TEAL),T(72,539,'LITTORA / A LITTLE CLOSER TO QUIET',23,TEAL,False,False,'start',1.2)]
QUIET=[word(70,119,69,anchor='start',track=7),P(70,280,['Quiet','room'],104,TEAL,True,False,110),horizon(70,449,460),P(70,542,['A space for reading','and reflection.'],32,TEAL,False,False,48),T(70,774,'Please keep voices low.',30,TEAL)]
for name,w,h,p,title in [('arrival-sign.svg',600,900,ARRIVAL,'Arrival sign'),('studio-sign.svg',900,600,STUDIO,'Studio direction sign'),('quiet-sign.svg',600,900,QUIET,'Quiet room sign')]:
 sheet(name,w,h,p,'LITTORA '+title,'Illustrative functional signage for the fictional retreat identity; not instructions for an operating location.',SHELL)
way=[label(66,70,'An identity that helps you find your way',SHELL),
 group([R(0,0,600,900,SHELL)]+ARRIVAL,66,149,.58),group([R(0,0,900,600,SHELL)]+STUDIO,478,149,.72),group([R(0,0,600,900,SHELL)]+QUIET,1190,149,.58),
 horizon(66,785,1472,SHELL,1),label(66,843,'Arrival',SHELL),label(478,843,'Making',SHELL),label(1190,843,'Quiet',SHELL),T(66,939,'The line holds the hierarchy. The arrow gives the next step.',34,SHELL,True,True)]
sheet('wayfinding.svg',1600,1000,way,'LITTORA wayfinding system','Three actual sign masters demonstrate entry guidance, a directional studio sign, and quiet-room etiquette.',TEAL)

# A close view of the actual hierarchy and rule, rather than a decorative diagram.
detail=[label(70,74,'System detail'),P(70,238,['A horizon','to return to.'],100,TEAL,True,True,110),P(70,522,['Identity above.','Information below.'],43,TEAL,False,False,62),
 R(660,85,866,690,PAPER),word(725,225,88,anchor='start',track=10),T(725,323,'A day by the water.',68,TEAL,True,True),horizon(725,390,736),
 T(725,479,'09:30',35,TEAL),T(897,479,'Shoreline notes',45,TEAL,True),T(897,535,'A slow walk and close observation.',29,TEAL),L(897,588,1461,588,TEAL,1,.2),
 T(725,666,'11:00',35,TEAL),T(897,666,'Make in the studio',45,TEAL,True),
 T(70,850,'One consistent boundary connects the invitation, the programme, the journal and the signs.',28,TEAL)]
sheet('system-detail.svg',1600,900,detail,'LITTORA horizon-rule detail','An enlarged crop of the actual schedule shows how the horizon rule separates expressive identity from practical information.',SHELL)
