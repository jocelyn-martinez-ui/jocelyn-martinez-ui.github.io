"""Reframe recovered, credited working plates for email attachments. Run from any directory."""
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT.parent / 'photo/assets'
CROPS = (
    ('bench-portrait', 'studio-print.jpg', (812, 1000), (.69,.50), False),
    ('work-in-detail', 'studio-print.jpg', (1200, 576), (.55,.81), True),
    ('campus-panorama', 'campus-print.jpg', (1200, 510), (.5,.46), True),
    ('campus-door', 'campus-print.jpg', (520, 760), (.57,.55), False),
    ('press-detail', 'studio-print.jpg', (1200, 420), (.42,.89), False),
)
for name, original, size, center, muted in CROPS:
    with Image.open(PHOTOS / original) as source:
        pic = ImageOps.fit(source.convert('RGB'), size, centering=center, method=Image.Resampling.LANCZOS)
    if muted:
        gray=ImageOps.grayscale(pic)
        inkprint=ImageOps.colorize(gray, '#172d37', '#f6efe0')
        pic=Image.blend(inkprint,pic,.13)
    pic.save(ROOT / 'assets' / (name+'.jpg'), quality=84, optimize=True, progressive=True)
