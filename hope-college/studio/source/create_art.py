"""Build standalone live-text SVG artboards for Room to Learn. Standard-library Python."""
from pathlib import Path
from html import escape
import json, math

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'art'
NAVY='#002244'
ORANGE='#F46A1F'
PAPER='#F7F4EB'
WHITE='#FFFFFF'
GRAY='#4D4F53'
SKY='#BBE7E6'
SERIF="Georgia, 'Liberation Serif', 'Times New Roman', serif"
SANS="Arial, 'Liberation Sans', sans-serif"

def rect(x,y,w,h,fill,stroke=None,sw=1,extra=''):
    outline=f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{outline} {extra}/>'
def path(d,fill='none',stroke=None,sw=1,extra=''):
    outline=f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{outline} {extra}/>'
def rule(x,y,w,ink,th=2):
    return rect(x,y,w,th,ink)
def txt(x,y,s,fs,ink=NAVY,face=SERIF,weight='normal',italic=False,tracking=None,anchor='start'):
    extras=(f' font-style="italic"' if italic else '')+(f' letter-spacing="{tracking}"' if tracking is not None else '')
    return f'<text x="{x}" y="{y}" fill="{ink}" font-family="{face}" font-size="{fs}" font-weight="{weight}" text-anchor="{anchor}"{extras}>{escape(s)}</text>'
def label(x,y,s,fs=19,ink=NAVY,anchor='start'):
    return txt(x,y,s,fs,ink,SANS,'bold',False,fs*0.08,anchor)
def lg(n,description,content):
    return f'<g id="{n}" inkscape:groupmode="layer" inkscape:label="{escape(description)}">{content}</g>'
def transform(x,y,scale,art):
    return f'<g transform="translate({x},{y}) scale({scale})">{art}</g>'
def iconline(d,ink=NAVY,sw=4):
    return path(d,'none',ink,sw,'stroke-linejoin="round" stroke-linecap="round"')
def plate(stroke,fill,flap,edge):
    # Nominal 360 × 242. Eight independent folded leaves pivot on a shared binding.
    p=path('M19 141 Q81 133 173 189 Q239 138 343 143 L343 168 Q267 161 175 219 Q90 164 19 171Z',edge,stroke,2)
    for i in range(4):
        off=i*4
        p+=path(f'M21 {141+off} Q95 {140+off} 174 {201+off} Q255 {143+off} 342 {147+off}','none',stroke,1.6)
    p+=path('M18 140 Q79 137 171 188 Q240 143 343 142 L330 116 Q251 124 180 174 Q105 122 27 122Z',fill,stroke,2.3)
    p+=path('M32 122 Q93 129 173 187 C150 145 99 92 45 73Z',fill,stroke,2.3)
    p+=path('M45 73 C108 85 152 132 174 185 Q140 95 68 39Z',flap,stroke,2.3)
    p+=path('M68 39 C121 65 157 130 174 185 Q157 89 113 18Z',fill,stroke,2.3)
    p+=path('M113 18 C148 60 169 130 174 184 Q158 113 145 79Z',fill,stroke,2)
    p+=path('M175 187 C203 143 253 109 317 85 L335 120 Q253 130 175 187Z',fill,stroke,2.3)
    p+=path('M175 187 C205 115 253 75 295 50 L317 85 Q226 122 175 187Z',flap,stroke,2.3)
    p+=path('M175 187 C185 113 217 61 256 23 L294 51 Q211 111 175 187Z',fill,stroke,2.3)
    p+=path('M175 187 C174 143 181 80 203 41 L255 24 Q202 88 175 187Z',fill,stroke,2.3)
    # Engraved baselines follow the perspective of the right-hand leaf.
    for frac in (.2,.32,.44,.56,.68):
        t=frac
        x0=189+(254-189)*t;y0=151+(54-151)*t
        x1=x0+10+15*t;y1=y0-11-8*t
        p+=iconline(f'M{x0:.2f} {y0:.2f} Q{x0+8:.2f} {y0-11:.2f} {x1:.2f} {y1:.2f}',stroke,.95)
    return p
def notebook(stroke,fill,flap,edge):
    p=path('M74 46 L250 25 L300 166 L117 200 Z',flap,stroke,3)
    p+=path('M84 54 L247 34 L291 162 L121 189 Z',fill,stroke,2)
    for i in range(3):
        p+=iconline(f'M{116+i} {192+i*2} L294 {165+i*2}',stroke,1.8)
    p+=path('M90 62 L245 42 L283 152 L125 180Z',fill,stroke,2)
    for i in range(6):
        p+=iconline(f'M{91+i*5} {68+i*16} q-16 4 -17 -3 q-1 -6 12 -7',stroke,3)
    for i in range(4):
        p+=iconline(f'M{115+i*3} {84+i*12} l{82-i*5} {-11+i}',stroke,1.5)
    p+=path('M211 167 L281 58 L287 53 L293 57 L291 64 L220 173 L208 180Z',flap,stroke,2)
    p+=iconline('M211 167 L220 173 M218 168 L287 59',stroke,1.3)
    return p
def lamp(stroke,fill,flap,edge):
    p=path('M40 191 L317 191 L317 197 L40 197Z',stroke)
    p+=path('M109 190 Q116 172 142 171 L169 169 L201 168 Q219 169 225 191Z',fill,stroke,3)
    p+=path('M159 172 L207 106 L178 50 L184 46 L219 105 L171 173Z',flap,stroke,3)
    p+=path('M184 46 L143 42 L145 36 L185 40Z',fill,stroke,3)
    p+=path('M135 37 Q113 44 109 62 L89 85 L161 103 L155 78 Q163 53 144 41Z',flap,stroke,3)
    p+=path('M88 85 Q120 85 162 103 Q124 107 88 85Z',fill,stroke,2)
    p+=iconline('M108 116 L103 128 M125 119 L124 138 M142 120 L145 131',stroke,2.5)
    for x,y in ((213,106),(182,43),(142,39)):
        p+=f'<circle cx="{x}" cy="{y}" r="5" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    return p
def chair(stroke,fill,flap,edge):
    p=path('M93 53 Q139 32 201 36 L213 96 Q157 100 104 119Z',fill,stroke,3.5)
    p+=path('M101 117 L111 151 L121 150 L112 113 M204 94 L215 127 L225 125 L214 90',flap,stroke,3)
    p+=path('M103 145 L205 115 L265 141 L151 175Z',flap,stroke,3.5)
    p+=path('M104 145 L151 168 L264 138 L264 151 L151 184 L103 158Z',fill,stroke,3)
    p+=path('M110 158 L121 160 L116 208 L108 210Z M146 181 L156 183 L162 225 L154 227Z M247 155 L256 153 L270 193 L262 196Z',fill,stroke,3)
    for i in range(4):
        p+=iconline(f'M{110+i*17} {62-i*3} q20 -8 31 -7',stroke,1)
    return p
def pencil(stroke,fill,flap,edge):
    p=path('M49 174 L265 32 Q271 28 278 35 L288 48 Q292 53 286 58 L72 196 L36 204Z',flap,stroke,3)
    p+=path('M49 174 L72 196 L37 204Z',fill,stroke,2.6)
    p+=path('M43 194 L47 200 L36 204Z',stroke)
    p+=iconline('M55 180 L275 39 M64 190 L282 46 M253 41 L277 65',stroke,2.3)
    return p
def circle(cx,cy,r,fill,stroke='none',sw=1):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
theme_styles={'light':(NAVY,PAPER,ORANGE,PAPER),'dark':(PAPER,NAVY,ORANGE,NAVY),'orange':(NAVY,ORANGE,PAPER,ORANGE),'blue':(NAVY,SKY,ORANGE,SKY)}
drawers={'book':plate,'notebook':notebook,'lamp':lamp,'chair':chair,'pencil':pencil}
def symbols():
    result=''
    for key,f in drawers.items():
        for theme,cols in theme_styles.items():
            result+=f'<g id="{key}-{theme}">{f(*cols)}</g>'
    return result
def symbol(key,theme,x,y,scale):
    return f'<g transform="translate({x},{y}) scale({scale})"><use href="#{key}-{theme}" xlink:href="#{key}-{theme}"/></g>'
def bookmark(x,y,size,ink):
    return transform(x,y,size/42,path('M0 4 Q11 1 20 8 L20 28 Q10 21 0 24Z M24 8 Q33 1 44 4 L44 24 Q34 21 24 28Z',ink))
def brand(x,y,sz=24,ink=NAVY):
    return bookmark(x,y-sz,sz*1.45,ink)+txt(x+sz*1.84,y,'Room to Learn',sz,ink,SANS,'bold')
def foot(x,y,tag,ink=NAVY,size=18):
    return label(x,y,tag,size,ink)
def lines(x,y,ls,size,ink=NAVY,leading=None,italic=False):
    return ''.join(txt(x,y+i*(leading or size*.99),line,size,ink,SERIF,italic=italic) for i,line in enumerate(ls))
def smallcopy(x,y,ls,size,ink=NAVY):
    return ''.join(txt(x,y+i*size*1.36,line,size,ink,SANS) for i,line in enumerate(ls))
def button(x,y,s,fs,fg,bg):
    w=len(s)*fs*.55+fs*2.0
    return rect(x,y,w,fs*2.12,bg)+txt(x+fs,y+fs*1.39,s,fs,fg,SANS,'bold')
data=[]
def save(slug,title,w,h,cat,alt,bg,art,typ,ch=''):
    # Only referenced symbols are retained so every document is stand-alone.
    refs=[key for key in [(k+'-'+t,k,t) for k in drawers for t in theme_styles] if ('#'+key[0]+'"') in art+typ]
    defs=''.join(f'<g id="{key}">{drawers[k](*theme_styles[t])}</g>' for key,k,t in refs)
    src=(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(alt)} Retrospective campaign specimen.</desc><metadata>Room to Learn | Jocelyn Martinez portfolio | RGB SVG | type remains editable</metadata><defs>{defs}</defs>'
        +lg('background','Stock and ground',bg)+lg('illustration','Illustration and rules',art)+lg('copy','Editable type and action',typ)+'</svg>')
    (ART/(slug+'.svg')).write_text(src,encoding='utf-8')
    data.append(dict(slug=slug,title=title,w=w,h=h,category=cat,alt=alt,decision=ch))
def base(w,h,ink):return rect(0,0,w,h,ink)
def bar(x,y,w,n,total,bg,fg,edge):
    return ''.join(rect(x+i*w/total,y,w/total-6,20,fg if i<n else bg,edge,1.3) for i in range(total))

def build_artboards():
    ART.mkdir(exist_ok=True)
    (ROOT/'planning').mkdir(exist_ok=True)
    data.clear()
    save('launch-square','Annual giving launch',1080,1080,'Social','Orange campaign poster with the headline “Room to Learn” above an engraved book opening outwards.',base(1080,1080,ORANGE),
        rule(65,109,950,NAVY,3)+symbol('book','orange',100,442,2.45)+rule(65,985,950,NAVY,3),
        label(65,81,'HOPE COLLEGE',23)+label(1015,81,'ANNUAL GIVING',23,anchor='end')+lines(57,279,['Room to','Learn.'],176,leading=150)+foot(65,1033,'SUPPORT STUDENT SCHOLARSHIPS',size=21),
        'The fold reaches across the square. A single line at the foot carries the ask.')
    for i,(kicker,title,caption,obj,theme,bg,ink) in enumerate([
     ('SCHOLARSHIP FIELD NOTES',['Before the','first page.'],['What makes room for a semester of learning?'],'book','light',PAPER,NAVY),
     ('THE SEMINAR TABLE',['A seat in','the circle.'],['A reading comes alive when there is time','to ask one more question.'],'chair','dark',NAVY,PAPER),
     ('THE WORKBENCH',['Room to','try again.'],['A draft, a test, another attempt.','Learning asks for more than one try.'],'notebook','orange',ORANGE,NAVY),
     ('THE HOPE FUND',['Help make','that room.'],['Annual gifts to the Hope Fund support','student scholarships.'],'lamp','light',PAPER,NAVY)],1):
        art=rule(76,131,928,ink,3)+symbol(obj,theme,115,574,2.33)+rule(76,1124,928,ink,3)
        typ=brand(76,91,29,ink)+label(1004,89,f'{i} / 4',22,ink,'end')+label(76,209,kicker,22,ink)+lines(69,377,title,142,ink,130)+smallcopy(76,1198,caption,35,ink)
        save(f'scholarship-0{i}',f'Scholarship field notes · {i} of 4',1080,1350,'Social',f'{title[0]} {title[1]} Illustration of a {obj}. '+ ' '.join(caption),base(1080,1350,bg),art,typ,'One idea per frame. Progress is written as a slide number and the ask follows the story.')
    save('alumni-spotlight','Alumni spotlight template',1080,1350,'Social','Alumni interview template with a line-drawn chair and prompts for an approved name, class year, and interview excerpt.',base(1080,1350,PAPER),
        rect(0,0,1080,687,NAVY)+symbol('chair','dark',157,100,2.1)+rule(62,1271,956,NAVY,3),
        brand(65,83,28,PAPER)+label(65,779,'ALUMNI IN CONVERSATION',25)+lines(61,919,['[Alum name]'],92)+txt(66,985,'Class of [year]',35,NAVY,SANS)+smallcopy(65,1080,['[Add one approved detail about a class','or campus space the alum remembers.]'],32)+label(65,1319,'INTERVIEW TEMPLATE  /  PERMISSION REQUIRED',20),
        'The chair stands in for a portrait until a release is recorded. The excerpt stays editable.')
    save('countdown-story','Day of Giving countdown',1080,1920,'Social','Vertical navy story with an orange 03, the words “days to go,” and an open book below.',base(1080,1920,NAVY),
        rule(94,323,892,PAPER,3)+symbol('book','dark',84,950,2.55)+rule(94,1607,892,PAPER,3),
        brand(94,260,31,PAPER)+label(94,416,'DAY OF GIVING',32,PAPER)+txt(63,869,'03',412,ORANGE)+txt(93,984,'days to go.',100,PAPER,italic=True)+smallcopy(94,1683,['Save a moment for student scholarships.'],39,PAPER),
        'The first and last 250 pixels stay clear of essential copy to accommodate Story controls.')
    save('thank-you-square','Donor appreciation post',1080,1080,'Social','A cream thank-you card surrounded by an orange ground, with an engraved reading lamp and the words “You made room.”',base(1080,1080,ORANGE),
        rect(52,52,976,976,PAPER)+rect(75,75,930,930,'none',NAVY,2)+symbol('lamp','light',236,152,1.68)+rule(132,864,816,NAVY,2),
        label(540,147,'A NOTE OF THANKS',24,anchor='middle')+txt(540,645,'You made',104,NAVY,anchor='middle')+txt(540,757,'room.',124,NAVY,italic=True,anchor='middle')+txt(540,942,'Room to Learn  /  Hope College',31,NAVY,SANS,anchor='middle'),
        'A quieter, centered composition recognizes supporters without another solicitation.')
    save('milestone-square','Illustrative milestone tile',1080,1080,'Social','A large 60/100 and six filled folios illustrate 60 of 100 example gifts. The artwork labels the numbers as simulated.',base(1080,1080,NAVY),
        rule(68,142,944,PAPER,3)+bar(68,707,944,6,10,NAVY,ORANGE,PAPER)+rule(68,948,944,PAPER,3),
        brand(68,95,30,PAPER)+label(68,255,'GIVING DAY  /  PROGRESS STUDY',24,PAPER)+txt(49,543,'60',254,PAPER)+txt(377,543,'/ 100',124,ORANGE)+txt(70,639,'example gifts',56,PAPER,italic=True)+smallcopy(68,836,['Each filled folio represents ten example gifts.'],31,PAPER)+label(68,1007,'SIMULATED COUNTS  /  PORTFOLIO DEMONSTRATION',19,PAPER),
        'The fraction, unit, legend and progress marks travel together even when color is unavailable.')
    save('facebook-giving','Facebook event announcement',1200,628,'Social','Navy landscape graphic with an illustrated reading lamp and the headline “One day for scholarships.”',base(1200,628,NAVY),
        rect(728,0,472,628,ORANGE)+symbol('lamp','orange',701,151,1.48)+rule(58,107,609,PAPER,2),
        brand(58,71,24,PAPER)+label(58,170,'HOPE COLLEGE DAY OF GIVING',16,PAPER)+lines(53,301,['One day for','scholarships.'],91,PAPER,85)+smallcopy(58,504,['Take part in a day of student support.'],25,PAPER),
        'An image-led right panel remains recognizable when Facebook adds a linked article card below.')
    save('linkedin-alumni','LinkedIn alumni conversation',1200,628,'Social','Cream landscape graphic with an illustrated chair on navy and a question about a memorable college class.',base(1200,628,PAPER),
        rect(0,0,432,628,NAVY)+symbol('chair','dark',-44,135,1.55)+rule(495,113,638,NAVY,2),
        brand(494,76,24)+label(495,204,'AN ALUMNI CONVERSATION',19)+lines(485,324,['Which class','stayed with you?'],73,leading=75)+smallcopy(496,524,['Share a memory from your time at Hope.'],26),
        'An open question invites a comment before offering a later opportunity to give.')
    save('display-rectangle','Scholarship display advertisement',300,250,'Advertising','A compact blue display ad with “Make room to learn” and a high-contrast “Explore giving” action.',base(300,250,NAVY),
        symbol('book','dark',193,108,.29)+rule(17,49,266,PAPER,1),
        label(17,32,'HOPE COLLEGE  /  ANNUAL GIVING',10,PAPER)+lines(15,105,['Make room','to learn.'],41,PAPER,38)+button(17,176,'Explore giving',15,NAVY,ORANGE),
        'The small ad uses a short heading, a single action and a compact illustration.')
    save('leaderboard','Giving Day leaderboard',728,90,'Advertising','A blue leaderboard features a small open book, a one-line scholarship message and one orange action.',base(728,90,NAVY),
        symbol('book','dark',8,8,.31)+rect(544,0,184,90,ORANGE),
        label(127,28,'HOPE COLLEGE DAY OF GIVING',10,PAPER)+txt(124,65,'Make room for scholarships.',31,PAPER)+txt(636,51,'Explore giving',18,NAVY,SANS,'bold',anchor='middle'),
        'The headline reads horizontally and the right-hand panel reserves a fixed action area.')
    save('hero-banner','Campaign website hero',1440,600,'Web & institutional','A cream website hero pairs “Room to Learn” with an engraved, orange-accented book and fine print about scholarships.',base(1440,600,PAPER),
        rule(62,82,1316,NAVY,2)+symbol('book','light',756,97,1.69)+rule(62,516,1316,NAVY,2),
        label(62,57,'HOPE COLLEGE',17)+label(1378,57,'ANNUAL GIVING CAMPAIGN',17,anchor='end')+lines(53,262,['Room to','Learn.'],140,leading=127)+txt(64,564,'A campaign for student scholarships.',22,NAVY,SANS),
        'The line break and binding align on one baseline. Mobile pages use a separate composition and live HTML heading.')
    save('giving-day-screen','Institutional digital signage',1920,1080,'Web & institutional','A navy digital sign announces Day of Giving with a large open book on a solid orange panel.',base(1920,1080,NAVY),
        rect(1128,0,792,1080,ORANGE)+symbol('book','orange',1109,230,2.28)+rule(99,222,922,PAPER,4),
        brand(99,148,42,PAPER)+label(99,335,'HOPE COLLEGE',36,PAPER)+lines(84,550,['Day of','Giving.'],163,PAPER,153)+smallcopy(99,930,['Make room for student scholarships.'],42,PAPER),
        'A lobby screen gets one message readable at a distance, without a small date or QR-code dependency.')
    save('email-header','Email header illustration',1200,440,'Web & institutional','A full-width open book illustration on navy, with orange inner leaves and paired horizontal rules.',base(1200,440,NAVY),
        rule(59,74,284,PAPER,2)+rule(856,365,284,PAPER,2)+symbol('book','dark',317,18,1.6),
        '', 'All messaging stays in the email as live text so image blocking preserves the appeal.')
    save('stewardship-slide','Advancement presentation slide',1920,1080,'Web & institutional','A presentation slide shows three donor stewardship stages paired with a book, lamp and notebook.',base(1920,1080,PAPER),
        rule(88,148,1744,NAVY,3)+symbol('book','light',102,409,1.32)+symbol('lamp','light',714,401,1.32)+symbol('notebook','light',1296,416,1.32)+rule(88,940,1744,NAVY,3),
        brand(88,104,36)+lines(79,319,['After a first gift'],122)+txt(104,799,'Thank',65)+txt(724,799,'Show',65)+txt(1312,799,'Invite',65)+smallcopy(106,859,['Acknowledge the gift.'],29)+smallcopy(724,859,['Explain its purpose.'],29)+smallcopy(1312,859,['Offer a next step.'],29)+label(88,1004,'PROPOSED STEWARDSHIP SEQUENCE',23),
        'Three parallel panels turn the post-gift sequence into a reusable internal presentation slide.')
    save('impact-path','Scholarship support infographic',1080,1350,'Web & institutional','An illustrated path links a community gift to the Hope Fund and student scholarships. No monetary equivalents are claimed.',base(1080,1350,PAPER),
        rule(71,139,938,NAVY,3)+rule(71,491,938,NAVY,2)+rule(71,737,938,NAVY,2)+rule(71,983,938,NAVY,2)+symbol('book','light',60,525,.71)+symbol('notebook','light',60,770,.71)+symbol('chair','light',60,1018,.71),
        brand(71,92,30)+label(71,234,'SCHOLARSHIP SUPPORT',21)+lines(63,359,['How a gift travels'],93)+txt(345,611,'A community gift',56)+txt(345,678,'A supporter chooses a designation.',31,NAVY,SANS)+txt(345,857,'The Hope Fund',56)+txt(345,924,'Annual gifts support scholarships.',31,NAVY,SANS)+txt(345,1103,'Student scholarships',56)+txt(345,1170,'The message returns to student access.',31,NAVY,SANS),
        'Three named stages explain the mechanism without assigning a dollar value to a student outcome.')
    save('event-placard','Alumni conversation event placard',1200,1800,'Web & institutional','A high-contrast vertical event placard welcomes participants to the illustrative Alumni Conversation Room.',base(1200,1800,NAVY),
        rect(63,64,1074,1672,'none',PAPER,3)+symbol('chair','dark',199,701,2.22)+rule(114,1390,971,PAPER,3),
        brand(114,179,36,PAPER)+label(114,347,'ALUMNI PROGRAM',31,PAPER)+lines(102,526,['Conversation','room.'],138,PAPER,137)+smallcopy(114,1513,['Come in. Take a seat.','Share a campus memory.'],47,PAPER),
        'Event identification and room confirmation take priority over fundraising copy on the threshold sign.')
    save('wordmark','Campaign wordmark',800,220,'Identity','An open-folio mark accompanies the editable Room to Learn campaign name.', '',
        bookmark(26,75,92,ORANGE),
        txt(149,139,'Room to Learn',84,NAVY,SERIF),
        'A campaign title treatment stands independently of the official college signature.')
    save('sticker','Open-folio sticker',500,500,'Identity','A circular orange sticker with a navy illustrated open book and the words “Room to Learn.”','',
        circle(250,250,240,ORANGE)+circle(250,250,221,'none',NAVY,2)+symbol('book','orange',102,94,.83),
        txt(250,337,'Room to Learn',40,NAVY,SERIF,anchor='middle')+label(250,383,'ANNUAL GIVING',11,anchor='middle'),
        'The outer transparent margin supports screen previews. A vendor should supply the dieline before print.')
    save('icons','Illustration and icon sheet',1200,850,'Identity','A labeled sheet of original folio, lamp, notebook, chair and pencil illustrations.',base(1200,850,PAPER),
        symbol('book','light',61,152,.88)+symbol('lamp','light',438,148,.88)+symbol('notebook','light',794,143,.88)+symbol('chair','light',198,498,.88)+symbol('pencil','light',617,513,.88)+rule(59,111,1082,NAVY,2),
        brand(59,71,24)+label(1141,70,'ILLUSTRATION LIBRARY',16,anchor='end')+label(218,394,'OPEN FOLIO',17,anchor='middle')+label(599,394,'READING LAMP',17,anchor='middle')+label(967,394,'FIELD NOTES',17,anchor='middle')+label(351,753,'SEMINAR CHAIR',17,anchor='middle')+label(783,753,'PENCIL',17,anchor='middle'),
        'Each symbol can be reused independently. Filled leaves and variable-weight contours tie objects to one system.')
    (ROOT/'planning'/'artboards.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

    symbol_folder=ART/'symbols'
    symbol_folder.mkdir(exist_ok=True)
    for name,draw in drawers.items():
        outline=draw(*theme_styles['light'])
        (symbol_folder/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="242" viewBox="0 0 360 242" role="img"><title>{name.title()} illustration</title><g id="editable-contours">{outline}</g></svg>')
if __name__=='__main__':
    build_artboards()
    print(f'{len(data)} artboards')
