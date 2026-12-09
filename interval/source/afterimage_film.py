"""Render Afterimage, an eight-second silent study, from the print geometry."""
from io import BytesIO
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryDirectory

import fitz
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as PrintFont
from reportlab.pdfgen.canvas import Canvas

from impressions import double_impression

WIDTH, HEIGHT, FPS = 1280, 720, 24
PAPER, INK = '#fbfaf7', '#121212'
ART = Path('assets/exhibition')


def ease(time, start, end):
    t = min(1, max(0, (time-start)/(end-start)))
    return t*t*(3-2*t)


def frame(time):
    stream = BytesIO()
    c = Canvas(stream, pagesize=(WIDTH, HEIGHT), invariant=1)
    c.setFillColor(HexColor(INK))
    c.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
    open_form = ease(time, .85, 2.65) - ease(time, 5.45, 7.15)
    separation = ease(time, 1.75, 3.30) - ease(time, 5.30, 6.35)
    label = 'Sound' if time < 4 else 'Again'
    alpha = 1 - ease(time, .85, 1.70) + ease(time, 6.50, 7.15)
    letter_tone = tuple(round(18+(value-18)*alpha) for value in (251,250,247))
    c.setFillColorRGB(*(v/255 for v in letter_tone))
    c.setFont('Impression', 156)
    x, baseline = 68, 275
    c.drawString(x, baseline, label)
    terminal = x + pdfmetrics.stringWidth(label, 'Impression', 156) + 14
    center_x = terminal + (645-terminal)*open_form
    center_y = baseline + 12 + (390-baseline-12)*open_form
    double_impression(c, center_x, center_y, 12+188*open_form, PAPER, separation)
    c.setFillColor(HexColor(PAPER))
    c.setFont('Impression', 24)
    c.drawString(68, 48, 'INTERVAL.')
    c.setFont('Impression', 18)
    c.drawRightString(1212, 48, 'Afterimage    /    Eight seconds')
    c.save()
    with fitz.open(stream=stream.getvalue(), filetype='pdf') as doc:
        pix = doc[0].get_pixmap(alpha=False)
        return Image.frombytes('RGB', (pix.width,pix.height),pix.samples)


if __name__ == '__main__':
    with TemporaryDirectory() as folder:
        face = instantiateVariableFont(TTFont('assets/fonts/InstrumentSans-variable.woff'), {'wght':480,'wdth':100})
        face.flavor = None
        path = Path(folder)/'instrument.ttf'
        face.save(path)
        pdfmetrics.registerFont(PrintFont('Impression', str(path)))
        args = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}',
                '-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt',
                'yuv420p','-movflags','+faststart',str(ART/'afterimage.mp4')]
        with Popen(args, stdin=PIPE) as encoder:
            for n in range(8*FPS):
                encoder.stdin.write(frame(n/FPS).tobytes())
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError('Afterimage film export failed')
        frame(4).save(ART/'afterimage-still.webp',quality=90)
