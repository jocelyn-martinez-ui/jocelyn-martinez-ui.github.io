"""Render the six PROOF films, their still frames, a 1080p master, or eight edit clips."""
import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FPS = 24
FEATURE_SHOTS = (("open", 72), ("look", 96), ("crop", 120), ("register", 144),
                 ("space", 120), ("trim", 144), ("issue", 96), ("end", 72))
FEATURE = "release-film"
FORMATS = {FEATURE: (1280, 720, 864), "launch-story": (720, 1280, 360),
           "read-the-issue": (720, 720, 144), "identity-loop": (600, 600, 96),
           "type-intervals": (960, 540, 216), "fold-poster": (720, 960, 168)}
SCORED = {FEATURE, "launch-story", "read-the-issue"}
POSTERS = {FEATURE: 269, "launch-story": 265, "read-the-issue": 16,
           "identity-loop": 13, "type-intervals": 22, "fold-poster": 128}
BOARD = dict(zip((scene for scene, _ in FEATURE_SHOTS), (50, 109, 269, 330, 507, 632, 735, 842)))


def frames_for(name, width, height, scenes):
    if name == FEATURE:
        from feature import feature_frame
        for scene, count in scenes:
            for i in range(count):
                yield feature_frame(scene, width, height, i / (count - 1))
    else:
        from shorts import short_frame
        for i in range(FORMATS[name][2]):
            yield short_frame(name, width, height, i)


def encode(name, target, width, height, quality, audio=False, scenes=FEATURE_SHOTS):
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        directory = Path(temp)
        movie = directory / 'film.mp4'
        command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{width}x{height}',
                   '-r', str(FPS), '-i', 'pipe:0']
        if audio:
            from score import write_score
            track = directory / 'score.wav'
            write_score(name, str(track))
            command += ['-i', str(track), '-map', '0:v', '-map', '1:a', '-c:a', 'aac',
                        '-b:a', '256k' if width == 1920 else '160k', '-ar', '48000']
        command += ['-filter_threads', '1', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                    '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
                    '-color_range', 'tv', '-c:v', 'libx264', '-threads', '2', '-crf', str(quality),
                    '-preset', 'medium', '-movflags', '+faststart', str(movie)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            try:
                for im in frames_for(name, width, height, scenes):
                    encoder.stdin.write(im.tobytes())
            except BaseException:
                encoder.kill()
                raise
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError(f'FFmpeg could not write {target.name}')
        os.replace(movie, target)
    print(f'{target.name} · {target.stat().st_size:,} bytes', flush=True)


def stills(name):
    items = {name: POSTERS[name]}
    if name == FEATURE:
        items.update(BOARD)
    folder = ROOT / 'stills'
    folder.mkdir(exist_ok=True)
    for key, frame in items.items():
        width = min(1280 if key == FEATURE else 720, FORMATS[name][0])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-i',
                        str(ROOT / 'renders' / (name + '.mp4')), '-vf',
                        f"select=eq(n\\,{frame}),scale={width}:-2:flags=lanczos", '-frames:v', '1',
                        '-c:v', 'libwebp', '-quality', '88', str(folder / (key + '.webp'))], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('films', nargs='*', help='Film slugs. Default is all six web films.')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--master', action='store_true')
    mode.add_argument('--shots', action='store_true')
    mode.add_argument('--stills', action='store_true', help='Extract posters and storyboard from existing exports.')
    parser.add_argument('--edit-dir', type=Path, default=ROOT / 'edit-media')
    args = parser.parse_args()
    if set(args.films) - FORMATS.keys() or (args.films and (args.shots or args.master)):
        parser.error('Choose a known film slug, or an independent master/edit export.')
    if args.master:
        encode(FEATURE, ROOT / 'masters/release-film-master.mp4', 1920, 1080, 15, audio=True)
    elif args.shots:
        from score import write_score
        for number, (scene, count) in enumerate(FEATURE_SHOTS, 1):
            encode(FEATURE, args.edit_dir / f'{number:02d}-{scene}.mp4', 1280, 720, 17,
                   scenes=((scene, count),))
        write_score(FEATURE, str(args.edit_dir / 'score.wav'))
    else:
        for name in args.films or FORMATS:
            if not args.stills:
                width, height, _ = FORMATS[name]
                encode(name, ROOT / 'renders' / (name + '.mp4'), width, height, 20, name in SCORED)
            stills(name)


if __name__ == '__main__':
    main()
