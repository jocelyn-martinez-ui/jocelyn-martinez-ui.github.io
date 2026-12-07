"""Render the twelve-second INTERVAL ident. Run from interval/ with FFmpeg."""
from io import BytesIO
from pathlib import Path
from subprocess import Popen, PIPE
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

width, height, scale, fps = 1280, 720, 2, 24
paper, ink = '#FBFAF7', '#121212'
art = Path('assets/exhibition')
font = instantiateVariableFont(TTFont('assets/fonts/InstrumentSans-variable.woff'), {'wght': 480})
font.flavor = None
stream = BytesIO()
font.save(stream)
def face(size):
    return ImageFont.truetype(BytesIO(stream.getvalue()), size*scale)
large, label, note = face(135), face(22), face(29)

def ease(time, start, end):
    u = min(1, max(0, (time-start)/(end-start)))
    return u*u*(3-2*u)

def draw_frame(time):
    image = Image.new('RGB', (width*scale,height*scale), paper)
    d = ImageDraw.Draw(image)
    def write(x, y, phrase, f, fill=ink, anchor='ls'):
        d.text((x*scale,y*scale), phrase, font=f, fill=fill, anchor=anchor)
    # Each move has a rest before the next. Across the loop the last dot
    # comes back to the baseline of the word at exactly the first position.
    grow = ease(time,1.3,3.65)-ease(time,8.75,10.85)
    opening = ease(time,3.75,5.30)-ease(time,7.60,8.75)
    faded = ease(time,1.3,2.22)-ease(time,10.3,10.85)
    tone = tuple(round(18+(v-18)*faded) for v in (251,250,247))
    start = (width - large.getlength('Listen')/scale - 24)/2
    end = start + large.getlength('Listen')/scale + 11
    write(start,407,'Listen',large,tone)
    cx = (end+(626-end)*grow)*scale
    cy = (397+(326-397)*grow)*scale
    radius = (10+202*grow)*scale
    gap, shift = 25*scale*opening, 41*scale*opening
    bounds = (cx-radius,cy-radius,cx+radius,cy+radius)
    if opening == 0:
        d.ellipse(bounds,fill=ink)
    else:
        d.ellipse(bounds,fill=ink)
        cut = int(cy+.34*radius)
        # Move the lower ink segment into its own strip without moving the paper.
        left, right, bottom = int(cx-radius)-2, int(cx+radius)+3, int(cy+radius)+3
        foot = image.crop((left,cut,right,bottom))
        d.rectangle((left,cut,right,bottom),fill=paper)
        image.paste(foot,(left+round(shift),cut+round(gap)))
    write(44,56,'INTERVAL.',note)
    write(1236,55,'A score for one period',label,anchor='rs')
    write(44,675,'Listen.' if time<3.75 else 'Hold.' if time<8.75 else 'Begin again.',note)
    write(1236,675,'Twelve seconds    /    Silent',label,anchor='rs')
    return image.resize((width,height),Image.Resampling.LANCZOS)

command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{width}x{height}','-r',str(fps),'-i','-','-an','-c:v','libx264',
         '-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',
         str(art/'a-score-for-one-period.mp4')]
with Popen(command,stdin=PIPE) as encoder:
    for frame in range(12*fps):
        encoder.stdin.write(draw_frame(frame/fps).tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Film export failed.')
draw_frame(6).save(art/'score-still.webp',quality=91)
