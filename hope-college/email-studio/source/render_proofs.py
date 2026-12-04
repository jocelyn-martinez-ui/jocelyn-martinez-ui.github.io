"""Render real HTML specimens in Chromium at desktop and mobile widths and assemble the case-study plate."""
import argparse
import csv
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/"manifest.json").read_text())
PAPER = "#eff2f3"
NAVY = "#002244"
RUST = "#994117"
SUBTLE = "#9d9a8e"


def proof_font(size, serif=False):
    directory=Path('/usr/share/fonts/truetype/liberation')
    path=directory/('LiberationSerif-Regular.ttf' if serif else 'LiberationSans-Regular.ttf')
    return ImageFont.truetype(str(path),size) if path.is_file() else ImageFont.load_default(size=size)


def capture(browser, slug, w, scale=1):
    page=browser.new_page(viewport={"width":w,"height":830},device_scale_factor=scale)
    url=(ROOT/"previews"/(slug+".html")).as_uri()
    page.goto(url,wait_until="load")
    findings=page.evaluate("""() => ({
        width: window.innerWidth,
        documentWidth: Math.max(document.documentElement.scrollWidth,document.body.scrollWidth),
        loaded: [...document.images].every(i=>i.complete&&i.naturalWidth>0),
        title: document.querySelector('h1')?.innerText || '',
        buttons: [...document.querySelectorAll('a')].filter(a=>a.getBoundingClientRect().width>0).length
    })""")
    assert findings['documentWidth']<=w+1 and findings['loaded'] and findings['title'] and findings['buttons']>=3,(slug,w,findings)
    from io import BytesIO
    shot=Image.open(BytesIO(page.screenshot(type="png"))).convert("RGB")
    page.close()
    return shot


def compose(shots, caption="browser proof"):
    # Crops are true CSS-pixel renders from the same templates as the public iframe gallery.
    art=Image.new("RGB",(1480,876),PAPER)
    d=ImageDraw.Draw(art)
    d.line((58,90,1422,90),fill=SUBTLE,width=2)
    d.text((58,43),"DONOR CORRESPONDENCE",font=proof_font(20),fill=NAVY)
    d.text((1420,45),"ROOM TO LEARN  /  HTML EDITION",font=proof_font(17),fill=RUST,anchor="ra")
    sizes=[("launch",600,"Scholarship launch","600 px",58,132,558,638),
           ("alumni",375,"Alumni newsletter","375 px",652,132,377,638),
           ("thank-you",375,"Donor acknowledgment","375 px",1064,132,358,638)]
    for name,w,label,size,x,y,dw,dh in sizes:
        frame=shots[name,w]
        shown_h=round(dh/dw*frame.width)
        if shown_h>frame.height: raise ValueError("The screenshot does not cover the composition")
        frame=frame.crop((0,0,frame.width,shown_h)).resize((dw,dh),Image.Resampling.LANCZOS)
        art.paste(frame,(x,y))
        d.rectangle((x,y,x+dw,y+dh),outline=SUBTLE,width=1)
        d.text((x,y+dh+17),label,font=proof_font(24,True),fill=NAVY)
        d.text((x,y+dh+51),size+" "+caption,font=proof_font(17),fill=RUST)
    art.save(ROOT/'proofs/correspondence-spread.webp',quality=87,method=6)
    mobile=shots['alumni',375]
    mobile=mobile.crop((0,0,mobile.width,round(555*mobile.width/375)))
    mobile.save(ROOT/'proofs/alumni-mobile.webp',quality=86,method=6)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--browser', default=shutil.which('chromium') or shutil.which('google-chrome'))
    args=parser.parse_args()
    wanted={('launch',600),('alumni',375),('thank-you',375)}
    proof_rows=[];shots={}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as runner:
        options={'executable_path':args.browser} if args.browser else {}
        browser=runner.chromium.launch(**options,args=['--no-sandbox'])
        for item in DATA:
            name=item['slug']
            for width in (320,375,600,768):
                keep=(name,width) in wanted
                output=capture(browser,name,width,2 if keep else 1)
                proof_rows.append({"message":name,"viewport_px":width,"all_images_decoded":"pass","width_fit":"pass","live_title_and_links":"pass"})
                if keep:shots[name,width]=output
        browser.close()
    (ROOT/'proofs').mkdir(exist_ok=True)
    compose(shots)
    with (ROOT/'proofs/browser-checks.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(proof_rows[0]));writer.writeheader();writer.writerows(proof_rows)
    print(f"{len(proof_rows)} email viewport checks passed; produced two artwork crops.")


if __name__=='__main__':
    main()
