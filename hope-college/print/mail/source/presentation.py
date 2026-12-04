"""Build the coordinated paper presentation and two editorial details from the actual proof."""
from pathlib import Path
import numpy as np
import fitz
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent
PROOF = OUT / 'studio-edition.pdf'
LANCZOS = Image.Resampling.LANCZOS


def proof_crop(page, box=None, magnification=2):
    b = page.trimbox
    area = b if box is None else fitz.Rect(b.x0+box[0], b.y0+box[1], b.x0+box[2], b.y0+box[3])
    px = page.get_pixmap(matrix=fitz.Matrix(magnification, magnification), clip=area, alpha=False)
    return Image.frombytes('RGB', (px.width, px.height), px.samples)


def paper_surface(size):
    """Warm gray bookcloth board with broad window light and a fine woven surface."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    rg = np.random.default_rng(470)
    daylight = (1-x/w)*7 + (1-y/h)*4 + 3*np.cos((x+y)/510)
    weave = 0.7*np.sin(x*1.4)+0.6*np.sin(y*1.63)+rg.normal(0,0.95,(h,w))
    values = np.array([173,170,155],dtype='float32') + (daylight+weave)[:,:,None]
    return Image.fromarray(np.uint8(np.clip(values,0,255))).convert('RGBA')


def mounted(desk, original, width, center, angle, *, fold=False):
    height = round(original.height * width/original.width)
    sheet = original.resize((width,height),LANCZOS)
    arr=np.asarray(sheet).astype('float32')
    y,x=np.ogrid[:height,:width]
    surface=1-0.016*x/width-0.009*y/height
    if fold:
        # Two light letter folds, shown on the presentation only.
        for frac in (1/3,2/3):
            delta=y-height*frac
            surface=surface-0.020*np.exp(-((delta-2)/3.1)**2)+0.012*np.exp(-((delta+2)/2.6)**2)
    arr=arr*surface[:,:,None]*np.array([1.0,.995,.972])[None,None,:]
    plate=Image.fromarray(np.uint8(np.clip(arr,0,255))).convert('RGBA')
    plate=plate.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    left,top=round(center[0]-plate.width/2),round(center[1]-plate.height/2)
    alpha=plate.getchannel('A')
    for dx,dy,blur,opacity in [(9,17,15,.22),(3,5,4,.22),(0,2,1,.13)]:
        mask=Image.new('L',desk.size)
        mask.paste(alpha,(left+dx,top+dy)); mask=mask.filter(ImageFilter.GaussianBlur(blur))
        layer=Image.new('RGBA',desk.size,(45,41,32,0))
        layer.putalpha(mask.point(lambda a:round(a*opacity)))
        desk.alpha_composite(layer)
    desk.alpha_composite(plate,(left,top))


def save(img, path, max_width, quality):
    img=img.convert('RGB')
    if img.width>max_width:
        img=img.resize((max_width,round(img.height*max_width/img.width)),LANCZOS)
    img.save(OUT/path,'WEBP',quality=quality,method=6)


def main():
    with fitz.open(PROOF) as doc:
        desk=paper_surface((1800,1200))
        envelope=proof_crop(doc[0]); letter=proof_crop(doc[2]); reply=proof_crop(doc[3]); card=proof_crop(doc[5])
        # The mailer, response slip, and appreciation card can be seen first at left;
        # the taller type and student portrait on the unfolded letter remain unobstructed.
        mounted(desk,envelope,890,(501,284),6)
        mounted(desk,reply,742,(472,676),4)
        mounted(desk,card,462,(670,946),-7)
        mounted(desk,letter,746,(1315,599),-4,fold=True)
        save(desk,'desk-edition.webp',1800,85)
        save(desk,'desk-edition-900.webp',900,84)
        detail=proof_crop(doc[2],(23,62,592,256),3)
        save(detail,'letter-detail.webp',1560,88)
        # The left-side margin, opening greeting and first paragraph fit one mobile crop.
        note=proof_crop(doc[2],(28,260,583,446),2.1)
        save(note,'letter-copy.webp',1200,84)
        save(proof_crop(doc[7],magnification=1.55),'poster.webp',1180,84)


if __name__=='__main__':
    main()
