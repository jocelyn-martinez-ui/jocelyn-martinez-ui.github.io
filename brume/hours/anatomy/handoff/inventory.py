"""Inventory the BRUME review edition. Run from any directory in the checkout."""
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image
import fitz

HERE = Path(__file__).resolve().parent
BRUME = HERE.parents[2]
ROOT = BRUME.parent
OUT = HERE / 'inventory.csv'
DISPLAY = 'brume/hours/display/'
EMAIL = 'brume/hours/email/'
SOCIAL = 'brume/hours/social/'
ANATOMY = 'brume/hours/anatomy/'

def derivative_source(path):
    if path.startswith(DISPLAY) and any(part in path for part in ('/artwork/', '/exports/', '/html5/', '/proofs/', '/brume-borrowed-hours-display.zip', '/delivery.csv', '/weights.js')):
        return DISPLAY+'source/layouts.py + '+DISPLAY+'source/build.py'
    if path.startswith(EMAIL) and (path.endswith(('.html','.txt','.jpg','.webp')) and not path.endswith('index.html')):
        return EMAIL+'build.py' if '/proofs/' not in path else EMAIL+' (rendered HTML, see proof record)'
    if path.startswith(SOCIAL) and ('film-borrowed-hours' in path):
        return ANATOMY+'motion/source/render.py'
    if path.startswith(SOCIAL) and ('/exports/' in path or path.endswith(('.zip','.csv'))):
        return SOCIAL+'source/build.py'
    if path.startswith(ANATOMY+'motion/exports/'):
        return ANATOMY+'motion/source/render.py'
    if path.startswith(ANATOMY+'material/plum-'):
        return ANATOMY+'material/source/build-grade.py'
    if path.startswith(ANATOMY+'print/') and not path.endswith(('.py','.md','.html')):
        return ANATOMY+'print/build_carton.py'
    if path.startswith(ANATOMY+'selected-work/') and path.endswith(('.pdf','.webp','.zip')):
        return ANATOMY+'selected-work/build.py'
    if path.startswith(ANATOMY+'identity/') and path.endswith('.svg'):
        return 'brume/identity/register.svg + '+ANATOMY+'identity/build.py'
    if path.startswith('brume/print/svg/'): return 'brume/print/build_print.py'
    if path.startswith('brume/print/mockups/'): return 'brume/print/build_mockups.py'
    return ''

def measure(p):
    ext=p.suffix.lower()
    if ext in ('.jpg','.jpeg','.png','.webp','.gif','.psd'):
        with Image.open(p) as im:
            return f'{im.width} × {im.height} px'+(f'; {im.n_frames} frames' if ext=='.gif' else '')
    if ext=='.svg':
        node=ET.parse(p).getroot()
        if 'height' in node.attrib and 'width' in node.attrib:
            return node.get('width')+' × '+node.get('height')
        return 'viewBox '+node.get('viewBox','')
    if ext=='.pdf':
        with fitz.open(p) as doc:
            page=doc[0].rect
            return f'{len(doc)} pages; {page.width*25.4/72:.1f} × {page.height*25.4/72:.1f} mm (first sheet)'
    if ext in ('.fig','.zip') and zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:return f'{len(z.namelist())} archive entries'
    if ext=='.mp4':
        raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration,avg_frame_rate','-of','json',str(p)])
        stream=json.loads(raw)['streams'][0]
        return f"{stream['width']} × {stream['height']} px; {float(stream['duration']):.2f} s; {stream['avg_frame_rate']} fps"
    return ''

def paths():
    for p in sorted(BRUME.rglob('*')):
        if p.is_file() and p!=OUT and not any(t.startswith('.') or t=='__pycache__' for t in p.relative_to(BRUME).parts):
            yield p

@lru_cache
def destinations():
    result={}
    with (ROOT/DISPLAY/'delivery.csv').open() as f:
        for r in csv.DictReader(f): result[DISPLAY+r['asset']]=r['landing_url']
    with (ROOT/SOCIAL/'placements.csv').open() as f:
        for r in csv.DictReader(f): result[SOCIAL+'exports/'+r['File']]=r['Click-through destination']
    return result

if __name__=='__main__':
    with OUT.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['repository_path','format','dimensions_or_structure','bytes','sha256','source_or_recipe','trafficking_url'])
        for p in paths():
            path=str(p.relative_to(ROOT))
            writer.writerow([path,p.suffix[1:].upper(),measure(p),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),derivative_source(path),destinations().get(path,'')])
