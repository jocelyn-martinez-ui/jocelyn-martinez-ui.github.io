"""Render the silent 10-second scholarship cut. Run with Python, Pillow and ffmpeg."""
import subprocess
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
FPS, W, H, HOLD = 24, 720, 900, 60
shots = [Image.open(HERE.parent / 'exports' / f'pull-0{i}.jpg').convert('RGB') for i in range(1, 5)]

def image_at(index, t):
    # Each camera move is anchored inside the original plate's running margins.
    plate = shots[index]
    z = 1 + .024 * t
    w, h = plate.width / z, plate.height / z
    x, y = (plate.width-w)*.55, (plate.height-h)*.46
    return plate.resize((W,H), Image.Resampling.LANCZOS, box=(x,y,x+w,y+h))

cmd = ['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','21','-preset','medium','-movflags','+faststart',str(HERE/'the-second-pull.mp4')]
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
    for i in range(4*HOLD):
        shot, beat = divmod(i,HOLD)
        frame = image_at(shot,beat/(HOLD-1))
        if shot and beat < 7:
            frame = Image.blend(image_at(shot-1,1),frame,beat/7)
        pipe.stdin.write(frame.tobytes())
    pipe.stdin.close()
    if pipe.wait(): raise RuntimeError('ffmpeg export failed')
