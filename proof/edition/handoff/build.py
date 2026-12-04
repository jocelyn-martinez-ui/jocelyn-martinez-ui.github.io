"""Build the delivery inventory and compressed production ZIP with the Python standard library."""
import argparse
import csv
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

here = Path(__file__).resolve().parent
edition = here.parent
proof = edition.parent
repo = proof.parent
args = argparse.ArgumentParser()
args.add_argument('--output', type=Path)
option = args.parse_args()
archive = here / 'PROOF-production.zip'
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
        if path not in (archive, inventory):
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
for folder in ('motion/renders','motion/masters','motion/captions','review','campaign','capabilities/files'):
    for path in files(edition/folder):
        add(path)
add(edition/'capabilities/README.md')
for path in [proof/'marketing/ads'/n for n in ('landscape-read.svg','portrait-process.svg','display-banner.svg')]+[proof/'marketing/social/story-01.svg']:
    # Match the published relative paths used by the campaign masters.
    add(path,'marketing/'+path.relative_to(proof/'marketing').as_posix())

target = option.output or archive
with ZipFile(target, 'w', compression=ZIP_DEFLATED, compresslevel=6) as bundle:
    for arc,path in members.items():
        entry = ZipInfo(arc, (2026,12,2,0,0,0))
        entry.external_attr = 0o100644 << 16
        bundle.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=6)
with ZipFile(target) as check:
    assert check.testzip() is None
    for arc,path in members.items():
        assert hashlib.sha256(check.read(arc)).hexdigest() == digest(path)
print(f'{len(members)} verified entries, {target.stat().st_size:,} ZIP bytes')
