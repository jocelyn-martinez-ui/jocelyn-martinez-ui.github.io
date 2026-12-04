"""Package the editable motion sources, plates, captions and unflattened picture edit."""
import argparse
from fractions import Fraction
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import wave
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
EDITION = ROOT.parent
PLATE_PATHS = {
    "acetate.jpg": EDITION / "image/assets/acetate-source.jpg",
    "issue-cover.webp": EDITION / "journal/pages/01.webp",
    "issue-p10.webp": EDITION / "journal/pages/10.webp",
    "issue-p11.webp": EDITION / "journal/pages/11.webp",
    "spread-material.webp": EDITION / "journal/spread-material.webp",
    "issue-still-life.webp": EDITION.parent / "assets/issue-still-life-1536.webp",
}


def source_plate(name):
    local = SOURCE / "plates" / name
    return local if local.is_file() else PLATE_PATHS[name]


def subrip(vtt):
    """Convert the three plain-text WebVTT sound-caption tracks to numbered SubRip cues."""
    blocks = re.split(r"\n\s*\n", vtt.strip())
    if blocks.pop(0).strip() != "WEBVTT":
        raise ValueError("Expected WebVTT header")
    result = []
    for index, block in enumerate(blocks, 1):
        timing, body = block.split("\n", 1)
        if not re.fullmatch(r"\d{2}:\d{2}:\d{2}\.\d{3} --> \d{2}:\d{2}:\d{2}\.\d{3}", timing):
            raise ValueError(f"Unexpected cue time: {timing}")
        result.append(f"{index}\n{timing.replace('.', ',')}\n{body}")
    return ("\n\n".join(result) + "\n").encode("utf-8")


def validate_media(directory, shots, fps):
    for number, (scene, frames) in enumerate(shots, 1):
        path = directory / f"{number:02d}-{scene}.mp4"
        probe = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)
        ])
        streams = json.loads(probe)["streams"]
        if len(streams) != 1:
            raise ValueError(f"Expected one picture-only stream: {path}")
        stream = streams[0]
        actual = (stream["codec_type"], stream["width"], stream["height"],
                  Fraction(stream["avg_frame_rate"]), int(stream["nb_frames"]))
        if actual != ("video", 1280, 720, fps, frames):
            raise ValueError(f"{path.name} has unexpected picture format {actual}")
    with wave.open(str(directory / "score.wav"), "rb") as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (48000, 2, 2):
            raise ValueError("Expected stereo 48 kHz, 16-bit PCM")
        if wav.getnframes() * fps != sum(n for _, n in shots) * 48000:
            raise ValueError("Score and picture durations differ")


def build(directory, target):
    from render import FEATURE_SHOTS, FPS

    validate_media(directory, FEATURE_SHOTS, FPS)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as temp:
        tmp = Path(temp.name)
    try:
        with TemporaryDirectory() as work:
            xml = Path(work) / "picture-edit.xml"
            subprocess.run([sys.executable, str(SOURCE / "make-edit.py"), "--portable",
                            "--media-dir", str(directory), "--output", str(xml)], check=True)
            files = {"README.md": (SOURCE / "README.md").read_bytes(), "edit-media/picture-edit.xml": xml.read_bytes()}
            for path in sorted(SOURCE.iterdir()):
                if path.is_file() and path.suffix in {".py", ".jsx", ".md"}:
                    files["source/" + path.name] = path.read_bytes()
            for path in sorted((SOURCE / "development").glob("*")):
                if path.is_file() and path.suffix in {".py", ".webp", ".mp4", ".md"}:
                    files["source/development/" + path.name] = path.read_bytes()
            for path in sorted((ROOT / "captions").glob("*.vtt")):
                files["captions/" + path.name] = path.read_bytes()
                files["captions/" + path.with_suffix(".srt").name] = subrip(path.read_text(encoding="utf-8"))
            for name in PLATE_PATHS:
                files["source/plates/" + name] = source_plate(name).read_bytes()
            for name in ("spread-material", "issue-cover"):
                with Image.open(source_plate(name + ".webp")) as image, BytesIO() as jpeg:
                    image.convert("RGB").save(jpeg, "JPEG", quality=95, subsampling=0)
                    files["source/plates/" + name + ".jpg"] = jpeg.getvalue()
            for number, (scene, _) in enumerate(FEATURE_SHOTS, 1):
                name = f"{number:02d}-{scene}.mp4"
                files["edit-media/" + name] = (directory / name).read_bytes()
            files["edit-media/score.wav"] = (directory / "score.wav").read_bytes()
        with ZipFile(tmp, "w") as bundle:
            for name, data in sorted(files.items()):
                entry = ZipInfo("motion/" + name, (2026, 12, 4, 0, 0, 0))
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
        with ZipFile(tmp) as check:
            if check.testzip() or len(check.infolist()) != len(files):
                raise ValueError("Archive member count or checksum failed")
            for name, data in files.items():
                if hashlib.sha256(check.read("motion/" + name)).digest() != hashlib.sha256(data).digest():
                    raise ValueError(f"Archive content mismatch: {name}")
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"{len(files)} verified members · {target.stat().st_size:,} bytes · {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edit-dir", type=Path, default=ROOT / "edit-media")
    parser.add_argument("--output", type=Path, default=ROOT / "motion-handoff.zip")
    args = parser.parse_args()
    build(args.edit_dir.resolve(), args.output.resolve())
