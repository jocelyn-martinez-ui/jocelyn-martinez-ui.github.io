"""Assemble the studio contact sheet from the actual HTML screenshots."""
import argparse
import shutil
from pathlib import Path
from PIL import Image
from render_proofs import ROOT, compose

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('capture_directory', type=Path, help='Output of capture_webkit.py')
args = parser.parse_args()
slots = [('launch', 600), ('alumni', 375), ('thank-you', 375)]
images = {}
for name, width in slots:
    with Image.open(args.capture_directory/f'{name}-{width}.png') as capture:
        images[name, width] = capture.convert('RGB')
(ROOT/'proofs').mkdir(exist_ok=True)
compose(images, 'WebKit proof')
shutil.copyfile(args.capture_directory/'browser-checks.csv', ROOT/'proofs/browser-checks.csv')
