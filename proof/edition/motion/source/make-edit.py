"""Build the feature's FCP 7 XML timeline or relink a delivered timeline on this machine."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
VIDEO_SIZE = 1280, 720
SCORE = "score.wav"


def field(node, name, value):
    item = ET.SubElement(node, name)
    item.text = str(value)
    return item


def timebase(node, fps):
    rate = ET.SubElement(node, "rate")
    field(rate, "timebase", fps)
    field(rate, "ntsc", "FALSE")


def picture_format(node, fps):
    timebase(node, fps)
    for key, value in zip(("width", "height"), VIDEO_SIZE):
        field(node, key, value)
    field(node, "anamorphic", "FALSE")
    field(node, "pixelaspectratio", "square")
    field(node, "fielddominance", "none")


def sound_format(node):
    field(node, "depth", 16)
    field(node, "samplerate", 48000)


def clip_timing(node, start, end, fps):
    duration = end - start
    field(node, "duration", duration)
    timebase(node, fps)
    for key, value in (("start", start), ("end", end), ("in", 0), ("out", duration)):
        field(node, key, value)


def add_file(parent, filename, duration, kind, fps):
    entry = ET.SubElement(parent, "file", id="media-" + filename)
    field(entry, "name", filename)
    field(entry, "pathurl", filename)
    timebase(entry, fps)
    field(entry, "duration", duration)
    stream = ET.SubElement(ET.SubElement(entry, "media"), kind)
    characteristics = ET.SubElement(stream, "samplecharacteristics")
    if kind == "video":
        picture_format(characteristics, fps)
    else:
        sound_format(characteristics)
        field(stream, "channelcount", 2)


def sequence(shots, fps):
    total = sum(count for _, count in shots)
    document = ET.Element("xmeml", version="4")
    edit = ET.SubElement(document, "sequence", id="PROOF-film")
    field(edit, "name", "A margin of error — The Turning Edge")
    field(edit, "duration", total)
    timebase(edit, fps)
    timecode = ET.SubElement(edit, "timecode")
    timebase(timecode, fps)
    field(timecode, "string", "00:00:00:00")
    field(timecode, "frame", 0)
    field(timecode, "displayformat", "NDF")

    media = ET.SubElement(edit, "media")
    video = ET.SubElement(media, "video")
    picture_format(ET.SubElement(ET.SubElement(video, "format"), "samplecharacteristics"), fps)
    v1 = ET.SubElement(video, "track")
    start = 0
    for number, (scene, count) in enumerate(shots, 1):
        name = f"{number:02d}-{scene}.mp4"
        clip = ET.SubElement(v1, "clipitem", id="cut-" + scene)
        field(clip, "name", name)
        clip_timing(clip, start, start + count, fps)
        add_file(clip, name, count, "video", fps)
        start += count

    audio = ET.SubElement(media, "audio")
    field(audio, "numOutputChannels", 2)
    sound_format(ET.SubElement(ET.SubElement(audio, "format"), "samplecharacteristics"))
    for channel in (1, 2):
        track = ET.SubElement(audio, "track")
        clip = ET.SubElement(track, "clipitem", id=f"mix-{channel}")
        field(clip, "name", "Original score")
        clip_timing(clip, 0, total, fps)
        if channel == 1:
            add_file(clip, SCORE, total, "audio", fps)
        else:
            ET.SubElement(clip, "file", id="media-" + SCORE)
        source_track = ET.SubElement(clip, "sourcetrack")
        field(source_track, "mediatype", "audio")
        field(source_track, "trackindex", channel)
        field(track, "outputchannelindex", channel)
    return ET.ElementTree(document)


def resolve_media(document, directory, portable):
    """Portable XML uses sibling file names. Local XML contains escaped absolute file URLs."""
    for file_node in document.findall(".//file[pathurl]"):
        name = file_node.findtext("name")
        if not name or Path(name).name != name:
            raise ValueError(f"Invalid media filename {name!r}")
        path = (directory / name).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Missing edit media: {path}")
        file_node.find("pathurl").text = name if portable else path.as_uri()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media-dir", type=Path, default=ROOT / "edit-media")
    parser.add_argument("--output", type=Path, help="Default: picture-edit.xml in the media directory.")
    parser.add_argument("--portable", action="store_true", help="Write sibling filenames for transport.")
    parser.add_argument("--relink", action="store_true", help="Relocate existing XML with Python's standard library.")
    args = parser.parse_args()
    source = args.media_dir / "picture-edit.xml"
    if args.relink:
        document = ET.parse(source)
    else:
        from render import FEATURE_SHOTS, FPS

        document = sequence(FEATURE_SHOTS, FPS)
    resolve_media(document, args.media_dir, args.portable)
    ET.indent(document)
    target = args.output or source
    target.parent.mkdir(parents=True, exist_ok=True)
    document.write(target, encoding="utf-8", xml_declaration=True)
    print(target)


if __name__ == "__main__":
    main()
