"""Build the delivery inventory and ZIP manifest. Optional --output writes a local ZIP."""
import argparse
import base64
import csv
import hashlib
import io
import json
import os
import struct
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

here = Path(__file__).resolve().parent
edition = here.parent
proof = edition.parent
repo = proof.parent
args = argparse.ArgumentParser()
args.add_argument('--output', type=Path)
option = args.parse_args()
manifest = here / 'package.json'
inventory = here / 'asset-inventory.csv'

def files(root):
    return sorted(p for p in root.rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts and p.suffix != '.pyc'
                  and not any(t.startswith('.') for t in p.relative_to(root).parts))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

with inventory.open('w', newline='', encoding='utf-8') as stream:
    writer = csv.writer(stream)
    writer.writerow(('Channel','Repository path','Bytes','SHA-256'))
    for path in files(edition):
        if path not in (manifest, inventory):
            writer.writerow((path.relative_to(edition).parts[0], path.relative_to(repo), path.stat().st_size, digest(path)))

members = {'README.md': here/'README.md'}
def add(path, arc=None):
    members[arc or 'edition/'+path.relative_to(edition).as_posix()] = path
for name in ('asset-inventory.csv','production-tracker.csv','audit.md'):
    add(here/name)
for name in ('source.zip','issue-01-screen.pdf','issue-01-print.pdf','preflight.html','plates.json','spread-material.webp','type-detail.webp'):
    add(edition/'journal'/name)
for name in ('print/proof-print-room.zip','image/proof-image-masters.zip','image/assets/acetate-source.jpg','image/assets/fold-final.webp','image/assets/index-final.webp','image/assets/signal-final.webp','motion/motion-handoff.zip'):
    add(edition/name)
for folder in ('motion/renders','motion/captions','review','campaign','capabilities/files'):
    for path in files(edition/folder):
        add(path)
add(edition/'capabilities/README.md')
for path in [proof/'marketing/ads'/n for n in ('landscape-read.svg','portrait-process.svg','display-banner.svg')]+[proof/'marketing/social/story-01.svg']:
    # Match the published relative paths used by the campaign masters.
    add(path,'marketing/'+path.relative_to(proof/'marketing').as_posix())

buffer = io.BytesIO()
data = []
with ZipFile(buffer, 'w', compression=ZIP_STORED) as bundle:
    for arc,path in members.items():
        content = path.read_bytes()
        entry = ZipInfo(arc, (2026,12,2,0,0,0))
        entry.external_attr = 0o100644 << 16
        bundle.writestr(entry, content)
        data.append({'url':os.path.relpath(path,here), 'size':len(content), 'sha256':hashlib.sha256(content).hexdigest()})
with ZipFile(buffer) as check:
    assert check.testzip() is None
    raw = buffer.getvalue()
    for entry, record in zip(check.infolist(),data):
        offset = entry.header_offset
        name_length, extra_length = struct.unpack_from('<HH',raw,offset+26)
        header = raw[offset:offset+30+name_length+extra_length]
        record['header']=base64.b64encode(header).decode('ascii')
    directory = base64.b64encode(raw[check.start_dir:]).decode('ascii')
manifest.write_text(json.dumps({'bytes':len(raw),'files':data,'directory':directory},separators=(',',':'))+'\n')
if option.output:
    option.output.write_bytes(raw)
print(f'{len(data)} verified entries, {len(raw):,} ZIP bytes')
