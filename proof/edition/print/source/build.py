"""Build the PROOF vector edition. Units in design functions are millimetres."""
import csv
import json
import math
import os
import re
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

import fitz
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, FloatObject, NameObject, RectangleObject
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
TEMP = Path(os.environ.get('TMPDIR', '/tmp')) / 'proof-plate-build'
TEMP.mkdir(parents=True, exist_ok=True)
FONTS = Path(os.environ.get('PROOF_FONT_DIR', '/usr/share/fonts/truetype/liberation'))
FACES = {'bold': 'LiberationSans-Bold', 'sans': 'LiberationSans-Regular',
         'serif': 'LiberationSerif-Italic', 'mono': 'LiberationMono-Regular'}
for base in FACES.values():
    pdfmetrics.registerFont(TTFont(base, FONTS / (base + '.ttf')))
SWATCH = {'ink': ('#181917', (0, 0, 0, 1)), 'paper': ('#f2efe8', (0, 0, 0, 0)),
          'orange': ('#ff542d', (0, .77, .86, 0)), 'acid': ('#e3f05a', (.12, 0, .78, 0)),
          'fold-shadow': ('#a42e20', (0, .74, .74, .15)),
          'fold-light': ('#ff9874', (0, .47, .53, 0)),
          'grey': ('#696965', (0, 0, 0, .65)), 'rule': ('#b2b0a9', (0, 0, 0, .36))}
SPOT = {'cut': ('#e70083', (0, 1, 0, 0), 'PROOF_Cut'),
        'score': ('#167599', (1, .14, 0, .25), 'PROOF_Score'),
        'kiss': ('#00866d', (1, 0, .6, .2), 'PROOF_KissCut'),
        'finish': ('#65338a', (.6, 1, 0, .2), 'PROOF_BlindFinish')}
# Commands below use M, L, C and Z only. Closed subpaths adopt even-odd fill.
def outline(points):
    return [('M', *points[0])] + [('L', *xy) for xy in points[1:]] + [('Z',)]
def rect(x, y, w, h):
    return outline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
def ellipse(x,y,rx,ry):
    v = .55228475
    return [('M',x+rx,y),('C',x+rx,y+v*ry,x+v*rx,y+ry,x,y+ry),
        ('C',x-v*rx,y+ry,x-rx,y+v*ry,x-rx,y),('C',x-rx,y-v*ry,x-v*rx,y-ry,x,y-ry),
        ('C',x+v*rx,y-ry,x+rx,y-v*ry,x+rx,y),('Z',)]
LETTERS={
    'P':[('M',0,0),('L',5.1,0),('C',10.2,0,10.2,6.7,5.1,6.7),('L',3,6.7),('L',3,10),('L',0,10),('Z',),
         ('M',3,2.3),('L',4.9,2.3),('C',6.8,2.3,6.8,4.45,4.9,4.45),('L',3,4.45),('Z',)],
    'O':ellipse(5,5,5,5)+ellipse(5,5,2.16,2.7),
    'F':outline([(0,0),(8,0),(8,2.5),(3,2.5),(3,4.1),(7.4,4.1),(7.4,6.55),(3,6.55),(3,10),(0,10)]),
}
LETTERS['R']=LETTERS['P']+outline([(4.1,6.35),(6.95,5.45),(10.1,10),(6.6,10)])
# R leg shares an edge with bowl; draw as separate paths to avoid an even-odd seam.
def transform(path,x,y,s):
    return [tuple([p[0]]+[round(v*s+(x if i%2==0 else y),4) for i,v in enumerate(p[1:])]) for p in path]
def col(name):
    if name in SPOT:
        _, values, title = SPOT[name]
        return CMYKColorSep(*values,spotName=title)
    return CMYKColor(*SWATCH[name][1])
def hx(n):
    return (SWATCH.get(n) or SPOT[n])[0]
def num(v): return f'{v:.4f}'.rstrip('0').rstrip('.') or '0'
class Face:
    def __init__(self,slug,w,h,guide=False):
        self.slug,self.w,self.h,self.guide=slug,w,h,guide
        self.ops=[]
        self.layer='Artwork'
    def group(self,s): self.layer=s
    def path(self,p,fill=None,line=None,sw=.25):
        self.ops.append((self.layer,'path',p,fill,line,sw))
    def block(self,x,y,w,h,c):self.path(rect(x,y,w,h),c)
    def line(self,x,y,xx,yy,c='ink',sw=.22):self.path([('M',x,y),('L',xx,yy)],None,c,sw)
    def type(self,x,y,s,t,face='sans',c='ink'):
        self.ops.append((self.layer,'text',x,y,s,t,face,c))
    def word(self,x,y,h,c='ink'):
        self.group('Wordmark')
        sc=h/10
        for char,dx in zip('PROOF',[0,9.4,19.9,30.25,41.15]):
            if char=='R':
                self.path(transform(LETTERS['P'],x+dx*sc,y,sc),c)
                self.path(transform(LETTERS['R'][len(LETTERS['P']):],x+dx*sc,y,sc),c)
            else:self.path(transform(LETTERS[char],x+dx*sc,y,sc),c)
        self.group('Typography')
    def clip(self,p):self.ops.append((self.layer,'clip',p))
    def unclip(self):self.ops.append((self.layer,'unclip'))
    def svg(self,dest):
        out=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{self.w+6}mm" height="{self.h+6}mm" viewBox="-3 -3 {self.w+6} {self.h+6}" role="img"><title>{escape(getattr(self, "title", self.slug.replace("-", " ")))}</title>']
        prev=None; idx=0; stack=0
        def commands(p):return ' '.join(row[0]+' '.join(num(v) for v in row[1:]) for row in p)
        for layer,kind,*v in self.ops:
            if layer!=prev and stack==0:
                if prev:out.append('</g>')
                idx+=1;out.append(f'<g id="layer-{idx}" inkscape:groupmode="layer" inkscape:label="{escape(layer)}" aria-label="{escape(layer)}">')
                prev=layer
            if kind=='clip':
                idx+=1;out.append(f'<defs><clipPath id="cut-{idx}"><path d="{commands(v[0])}"/></clipPath></defs><g clip-path="url(#cut-{idx})">');stack+=1
            elif kind=='unclip':out.append('</g>');stack-=1
            elif kind=='path':
                p,fill,line,sw=v
                out.append(f'<path d="{commands(p)}" fill="{hx(fill) if fill else "none"}" fill-rule="evenodd" stroke="{hx(line) if line else "none"}" stroke-width="{num(sw)}"/>')
            else:
                x,y,s,t,face,c=v
                family={'sans':'Liberation Sans,Arial,sans-serif','bold':'Liberation Sans,Arial,sans-serif','serif':'Liberation Serif,Georgia,serif','mono':'Liberation Mono,monospace'}[face]
                out.append(f'<text x="{num(x)}" y="{num(y)}" font-family="{family}" font-size="{num(s)}" fill="{hx(c)}" font-weight="{"bold" if face=="bold" else "normal"}" font-style="{"italic" if face=="serif" else "normal"}">{escape(t)}</text>')
        if prev:out.append('</g>')
        out.append('</svg>');dest.write_text('\n'.join(out))
    def render(self,c):
        c.setPageSize(((self.w+6)*mm,(self.h+6)*mm))
        c.saveState();c.translate(3*mm,(self.h+3)*mm);c.scale(mm,-mm)
        def make(p):
            q=c.beginPath()
            for cmd,*arg in p:
                {'M':q.moveTo,'L':q.lineTo,'C':q.curveTo,'Z':q.close}[cmd](*arg)
            return q
        for _,kind,*v in self.ops:
            if kind=='clip':c.saveState();c.clipPath(make(v[0]),stroke=0)
            elif kind=='unclip':c.restoreState()
            elif kind=='path':
                p,fill,line,sw=v
                if fill:c.setFillColor(col(fill))
                if line:
                    c.setStrokeColor(col(line));c.setLineWidth(sw);c.setStrokeOverprint(line in SPOT)
                c.drawPath(make(p),fill=int(bool(fill)),stroke=int(bool(line)),fillMode=0)
            else:
                x,y,s,t,face,cname=v
                c.saveState();c.translate(x,y);c.scale(1,-1);c.setFillColor(col(cname));c.setFont(FACES[face],s);c.drawString(0,0,t);c.restoreState()
        c.restoreState();c.showPage()
def face(slug,w,h,ground='paper',guide=False):
    f=Face(slug,w,h,guide)
    if not guide:f.block(-3,-3,w+6,h+6,ground)
    return f
def cap(f,x,y,s):f.type(x,y,2.75,s,'mono')
def copy(f,x,y,s,lines,step=1.35,**kw):
    for n,t in enumerate(lines):f.type(x,y+n*step*s,s,t,**kw)
def pdf(slug,faces,destination):
    tmp=TEMP/(slug+'.pdf')
    c=Canvas(str(tmp),pageCompression=1,initialFontName=FACES['sans'],invariant=1)
    c.setTitle('PROOF / '+slug.replace('-',' '));c.setCreator('PROOF vector edition / ReportLab')
    for art in faces:art.render(c)
    c.save()
    reader=PdfReader(tmp);writer=PdfWriter()
    for page,art in zip(reader.pages,faces):
        page.trimbox=RectangleObject([3*mm,3*mm,(art.w+3)*mm,(art.h+3)*mm])
        page.bleedbox=RectangleObject(page.mediabox)
        page.cropbox=RectangleObject(page.mediabox)
        writer.add_page(page)
    writer.add_metadata({'/Title':'PROOF / '+slug.replace('-',' '),'/Creator':'PROOF vector edition / ReportLab + pypdf'})
    writer.write(str(destination))
def sleeve_artwork():
    """One folded strip crosses the front, first spine and back in net coordinates."""
    art = face('journal-slip-sleeve', 322, 214)
    art.group('Black cover field')
    art.block(-3, -3, 157, 220, 'ink')
    art.word(9, 12, 26.8, 'paper')

    # Faces meet at shared cross-sections. Each edge is a cubic Bezier.
    def section(edge, t):
        weights = ((1 - t)**3, 3*t*(1 - t)**2, 3*t*t*(1 - t), t**3)
        return tuple(sum(w*p[axis] for w, p in zip(weights, edge)) for axis in (0, 1))

    def ruled_face(name, left, right, base, stroke, count, weight):
        art.group(name)
        path = [('M', *left[0]), ('C', *left[1], *left[2], *left[3]),
                ('L', *right[3]), ('C', *right[2], *right[1], *right[0]), ('Z',)]
        art.path(path, base)
        for index in range(1, count):
            t = index / count
            art.line(*section(left, t), *section(right, t), stroke, weight)

    # Lower tail turns away, a tight fold returns into shadow, then a broad
    # ruled plane releases onto the bone rear panel. No tooling is in the ink file.
    heel_l, heel_r = (13, 139), (29, 149)
    crest_l, crest_r = (83, 55), (123, 64)
    valley_l, valley_r = (58, 104), (92, 132)
    tip_l, tip_r = (192, 76), (226, 87)
    ruled_face('Fold / outer leaf',
               (heel_l, (34, 107), (64, 65), crest_l),
               (heel_r, (57, 109), (89, 78), crest_r),
               'orange', 'fold-shadow', 44, .19)
    ruled_face('Fold / inner return',
               (crest_l, (71, 61), (61, 84), valley_l),
               (crest_r, (112, 84), (102, 108), valley_r),
               'fold-shadow', 'ink', 34, .16)
    ruled_face('Fold / spine crossing',
               (valley_l, (101, 105), (157, 98), tip_l),
               (valley_r, (145, 130), (199, 108), tip_r),
               'orange', 'fold-shadow', 61, .17)
    art.group('Fold / edge lights')
    art.line(*crest_l, *crest_r, 'fold-light', .28)
    art.line(*valley_l, *valley_r, 'fold-light', .22)

    art.group('Issue lockup')
    art.type(10, 166, 3, 'ISSUE 01', 'mono', 'paper')
    art.type(9.6, 184, 11.4, 'Between Intention', 'serif', 'paper')
    art.type(28, 196, 11.4, 'and Execution', 'serif', 'paper')

    art.group('Rear colophon')
    art.type(170, 22, 2.9, 'PROOF   /   ISSUE 01', 'mono')
    art.type(170, 44, 6.8, 'A journal on creative production.', 'serif')
    copy(art, 170, 155, 4.25, ['Follow one printed idea through observation,',
         'composition, material, interruption, revision,', 'reproduction and release.'])
    art.line(170, 182, 287, 182, 'ink', .23)
    art.type(170, 191, 3.3, 'Jocelyn Martinez', 'sans')
    art.type(247.5, 191, 3.15, 'A5  /  24 pages', 'mono')
    return art

# Each cubic starts at the near end of the common spine and runs to a free edge.
# The second rail gives that leaf its depth and its slight twist.
BIND_NEAR, BIND_FAR = (23, 90), (54, 72)
SIGNATURE_LEAVES = (
    (((12, 80), (-5, 64), (2, 49)), ((28, 56), (11, 44), (22, 30))),
    (((6, 67), (0, 46), (10, 34)), ((25, 48), (22, 26), (34, 18))),
    (((9, 66), (9, 35), (16, 24)), ((28, 53), (26, 17), (42, 7))),
    (((15, 69), (16, 39), (23, 20)), ((42, 50), (45, 12), (57, 2))),
    (((23, 76), (36, 52), (37, 27)), ((59, 52), (63, 24), (80, 13))),
    (((33, 79), (53, 75), (69, 39)), ((67, 64), (90, 54), (99, 32))),
    (((44, 98), (63, 92), (80, 83)), ((73, 78), (82, 66), (99, 58))),
)

def interpolate(p, q, t):
    return tuple(a + (b - a) * t for a, b in zip(p, q))

def leaf_curve(near, far, t):
    return [interpolate(p, q, t) for p, q in zip((BIND_NEAR, *near), (BIND_FAR, *far))]

def leaf_panel(near, far, start=0, stop=1):
    a, b = leaf_curve(near, far, start), leaf_curve(near, far, stop)
    return [('M', *a[0]), ('C', *a[1], *a[2], *a[3]), ('L', *b[3]),
            ('C', *b[2], *b[1], *b[0]), ('Z',)]

def draw_signature(art, cx, cy, half_size, ink='ink', accent='orange', ground='paper'):
    scale = half_size / 50
    # Fewer, wider lines survive reduction on labels, cards and letterhead.
    divisions = 30 if half_size >= 60 else 16 if half_size >= 30 else 8 if half_size >= 14 else 3
    for index, (near, far) in enumerate(SIGNATURE_LEAVES):
        art.group(f'Signature / leaf {index + 1}')
        reverse = index == 3
        face_path = leaf_panel(near, far)
        art.path(transform(face_path, cx - half_size, cy - half_size, scale), accent if reverse else ink)
        for band in range(divisions):
            t = (band + .5) / divisions
            light = math.sin(math.pi * t)
            opening = .09 + (.53 * light**2 if reverse else .74 * light**1.45)
            half_width = opening / (2 * divisions)
            gap = leaf_panel(near, far, t - half_width, t + half_width)
            art.path(transform(gap, cx - half_size, cy - half_size, scale), ground)
    art.group('Typography')

def make():
    items={}
    f=face('business-card-recto',85,55);f.word(5,6,6);draw_signature(f,70,32,19);f.type(5,35,4.3,'Jocelyn Martinez','bold');copy(f,5,41,3.25,['Independent design studio','Editorial and production'])
    g=face('business-card-verso',85,55,'ink');g.clip(rect(-3,-3,37,40));draw_signature(g,13,6,24,'paper','acid','ink');g.unclip();g.type(33,28,4.3,'Look closer.','serif','paper');g.type(5,48,2.85,'jocelyn-martinez-ui.github.io/proof/','mono','paper')
    items['business-card']=[f,g]
    f=face('letterhead',210,297);f.word(18,19,10);f.type(140,25,3.2,'Design and production','mono');f.line(18,39,192,39);f.type(18,276,3.45,'Jocelyn Martinez / PROOF');f.type(113,276,3.45,'jocelyn-martinez-ui.github.io/proof/');draw_signature(f,186,258,7)
    items['letterhead']=[f]
    f=face('postcard-reverse',148,105);f.word(8,8,6);f.type(8,32,7,'From the press table.','serif');copy(f,8,44,3.4,['A working issue about the distance','between a sketch and its final form.']);f.line(77,8,77,96,'grey');f.path(rect(123,8,17,22),None,'rule');f.type(125,19,2.4,'POST','mono');f.type(125,23,2.4,'HERE','mono')
    for y in (59,69,79):f.line(85,y,140,y,'grey')
    copy(f,8,86,3.0,['PROOF / Issue 01','jocelyn-martinez-ui.github.io/proof/'])
    items['postcard-reverse']=[f]
    f=face('invitation-front',148,105,'orange');f.word(8,8,6);draw_signature(f,116,49,42,'ink','paper','orange');copy(f,8,49,12.4,['Open','register.'],.9,face='bold');copy(f,8,82,3.8,['A viewing of proofs','from Issue 01.'])
    g=face('invitation-back',148,105);g.type(8,18,8,'A seat at the proof table.','serif');g.line(8,24,140,24)
    copy(g,8,42,4.4,['Compare the untrimmed sheet with the folded issue.','Trace one image from its first crop to its release file.']);copy(g,8,69,3.4,['Studio preview / Open by invitation','Browse the exhibition online at','jocelyn-martinez-ui.github.io/proof/'])
    items['exhibition-invitation']=[f,g]
    f=face('foldout-poster',594,420);f.title='PROOF — The open register';f.word(26,24,15);draw_signature(f,390,211,179);f.type(25,142,35,'The open','bold');f.type(25,178,35,'register.','bold');f.line(25,205,174,205,'ink',.7)
    copy(f,26,232,9,['A publication in seven passes.','The editing is in the interval.'],face='serif')
    copy(f,26,378,5.5,['PROOF / Issue 01','Between Intention and Execution'],face='mono')
    items['foldout-poster']=[f]
    # Accordion-fold A4. Side A panel order from left to right is rear / inside flap / front.
    f=face('services-brochure-outer',297,210);f.block(198,-3,102,216,'orange');f.word(207,15,9);draw_signature(f,246,94,36,'ink','paper','orange')
    copy(f,207,162,10,['Studio','services.'],.99,face='bold');cap(f,207,193,'EDITORIAL / PRODUCTION')
    f.word(9,16,7);f.type(9,108,10,'Handoff.','serif');copy(f,9,124,3.6,['Each release includes a map of','the masters, a change record,','and the agreed exports.']);copy(f,9,177,3.4,['Review the studio work','jocelyn-martinez-ui.github.io/proof/'])
    cap(f,109,21,'WORKING METHOD');copy(f,109,61,8.5,['Before','the file.'],1.05,face='bold')
    copy(f,109,99,3.7,['Identify the reader. Choose the','piece that carries the idea. Test','the most constrained format','before expanding the system.'])
    g=face('services-brochure-inner',297,210)
    for x,n,title,body in [(9,'01','Edit',['Publication structures, long-form','typography and image sequencing.','First proof: a live spread.']),(108,'02','Translate',['One campaign recut for print,','display, email and motion.','First proof: smallest placement.']),(207,'03','Release',['Named artwork, physical tests','and channel-specific exports.','First proof: a checked handoff.'])]:
        cap(g,x,22,'SERVICE / '+n);g.type(x,75,16,title,'bold');g.line(x,86,x+78,86);copy(g,x,110,3.75,body)
    items['services-brochure']=[f,g]
    items['journal-slip-sleeve'] = [sleeve_artwork()]
    f=face('belly-band',319,48);f.block(-3,-3,151,54,'acid');f.word(6,9,8)
    f.type(6,37,4.8,'Between Intention and Execution','serif');draw_signature(f,122,24,16,'ink','orange','acid')
    f.type(161,17,4.4,'Remove the band. Keep the proof.','bold');f.type(161,29,3.2,'PROOF / Issue 01     Self-cover journal','mono')
    items['belly-band']=[f]
    # Folder contour follows pocket extension and bevelled tuck/glue tab.
    f=face('presentation-folder',460,374);f.word(244,28,12);draw_signature(f,338,153,76)
    copy(f,245,267,10,['The working','archive.'],.99,face='serif');f.type(20,38,6,'PROOF / Studio files','bold');copy(f,20,268,4.4,['Selected editorial and production work.','Handle flat. Keep proof with source.']);items['presentation-folder']=[f]
    f=face('sticker-label-sheet',148,105)
    for x in [10,80]:
        f.word(x,16,6);f.type(x,31,3.6,'FILED / ISSUE 01','mono')
        draw_signature(f,x+21,72,15);f.type(x+38,76,3,'01','mono')
    items['sticker-label-sheet']=[f]
    f=face('directional-sign',600,220,'ink');f.word(24,23,15,'paper');f.type(25,155,37,'Reading room','bold','paper')
    f.path(outline([(466,96),(518,96),(499,77),(512,64),(553,105),(512,146),(499,133),(518,114),(466,114)]),'acid')
    items['exhibition-sign']=[f]
    return items
def mechanism(items):
    specs={
        'foldout-poster':([297],[210]),
        'services-brochure':([99,198],[]),
        'journal-slip-sleeve':([150,154,304,308],[]),
        'belly-band':([150,152,302,304],[]),
    }
    result={}
    for slug,(xs,ys) in specs.items():
        w,h=items[slug][0].w,items[slug][0].h
        f=face(slug+'-tooling',w,h,guide=True);f.group('Cut');f.path(rect(0,0,w,h),None,'cut',.105)
        f.group('Score')
        for x in xs:f.line(x,0,x,h,'score',.15)
        for y in ys:f.line(0,y,w,y,'score',.15)
        result[slug]=f
    slug='presentation-folder';f=face(slug+'-tooling',460,374,guide=True)
    pts=[(0,0),(446,0),(446,312),(446,315),(460,321),(460,365),(446,371),(446,374),(226,374),(226,371),(212,365),(212,321),(226,315),(226,312),(0,312)]
    f.group('Cut');f.path(outline(pts),None,'cut',.105)
    f.group('Score')
    for x in (220,226):f.line(x,0,x,312,'score',.15)
    f.line(226,312,446,312,'score',.15)
    for x in (226,446):f.line(x,315,x,371,'score',.15)
    result[slug]=f
    slug='sticker-label-sheet';f=face(slug+'-tooling',148,105,guide=True);f.group('Trim');f.path(rect(0,0,148,105),None,'cut',.105)
    f.group('Kiss cut')
    for x in (5,75):
        f.path(rect(x,6,64,33),None,'kiss',.105)
        f.path(rect(x,48,64,48),None,'kiss',.105)
    result[slug]=f
    f=face('business-card-blind-finish',85,55,guide=True)
    # A shallow impression follows the near edge of the frontmost leaf.
    near, far = SIGNATURE_LEAVES[-1]
    contour = leaf_panel(near, far, 0, .12)
    f.group('Blind finish / fore edge')
    f.path(transform(contour, 70 - 19, 32 - 19, 19 / 50), None, 'finish', .11)
    result['business-card']=f
    return result
def pleat_study():
    # Retain the original sheet URL for clients opening an earlier proof link.
    art = face('aperture-construction', 210, 148, 'orange')
    art.title = 'Pleat — a sheet in compression'
    art.board_name = 'pleat-study'
    art.word(8, 7, 4.6)
    art.type(37, 10.8, 2.7, 'PRINT STUDIES   /   ISSUE 01', 'mono')
    art.group('Display title')
    art.type(7, 49.5, 35.5, 'Pleat', 'serif')

    # Project the near and far edges of an opening concertina onto the plate.
    # Consecutive faces share vertices so the crease and its shadow meet exactly.
    count = 11
    rails = []
    for i in range(2 * count + 1):
        t = i / (2 * count)
        # The two rails follow different arcs: the fore edge opens broadly,
        # while the inside edge remains gathered toward the lower-left heel.
        angle = math.radians(-161 + 139*t)
        near = (80 + 82*t, 103 - 26*t + 9*math.sin(math.pi*t))
        far = (131 + 74*math.cos(angle) + 3*t,
               105 + 63*math.sin(angle) - 29*t)
        if i % 2:
            near = (near[0] + 1.1, near[1] - 5.5)
            far = (far[0] + 3.2, far[1] - 6.2)
        rails.append((near, far))

    def between(p, q, amount):
        return (p[0] + amount*(q[0]-p[0]), p[1] + amount*(q[1]-p[1]))

    for i in range(len(rails) - 2, -1, -1):
        near, far = rails[i]
        next_near, next_far = rails[i + 1]
        lit = i % 2 == 0
        art.group(f"Pleat {i//2 + 1:02d} / {'light' if lit else 'shadow'}")
        art.path(outline([near, far, next_far, next_near]), 'paper' if lit else 'ink')
        # Hairlines gather at the edge of each lit face. Parallel knockouts
        # open the shadow face while retaining its black outer edge.
        if lit:
            for position in (.72, .80, .875, .936, .98):
                art.line(*between(near, next_near, position),
                         *between(far, next_far, position), 'ink', .17)
        else:
            for position in (.10, .20, .30, .40, .50, .60, .70, .80, .90):
                art.line(*between(near, next_near, position),
                         *between(far, next_far, position), 'paper', .22)
    art.group('Crease profile')
    art.block(-3, 122, 216, 29, 'paper')
    art.type(8, 132.5, 3.1, 'CREASE PROFILE', 'mono')
    for i in range(count):
        x = 8 + 4.5*i
        art.path([('M', x, 141), ('L', x + 2.25, 136.5), ('L', x + 4.5, 141)],
                 None, 'ink', .24)
    art.type(75, 138.9, 7.3, 'A sheet in compression.', 'serif')
    art.type(168, 138.1, 2.8, '11 PEAKS / 22 FACES', 'mono')
    return art


def guides():
    f=face('wordmark-construction',210,148)
    cap(f,10,13,'IDENTITY / DRAWING');f.word(11,29,35)
    f.line(10,29,195,29,'grey',.11);f.line(10,64,195,64,'grey',.11)
    f.type(11,87,9,'Built from the counter outward.','serif')
    copy(f,11,103,4,['The O supplies the ten-unit cap height. Its outside is a circle. A narrower','vertical counter opens the foot and crown. Both Os share the same outline.'])
    f.word(11,126,5.1);f.type(48,130,3.1,'25 mm minimum wordmark width / 0.5 cap-height clear space','mono')
    g = pleat_study()
    h=face('production-palette',210,148)
    cap(h,10,13,'IDENTITY / PRESS TRANSLATION')
    for i,(c,label,formula) in enumerate([('ink','Ink','0 / 0 / 0 / 100'),('orange','Vermilion','0 / 77 / 86 / 0'),('acid','Acid','12 / 0 / 78 / 0'),('paper','Bone stock','0 / 0 / 0 / 0')]):
        x=11+48*i;h.path(rect(x,28,43,34),c,'rule',.12);h.type(x,70,4.7,label,'bold');h.type(x,78,3.0,formula,'mono')
    h.type(11,100,8,'Leave the stock unprinted.','serif')
    copy(h,11,111,3.8,['Bone in the screen preview stands for paper. Process output leaves that area at zero ink.','Orange and acid are process builds. The printer may quote custom inks after a drawdown.','Knock out colour fields. Only the separate tooling guides request stroke overprint.'])
    return [f,g,h]
SPECS={
'business-card':('Business cards','350 gsm smooth uncoated','Two-sided, head-to-head. Keep 4 mm to trim.','A blind deboss contour is supplied separately. Confirm register, impression and reverse show-through.'),
'letterhead':('Letterhead','100 gsm uncoated writing','One face. Keep the body field clear for correspondence.','Test feed direction, curl and toner adhesion on office devices.'),
'postcard-reverse':('Postcard reverse','300 gsm uncoated','Pairs with the earlier A6 landscape front. Keep message in the left field.','Check duplex orientation, stock stiffness and local mailing requirements.'),
'exhibition-invitation':('Exhibition invitation','300 gsm warm-white uncoated','Two-sided A6, head-to-head. Keep live copy 8 mm from trim.','Draw down orange. Check small reversed elements fill cleanly.'),
'foldout-poster':('Foldout poster','100 gsm uncoated','594 × 420 mm open. Fold x=297 mm first, then y=210 mm, closing to 297 × 210 mm.','Grain parallel to final horizontal fold. Cross-grain first fold needs a dummy and test.'),
'services-brochure':('Services brochure','140 gsm smooth uncoated','Six-panel accordion. Two 99 mm panels fold against the third. Open size 297 × 210 mm.','Grain parallel to the two 210 mm folds. Confirm score, panel order and duplex orientation.'),
'journal-slip-sleeve':('Journal slip sleeve','270 gsm folding board','Open-ended sleeve for A5. 150 / 4 / 150 / 4 mm panels plus 14 mm glue lap. Height 214 mm.','Glue lap sits inside back. Grain parallel with scores. Test actual journal, pocket allowance and adhesive.'),
'belly-band':('Publication belly band','120 gsm dyed or warm-white stock','Wrap around A5 width. 150 / 2 / 150 / 2 mm panels plus 15 mm overlap. Height 48 mm.','Print on white or warm-white for the shown acid. Girth must follow a bound dummy. Score only if required.'),
'presentation-folder':('Presentation folder','300 gsm uncoated cover','Two 220 × 312 mm faces around a 6 mm spine. Right pocket 62 mm high, two side tabs.','Body cut at x=446 mm. 460 × 374 mm is the net envelope. Grain along spine. Glue pocket tabs and test A4 load.'),
'sticker-label-sheet':('Stickers and labels','Uncoated self-adhesive facestock','Four individual kiss-cut labels on an A6 carrier. 5 mm outer waste. Peel and test one corner.','Kiss-cut facestock only. Test liner, adhesive lift and edge rub.'),
'exhibition-sign':('Exhibition direction sign','5 mm printable rigid board','600 × 220 mm. Mount at the decision point facing approaching visitors.','Test letter and arrow visibility at installation distance. Confirm stock, mounting and fire rating with venue.')}
def run():
    items=make();tools=mechanism(items);manual=guides()
    for d in ('artwork','flats','guides'):(ROOT/d).mkdir(exist_ok=True)
    for slug,faces in items.items():
        for art in faces:art.svg(ROOT/'artwork'/(art.slug+'.svg'))
        pdf(slug,faces,ROOT/'flats'/(slug+'.pdf'))
    for slug,art in tools.items():
        art.svg(ROOT/'artwork'/(art.slug+'.svg'))
        pdf(art.slug,[art],ROOT/'guides'/(slug+'-tooling.pdf'))
    for art in manual:art.svg(ROOT/'artwork'/(art.slug+'.svg'))
    pdf('vector-standards',manual,ROOT/'guides'/'vector-standards.pdf')
    with (ROOT/'guides'/'finishing-matrix.csv').open('w',newline='') as file:
        w=csv.writer(file);w.writerow(['item','trim_or_net_mm','bleed_each_edge_mm','proposed_stock','construction','shop_check'])
        for s,(title,stock,method,test) in SPECS.items():
            f=items[s][0];w.writerow([title,f'{f.w} x {f.h}',3,stock,method,test])
    checks=[]
    for dest in sorted((ROOT/'flats').glob('*.pdf'))+sorted((ROOT/'guides').glob('*.pdf')):
        doc=PdfReader(dest);visual=fitz.open(dest)
        for i,p in enumerate(doc.pages):
            t=p.trimbox; b=p.bleedbox
            delta=[float(t.left-b.left),float(t.bottom-b.bottom),float(b.right-t.right),float(b.top-t.top)]
            assert all(abs(j/mm-3)<.002 for j in delta)
            page=visual[i];fonts=page.get_fonts()
            for rec in fonts:
                fontname,ext,typ,data=visual.extract_font(rec[0]);assert data,(dest,i,fontname)
            assert not page.get_images(),(dest,i,'unexpected raster')
            data=p.get_contents().get_data()
            assert not re.search(rb'\b(?:rg|RG)\b',data)
            css=p['/Resources'].get('/ColorSpace',{})
            spots=[str(x.get_object()[1]).lstrip('/') for x in css.values() if str(x.get_object()[0])=='/Separation']
            external=dest.name.endswith('-tooling.pdf')
            if external:assert spots
            else:assert b' k' in data and not spots
            checks.append([str(dest.relative_to(ROOT)),i+1,round(float(t.width)/mm,2),round(float(t.height)/mm,2),'3 / 3 / 3 / 3',len(fonts),len(page.get_images()),', '.join(spots) if spots else 'DeviceCMYK'])
    with (ROOT/'guides'/'preflight.csv').open('w',newline='') as file:
        w=csv.writer(file);w.writerow(['file','page','trim_width_mm','trim_height_mm','bleed_each_mm','embedded_font_subsets','image_xobjects','colour_resources']);w.writerows(checks)
    # Use physical coordinates from the source so SVG import cannot alter size or ink.
    boards=[]
    for art in [a for faces in items.values() for a in faces]+manual+list(tools.values()):
        boards.append(dict(name=getattr(art, 'board_name', art.slug),w=art.w,h=art.h,ops=art.ops))
    with (ROOT/'source'/'artboard-data.js').open('w') as file:
        def rounded(v):
            if isinstance(v,(list,tuple)):return [rounded(a) for a in v]
            if isinstance(v,dict):return {k:rounded(a) for k,a in v.items()}
            return round(v,4) if isinstance(v,float) else v
        file.write('var PROOF_BOARDS = '+json.dumps(rounded(boards),separators=(',',':'))+';\n')
    return items
if __name__=='__main__':run()
