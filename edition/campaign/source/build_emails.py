"""Generate the eight source emails, text editions and review metadata."""
from pathlib import Path
from html import escape as esc
from urllib.parse import urlencode
import json

ROOT=Path(__file__).resolve().parents[1]
MAIL=ROOT/'email'
BASE='https://jocelyn-martinez-ui.github.io/proof/'
PAPER='#f2efe8'; INK='#181917'; ORANGE='#ff542d'; ACID='#dbfa36'
# objective, audience, subject, preview, headline, intro, image, alt,
# three editorial modules, button, landing URL, visual arrangement
MESSAGES=[
 ('launch','Publication launch','Introduce Issue 01 and open its reader.','Independent publication readers',
  'PROOF Issue 01 is open','Between intention and execution, there is a sheet you can still change.',
  'Pull a proof.','Between Intention and Execution follows a printed idea from the first crop to the last inspection. Open the issue where the work begins, at the proof table.',
  'fold-section','An acid-yellow field with a stack of proof sheets lifted at one edge.',
  [('Inside the edition','Observation opens on the choices a crop makes for us.'),('At the table','Material and Revision look at what a change costs once it reaches paper.')],
  'Read Issue 01','edition/journal/','cover'),
 ('studio','Studio introduction','Introduce the studio through an inspectable design decision.','Creative teams and prospective collaborators',
  'A studio built around the proof','Meet the practice through the objects and files it makes.',
  'At the table.','PROOF is an independent studio concept built around an ordinary question. What changes when a promising layout has to become a usable file?',
  'studio-table','Studio concept image of an open publication, a ruler and transparent color sheets.',
  [('Editorial','Publications carry an idea through paper, images and a sequence of pages.'),('Production','Working files show how scale, copy and reproduction change the design.')],
  'Visit the studio','','letter'),
 ('preview','Editorial preview','Move readers from an excerpt into the Material chapter.','Readers who opened the edition announcement',
  'Inside the Material chapter','One transparent sheet can change the order in which a page is read.',
  'Through a sheet.','Place a colored film over a spread. The type stays still, yet the darker image recedes and a pale patch takes on weight. Material becomes an editor.',
  'spread-detail','Cropped spread with bright transparent film laid across a monochrome photograph.',
  [('A reading exercise','Follow the darkest edge before reading the headline. Lift the overlay and follow it again.'),('In the issue','The Material chapter gathers studies of surface, light and scale.')],
  'Open Material','edition/journal/#page-10','feature'),
 ('process','Production feature','Show a revision and invite readers to inspect the working proof.','Design practitioners and production teams',
  'What changes at revision?','A close crop can fix one problem and introduce a second.',
  'Between drafts.','A tighter crop brings the object forward, but it can also pull a fold through the headline. A production review looks at both decisions on the same sheet.',
  'contact-wall','A wall of editorial studies with orange marks and alternative image crops.',
  [('First pass','Mark the first point of attention. Read the proof at its intended size.'),('Second pass','Compare the crop and headline together. Trace the alteration in the revision record.')],
  'Inspect Revision','edition/journal/#page-16','steps'),
 ('event','Event invitation','Preview a seat reservation for the concept launch event.','Design students and studio subscribers',
  'An invitation to Open proof','21 January 2027 · 18:00 UTC · Online proof table.',
  'Open proof.','Join a fictional open-table session on what happens between a promising first layout and a signed-off file. The invitation includes a sample seat reservation.',
  'fold-section','A section through twelve lifted sheets with a narrow orange insert.',
  [('21 January 2027','18:00 UTC / 12:00 Central (CST). Online session.'),('At the table','A spread, a transit panel and their production proofs.')],
  'Preview a seat','edition/campaign/#invitation','invite'),
 ('reminder','Purchase reminder','Demonstrate purchase consideration and route to the sample edition.','Readers considering the fictional print edition',
  'Take another look at the print edition','Inspect the pages and format before choosing a copy.',
  'Still on your desk?','Before a publication earns shelf space, it has to earn a second read. Return to the edition to inspect its pages and preview the print decision.',
  'spread-detail','Open publication photographed at its printed edge, with translucent colored material.',
  [('Print preview','A bound issue keeps the sequence and facing-page relationships intact.'),('What to inspect','See the full spread, then read the same page at text size.')],
  'Preview the edition','edition/journal/','letter'),
 ('newsletter','Studio newsletter','Deliver a compact digest with a single lead story.','Returning readers and editorial peers',
  'Desk notes / The release issue','A proof table dispatch on the decisions that survive export.',
  'Desk notes.','Three things left on the desk after Release: a folded signature, a crop that travels, and the marked proof that explains the choice.',
  'studio-table','Overhead studio table with an open issue and overlapping translucent samples.',
  [('01 / Fold','A page changes neighbors when the stack becomes a signature.'),('02 / Crop','The same image needs a different entry point in a narrow strip.'),('03 / Release','The file name and the marked approval should identify the same version.')],
  'Read Release','edition/journal/#page-20','digest'),
 ('thanks','Subscriber appreciation','Thank readers and provide a useful return to the issue.','Subscribers who followed the publication sequence',
  'A page to keep','A short reading exercise from the proof table, with our thanks.',
  'Keep this page.','Thank you for spending time with the edition. Here is a small exercise to take into the next project. Print one spread at half size and give yourself five seconds to read it.',
  'contact-wall','A pinboard with proofs at different scales, showing which compositions hold together.',
  [('Look again','Name the first thing you saw. Compare it with the designer’s intended opening.'),('Keep the record','Write one instruction precise enough for another designer to act on.')],
  'Revisit Observation','edition/journal/#page-4','closing'),
]


def url(path,slug):
    dest=BASE+path
    base,sep,anchor=dest.partition('#')
    return base+'?'+urlencode(dict(utm_source='proof_journal',utm_medium='email',utm_campaign='issue_01',utm_content=slug))+sep+anchor


def row(fragment):
    return '<tr><td>'+fragment+'</td></tr>'


def panel(fragment,top=14,bottom=14,color=PAPER,kind='paper'):
    return f'<tr><td class="pad {kind}" bgcolor="{color}" style="background-color:{color};color:{INK};padding:{top}px 34px {bottom}px">{fragment}</td></tr>'


def text(s,size=17,serif=False):
    family='Georgia,Times New Roman,serif' if serif else 'Arial,Helvetica,sans-serif'
    return f'<p style="margin:0;font-family:{family};font-size:{size}px;line-height:1.45">{esc(s)}</p>'


def lineitem(heading,body,closing=False):
    return f'<div style="border-top:1px solid #8a8983;padding-top:10px"><h2 style="font-family:Arial,Helvetica,sans-serif;font-size:17px;line-height:1.25;margin:0 0 3px">{esc(heading)}</h2>{text(body,16,closing)}</div>'


def generate(m):
    slug,label,goal,audience,subject,preview,headline,intro,pic,alt,modules,button,path,layout=m
    destination=url(path,slug)
    front=panel('<span class="word" style="font: bold 28px/1 Arial,Helvetica,sans-serif;letter-spacing:-2px">PROOF.</span><span style="font:12px/1.4 Courier New,monospace;display:block;margin:9px 0 0">STUDIO CORRESPONDENCE / ISSUE 01</span>',22,17)
    cue=panel(f'<div style="border-top:2px solid {INK};padding-top:13px;font:bold 13px/1.3 Courier New,monospace">{esc(label.upper())}</div>',0,9)
    background=ORANGE if layout in ('invite','cover') else PAPER
    headline_block=panel(f'<h1 class="headline" style="margin:0;font:bold 60px/1 Arial,Helvetica,sans-serif;letter-spacing:-3px">{esc(headline)}</h1>',22,25,background,'solid' if background==ORANGE else 'paper')
    intro_block=panel(text(intro,21,True),17,19)
    src=BASE+'edition/campaign/email/'+pic+'.jpg'
    picrow=row(f'<img src="{src}" width="600" alt="{esc(alt)}" style="width:100%;max-width:600px;height:auto;display:block;border:0;color:{INK};font:16px/1.5 Arial,Helvetica,sans-serif">')
    body=front+cue+headline_block
    if layout in ('cover','invite','feature'):
        body+=picrow+intro_block
    elif layout in ('letter','closing'):
        body+=intro_block
    else:
        body+=intro_block+picrow
    body+=''.join(panel(lineitem(a,b,layout=='closing'),6,10) for a,b in modules)
    if layout in ('letter','closing'):
        body+=picrow
    body+=panel(f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td class="button-cell" bgcolor="{INK}" style="background-color:{INK}"><a class="button" href="{esc(destination)}" style="display:inline-block;padding:15px 21px;color:#ffffff;font:bold 16px/1.2 Arial,Helvetica,sans-serif;text-decoration:none">{esc(button)}</a></td></tr></table>',18,28)
    body+=panel(text('PROOF studio correspondence. Fictional portfolio campaign by Jocelyn Martinez. This sample previews the message and its reading destination.',13),18,22,ACID,'solid')
    style='''html,body{margin:0;padding:0}table{border-collapse:collapse}a:focus{outline:3px solid #886200;outline-offset:2px}
@media only screen and (max-width:620px){.pad{padding-left:21px!important;padding-right:21px!important}.headline{font-size:45px!important;line-height:1.04!important;letter-spacing:-2px!important}}
@media(prefers-color-scheme:dark){.outside{background:#282925!important}.paper{background:#242522!important;color:#f2efe8!important}.paper h1,.paper h2,.paper p{color:#f2efe8!important}.paper div{border-color:#b1b1a6!important}.button-cell{background:#dbfa36!important}.button{color:#181917!important}.solid{color:#181917!important}}'''
    html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark"><title>{esc(subject)}</title><style>{style}</style></head>
<body class="outside" style="background:#dedbd5;margin:0;padding:0;-webkit-text-size-adjust:100%">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all" aria-hidden="true">{esc(preview)}</div>
<table class="outside" role="presentation" width="100%" bgcolor="#dedbd5" border="0" cellpadding="0" cellspacing="0"><tr><td align="center">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0"><tr><td><![endif]-->
<table role="presentation" width="100%" class="paper" bgcolor="{PAPER}" style="max-width:600px;background:{PAPER};color:{INK};text-align:left" border="0" cellpadding="0" cellspacing="0">
{body}</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></body></html>'''
    (MAIL/f'{slug}.html').write_text(html+'\n')
    plain=[f'Subject: {subject}',f'Preheader: {preview}','',headline,'',intro,'']
    plain += [a+'\n'+b+'\n' for a,b in modules]
    plain += [button,destination,'','PROOF studio correspondence. Fictional portfolio campaign by Jocelyn Martinez.']
    (MAIL/f'{slug}.txt').write_text('\n'.join(plain)+'\n')
    return dict(slug=slug,label=label,objective=goal,audience=audience,subject=subject,preheader=preview,picture=pic,imageAlt=alt,button=button,href=destination)


if __name__=='__main__':
    MAIL.mkdir(exist_ok=True)
    (ROOT/'emails.json').write_text(json.dumps([generate(m) for m in MESSAGES],indent=2)+'\n')
