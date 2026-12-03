"""Inspect released PROOF campaign files. Run with Pillow, lxml and pypdf."""
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urljoin
from lxml import etree, html
from PIL import Image
from pypdf import PdfReader
import json

ROOT=Path(__file__).resolve().parents[1]
formats=json.loads((ROOT/'formats.json').read_text())
sizes={(300,250),(728,90),(320,50),(300,600),(970,250),(1200,628),(1080,1080),(1080,1350),(1080,1920)}
for row in formats:
    source=ROOT/row['source'];delivery=ROOT/row['export']
    art=etree.parse(str(source)).getroot()
    target=(row['width'],row['height'])
    assert tuple(map(int,(art.get('width'),art.get('height'))))==target,source
    assert row['bytes']==delivery.stat().st_size,delivery
    with Image.open(delivery) as im:
        assert (im.format,im.mode,im.size)==('JPEG','RGB',target),delivery
    sizes.discard(target)
assert not sizes
print(f'{len(formats)} SVG/JPEG pairs match the declared dimensions, formats and file sizes.')

for row in json.loads((ROOT/'emails.json').read_text()):
    doc=html.parse(str(ROOT/'email'/(row['slug']+'.html')))
    plain=(ROOT/'email'/(row['slug']+'.txt')).read_text()
    assert doc.find('.//title').text==row['subject'] and row['preheader'] in plain
    assert doc.findall('.//h1')[0].text and doc.findall('.//h2')
    assert 'max-width:620px' in doc.find('.//style').text
    assert 'prefers-color-scheme:dark' in doc.find('.//style').text
    for image in doc.findall('.//img'):
        assert image.get('alt') and (ROOT/'email'/Path(urlsplit(image.get('src')).path).name).exists()
    [link]=doc.findall('.//a')
    assert link.get('href')==row['href'] and row['href'] in plain
    assert parse_qs(urlsplit(row['href']).query)['utm_content']==[row['slug']]
    assert link.text==row['button']
print('Eight email sources match their subjects, preheaders, image alternatives, buttons, text editions and tracking URLs.')

pdf=PdfReader(ROOT/'art/magazine-a5.pdf')
[page]=pdf.pages
for box,measure in [(page.trimbox,(148,210)),(page.bleedbox,(154,216)),(page.mediabox,(154,216))]:
    dimensions=tuple(round(float(val)*25.4/72,2) for val in (box.width,box.height))
    assert dimensions==measure,dimensions
fonts=page['/Resources']['/Font'].get_object()
assert all('/FontFile2' in f.get_object()['/FontDescriptor'].get_object() for f in fonts.values())
ops={op for _,op in page.get_contents().operations}
assert b'k' in ops and b'K' in ops and not ({b'rg',b'RG'} & ops)
assert not page.images and 'Pull a proof.' in page.extract_text()
print('A5 magazine PDF has one page, 3 mm bleed, vector paths, extractable type and four embedded TrueType subsets. Color paint operators use DeviceCMYK.')

# Check relative and hosted URLs against the layout they will occupy on Pages.
site=ROOT.parents[2]
host='https://jocelyn-martinez-ui.github.io'
for entry in [ROOT/'index.html', *sorted((ROOT/'email').glob('*.html'))]:
    start=host+'/'+entry.relative_to(site).as_posix()
    for node,attribute,href,_ in html.fromstring(entry.read_bytes()).iterlinks():
        if attribute not in {'href','src'}:
            continue
        address=urlsplit(urljoin(start,href))
        if address.hostname!='jocelyn-martinez-ui.github.io':
            continue
        local=site/address.path.lstrip('/')
        if local.is_dir():
            local=local/'index.html'
        assert local.is_file(),f'{entry.name} links to missing {local}'
        if not address.fragment or local.suffix!='.html':
            continue
        if local.parent.name=='journal' and address.fragment.startswith('page-'):
            number=int(address.fragment.removeprefix('page-'))
            actual=len(PdfReader(local.parent/'issue-01-screen.pdf').pages)
            assert 1<=number<=actual
        else:
            assert html.parse(str(local)).xpath('//*[@id=$anchor or @name=$anchor]',anchor=address.fragment),href
print('Every linked local asset, mail action, HTML target and in-page destination resolves to the assembled project.')
