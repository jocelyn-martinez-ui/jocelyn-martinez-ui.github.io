#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# The three photographs dissolve over half a second. Each travels 3% in four seconds.
# A fixed paper margin holds the captions still while the material moves.
tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT
i=0
for photo in membrane cream family; do
  if command -v inkscape >/dev/null; then
    inkscape "art/film-type-$i.svg" --export-filename="art/film-type-$i.png"
  fi
  ffmpeg -hide_banner -loglevel error -y -i "$photo.webp" -i "art/film-type-$i.png" -filter_complex_threads 2 -filter_complex "[0:v]scale=2400:1600,crop=2400:1320,zoompan=z='1.00+0.03*on/95':x='(iw-iw/zoom)*0.58':y='(ih-ih/zoom)*0.50':d=96:s=1280x704:fps=24,pad=1280:800:0:0:color=0xf7f3eb[v];[v][1:v]overlay=0:704:format=auto,format=yuv420p" -frames:v 96 -threads 3 -preset medium -crf 18 "$tmpdir/$i.mp4"
  i=$((i + 1))
done
ffmpeg -hide_banner -loglevel error -y -i "$tmpdir/0.mp4" -i "$tmpdir/1.mp4" -i "$tmpdir/2.mp4" -filter_complex_threads 2 -filter_complex '[0:v][1:v]xfade=transition=fade:duration=0.5:offset=3.5[v];[v][2:v]xfade=transition=fade:duration=0.5:offset=7,format=yuv420p' -threads 3 -preset medium -crf 20 -movflags +faststart liquid-light.mp4
