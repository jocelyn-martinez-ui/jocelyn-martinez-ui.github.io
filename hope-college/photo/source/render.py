"""Rebuild the responsive, tone-corrected image set. Requires Pillow and NumPy."""
from pathlib import Path
from io import BytesIO
import csv
from hashlib import sha256
import numpy as np
from PIL import Image, ImageCms, ImageOps

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / 'assets'
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))
PROFILE = SRGB.tobytes()
CAMPUS_CREDIT = 'Graves Hall at Hope College, MSwierenga, 2023. CC BY-SA 4.0. Color correction and crops for Room to Learn. https://creativecommons.org/licenses/by-sa/4.0/'
STUDIO_CREDIT = 'Anna Atkins. Ferns. Specimen of Cyanotype, 1840s. National Gallery of Art, R. K. Mellon Family Foundation, 2007.15.1. Public domain. Cropped for Room to Learn.'
# Channel anchors are input/output pairs on the 8-bit scale.
GRADES = {
    'graves': {
        'tone': [(0,4),(34,33),(88,96),(144,155),(207,211),(255,249)],
        'red': [(0,1),(100,104),(205,210),(255,254)],
        'blue': [(0,3),(100,98),(205,200),(255,249)],
        'local': [(0,0),(55,66),(123,143),(200,208),(255,255)],
        'center': (.53,.50), 'radii': (.38,.29)},
    'studio': {
        'tone': [(0,0),(40,39),(92,94),(155,160),(212,216),(255,255)],
        'red': [(0,0),(120,120),(205,206),(255,255)],
        'blue': [(0,0),(120,120),(205,205),(255,255)],
        'local': [(0,0),(45,47),(105,109),(194,198),(255,255)],
        'center': (.34,.48),'radii': (.23,.36)}
}

def source(name):
    im = ImageOps.exif_transpose(Image.open(HERE / name))
    if im.info.get('icc_profile'):
        profile = ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile']))
        return ImageCms.profileToProfile(im, profile, SRGB, outputMode='RGB')
    return im.convert('RGB')

def lut(points):
    xp, yp = zip(*points)
    return np.rint(np.interp(np.arange(256), xp, yp)).astype('uint8').tolist()

def mask_image(size, center, radii):
    # A smooth elliptical mask lets the localized exposure fade into the whole frame.
    y, x = np.mgrid[0:384,0:512]
    radius = ((x/511-center[0])/radii[0])**2 + ((y/383-center[1])/radii[1])**2
    mix = np.clip(1-radius,0,1)
    mix = mix*mix*(3-2*mix)
    return Image.fromarray(np.rint(255*mix).astype('uint8')).resize(size,Image.Resampling.BICUBIC)

def treatment(original, key):
    k = GRADES[key]
    r,g,b = original.split()
    balanced = Image.merge('RGB',(r.point(lut(k['red'])),g,b.point(lut(k['blue']))))
    global_grade = balanced.point(lut(k['tone'])*3)
    local_grade = global_grade.point(lut(k['local'])*3)
    mask = mask_image(original.size,k['center'],k['radii'])
    return global_grade, local_grade, mask, Image.composite(local_grade,global_grade,mask)

def plate(im, box, size):
    return ImageOps.fit(im.crop(box),size,Image.Resampling.LANCZOS)

def export(im, name, quality, credit, dpi=72):
    target = ASSETS / name
    if target.suffix=='.webp':
        im.save(target, 'WEBP', quality=quality, method=6, icc_profile=PROFILE)
        return
    exif = Image.Exif(); exif[270]=credit; exif[33432]=credit
    im.save(target, 'JPEG', quality=quality, optimize=True, progressive=True, subsampling=0 if dpi==300 else 2,icc_profile=PROFILE,exif=exif,dpi=(dpi,dpi))

def run():
    ASSETS.mkdir(exist_ok=True)
    campus = source('graves-original.jpg')
    _,_,_,corrected = treatment(campus,'graves')
    wide = (0,245,4080,2540)
    tall = (1069,95,3389,2995)
    output = [('campus-wide.jpg',wide,(1600,900),87),('campus-wide.webp',wide,(1600,900),81),
        ('campus-800.webp',wide,(800,450),79),('campus-tall.webp',tall,(720,900),81),
        ('campus-email.jpg',(150,370,3930,1882),(1200,480),84),
        ('campus-print.jpg',(0,40,4080,3032),(3150,2310),92)]
    for file,box,size,q in output:
        export(plate(corrected,box,size),file,q,CAMPUS_CREDIT,300 if 'print' in file else 72)
    for name,im in [('before',campus),('after',corrected)]:
        export(plate(im,(360,300,3800,2670),(900,620)),f'campus-{name}.webp',83,CAMPUS_CREDIT)
    studio = source('studio-source.jpg')
    _,_,_,graded = treatment(studio,'studio')
    for name,im in [('before',studio),('after',graded)]:
        export(plate(im,(0,680,2795,2544),(900,600)),f'studio-{name}.webp',84,STUDIO_CREDIT)
    export(plate(graded,(0,50,2795,3544),(720,900)),'studio-tall.webp',83,STUDIO_CREDIT)
    export(plate(graded,(0,510,2795,2373),(1200,800)),'studio-wide.jpg',86,STUDIO_CREDIT)
    export(graded,'studio-print.jpg',93,STUDIO_CREDIT,300)

def write_specifications():
    with (HERE/'export-specifications.csv').open('w',newline='') as target:
        writer=csv.writer(target)
        writer.writerow(['File','Subject / status','Width (px)','Height (px)','Color encoding','Print placement at 300 ppi','SHA-256'])
        for file in sorted(ASSETS.iterdir()):
            if file.suffix not in ('.jpg','.webp'):
                continue
            with Image.open(file) as im:
                profile=ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile']))
                name=ImageCms.getProfileName(profile).strip()
                placement=f'{im.width/300:.2f} × {im.height/300:.2f} in' if 'print' in file.stem else 'Web output'
                credit='Credited editorial composite'
                if file.name.startswith('campus'):
                    credit='Graves Hall / MSwierenga CC BY-SA 4.0'
                elif file.name.startswith('studio'):
                    credit='Anna Atkins / National Gallery of Art / public-domain detail'
                writer.writerow([file.name,credit,im.width,im.height,name,placement,sha256(file.read_bytes()).hexdigest()])

if __name__ == '__main__':
    run()
    write_specifications()
