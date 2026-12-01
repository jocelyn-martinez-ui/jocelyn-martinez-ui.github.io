"""Reposition the interrupt in BRUME's original 21-rib vector for each finish."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
original = ET.parse(HERE.parents[2] / 'identity' / 'register.svg')
record = original.find('{http://www.w3.org/2000/svg}path').attrib['d']
# Each complete rib in the original has three explicit, vertical path segments.
ribs = re.findall(r'M([\d.]+) ([\d.]+)V45 M([\d.]+) 45V57 M[\d.]+ 57V([\d.]+)', record)
assert len(ribs) == 21

for finish, band, ink in [('ivory',27,'#253528'), ('amber',42,'#33291c'), ('plum',56,'#ffe9da')]:
    paths = []
    for left, start, offset, end in ribs:
        start, end = float(start), float(end)
        for x, y1, y2 in [(left,start,min(end,band)), (offset,max(start,band),min(end,band+14)), (left,max(start,band+14),end)]:
            if y2 > y1:
                paths.append(f'M{x} {y1:g}V{y2:g}')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 216 100" role="img" aria-labelledby="t">'
           f'<title id="t">{finish.title()} light register, band at {band} percent</title>'
           f'<path id="registered-ribs" d="{" ".join(paths)}" fill="none" stroke="{ink}" stroke-width="2.6"/></svg>\n')
    (HERE / (finish + '.svg')).write_text(svg, encoding='utf-8')
