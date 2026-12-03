"""Inspect the exported PDF objects. Run from the unzipped source next to the PDFs."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import fitz
from pypdf import PdfReader

PT_PER_MM = 72 / 25.4


def inspect_pdf(path, press):
    doc = fitz.open(path)
    pdf = PdfReader(path)
    pages = []
    fonts = set()
    operators = set()
    placements = []
    required_text = ['PROOF', 'Contents', 'A page begins', 'Where the', 'The edge', 'Three intervals',
                     'The measure', 'Read at two', 'Quantity of', 'A sheet changing', 'THE RETURNING',
                     'One sheet', 'What a shadow', 'Bring the plates', 'When the', 'First pass', 'Second pass',
                     'The same black', 'A matter of', 'The file after', 'A release note', 'Reading the',
                     'Colophon', 'The last impression']
    assert len(doc) == len(required_text)
    for index, (view, obj) in enumerate(zip(doc, pdf.pages)):
        assert required_text[index] in view.get_text(), (index + 1, 'unextractable chapter')
        for box in ('/TrimBox', '/BleedBox', '/MediaBox'):
            assert box in obj, (index + 1, box)
        trim = [float(i) / PT_PER_MM for i in obj.trimbox]
        media = [float(i) / PT_PER_MM for i in obj.mediabox]
        bleed = [float(i) / PT_PER_MM for i in obj.bleedbox]
        border = 3 if press else 0
        want = [0, 0, 148 + 2*border, 210 + 2*border]
        for actual, specified in [(trim, [border, border, 148+border, 210+border]), (media,want), (bleed,want)]:
            assert max(abs(x-y) for x,y in zip(actual,specified)) < .01
        for item in obj['/Resources']['/Font'].get_object().values():
            font = item.get_object()
            assert '/FontFile2' in font['/FontDescriptor'] and '/ToUnicode' in font
            fonts.add(str(font['/BaseFont']).split('+')[-1])
        for _, op in obj.get_contents().operations: operators.add(op.decode('ascii'))
        for info in view.get_image_info():
            a,b,c,d,_,_=info['transform']
            x_ppi = info['width']*72/math.hypot(a,b)
            y_ppi = info['height']*72/math.hypot(c,d)
            assert min(x_ppi,y_ppi) >= 300
            assert info['cs-name'] == ('DeviceCMYK' if press else 'DeviceRGB')
            placements.append(dict(page=index+1,pixels=[info['width'],info['height']],ppi=[round(x_ppi,1),round(y_ppi,1)],space=info['cs-name']))
        for block in view.get_text('dict')['blocks']:
            if block['type'] != 0: continue
            for line in block['lines']:
                for span in line['spans']:
                    box=fitz.Rect(span['bbox'])
                    trim_pt=fitz.Rect(border*PT_PER_MM,border*PT_PER_MM,(148+border)*PT_PER_MM,(210+border)*PT_PER_MM)
                    assert trim_pt.contains(box), ('outside trim',index+1,span['text'])
        pages.append(index+1)
    if press:
        assert not operators.intersection({'RG','rg','G','g'})
        intent=pdf.trailer['/Root']['/OutputIntents'][0].get_object()
        assert intent['/DestOutputProfile']['/N']==4 and len(intent['/DestOutputProfile'].get_data()) > 1000
        profile=str(intent['/OutputConditionIdentifier'])
    else: profile=None
    return dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=len(pages),trim_mm=[148,210],bleed_per_edge_mm=border,embedded_fonts=sorted(fonts),placements=placements,output_intent=profile,body_text_inside_trim=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',nargs='?',type=Path,default=Path(__file__).resolve().parent.parent)
    args=parser.parse_args()
    print(json.dumps([inspect_pdf(args.folder/f'issue-01-{target}.pdf',target=='print') for target in ['screen','print']],indent=2))
