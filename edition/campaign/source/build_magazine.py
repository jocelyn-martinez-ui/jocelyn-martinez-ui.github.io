"""One A5 journal-launch advertisement with 3 mm bleed on all sides.
Python 3 + ReportLab; set PROOF_FONT_DIR to a directory with Liberation TTFs.
"""
from math import pi, sin
from pathlib import Path
import os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
FONT=Path(os.environ.get('PROOF_FONT_DIR','/usr/share/fonts/truetype/liberation'))
for name,file in [('ProofSans','LiberationSans-Regular.ttf'),('ProofBold','LiberationSans-Bold.ttf'),('ProofSerif','LiberationSerif-Italic.ttf'),('ProofMono','LiberationMono-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))

W,H=154*mm,216*mm
ink,stock,signal=CMYKColor(0,0,0,1),CMYKColor(0,0,0,0),CMYKColor(0,.75,.83,0)
c=Canvas(str(ROOT/'art/magazine-a5.pdf'),pagesize=(W,H),initialFontName='ProofSans',pageCompression=1)
c.setTitle('PROOF — Issue 01 magazine advertisement')
c.setAuthor('PROOF / Jocelyn Martinez portfolio')
c.setTrimBox((3*mm,3*mm,151*mm,213*mm));c.setBleedBox((0,0,W,H))
def line(x,y,x2,y2,width=.75):
    c.setStrokeColor(ink);c.setLineWidth(width);c.line(x,H-y,x2,H-y2)
def copy(x,y,f,size,s,tracking=0):
    t=c.beginText(x,H-y);t.setFillColor(ink);t.setFont(f,size);t.setCharSpace(tracking);t.textLine(s);c.drawText(t)

c.setFillColor(stock);c.rect(0,0,W,H,stroke=0,fill=1)
copy(28,45,'ProofBold',28,'PROOF.',-1.6)
copy(281,40,'ProofMono',8.3,'THE DESIGN JOURNAL')
line(28,59,409,59,1.1)
copy(26,127,'ProofBold',63,'Pull a proof.',-3.8)
copy(29,160,'ProofSerif',20,'Between intention and execution.')
# View of the glued edge. All sheets share one hinge, with increasing tip lift.
c.saveState();c.translate(8,H-181);c.scale(1.10,-1.10)
c.setLineJoin(1)
for n in range(12):
    t=n/11;s=sin(t*pi/2);a=346-68*s**2;b=230-199*s;cy=239-36*s
    p=c.beginPath();p.moveTo(14,230);p.curveTo(106,230+2*t,170,cy,a,b)
    p.lineTo(a+72,b-29);p.curveTo(238,cy-48,177,150,103,174);p.close()
    c.setFillColor(signal if n in (6,11) else stock);c.setStrokeColor(ink);c.setLineWidth(1.65)
    c.drawPath(p,stroke=1,fill=1)
c.restoreState()
line(28,473,409,473,1.1)
copy(28,497,'ProofMono',8,'ISSUE 01 / INDEPENDENT PUBLISHING')
copy(28,524,'ProofSans',13.5,'A journal about the decisions a finished page conceals.')
copy(28,544,'ProofSans',13.5,'Read from the first crop to the final release.')
copy(28,578,'ProofBold',11,'Open the issue')
copy(122,578,'ProofMono',7.4,'jocelyn-martinez-ui.github.io/proof/edition/journal/')
c.linkURL('https://jocelyn-martinez-ui.github.io/proof/edition/journal/',(25,H-586,410,H-562))
c.showPage();c.save()
