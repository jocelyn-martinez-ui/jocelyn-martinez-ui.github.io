# A margin of error

A 36-second studio film and five short edits for PROOF Issue 01, *Between Intention and Execution*. A single slit in a sheet of acetate expands into the stem of an R. The two-colour impression aligns, joins the wordmark and lands on the actual journal cover. The printed leaf turns at the gutter to reveal pages 10–11.

## Opening the handoff

Extract the ZIP and enter its motion directory. The eight clips and stereo WAV in `edit-media/` are ready to edit. `picture-edit.xml` places the picture cuts on V1 and routes both channels from the WAV. To generate absolute file URLs after moving the package, run the following with Python 3.

    python source/make-edit.py --relink --output edit-media/local-edit.xml

The Python files are the original editable production sources. The MP4 clips contain composed picture. Copy, outlines, tracking, masks, plate position, hinge projection, timing and sound can each be revised in the corresponding source. The archive also supplies WebVTT and SubRip captions for every scored edit.

| File | What to edit |
| --- | --- |
| feature.py | Eight feature compositions, wordmark paths, the selection mask, the cover turn and the end hold |
| shorts.py | Five independent layouts, the cover band, fold rails, creases and type spacing |
| score.py | Frame-addressed contacts, paper friction, resonances and stereo levels |
| render.py | Shot lengths, formats, still-frame selections, encoding and master output |
| development/ | Six direction frames on one sheet and the 36-second stepped timing study |
| edit-notes.md | Original-film audit, the creative decision and checks on the finished edit |

## Rebuilding

Use Python 3.10 or later, Pillow, NumPy, FFmpeg with libx264, AAC and libwebp, and FFprobe. For the release typography install URW Base 35 Nimbus Sans Regular, Nimbus Sans Bold and P052 Italic. Set `PROOF_FONTS` to the folder containing their OTFs. The script can use Liberation Sans and Liberation Serif Italic with different metrics. The typefaces are available separately.

    python -m pip install Pillow numpy
    python source/render.py
    python source/render.py --master
    python source/render.py --shots
    python source/make-edit.py
    python source/package_handoff.py

The first render writes the web players, six posters and eight storyboard stills. To render one piece, pass its slug, for example `python source/render.py fold-poster`. The master is independently drawn at 1920 × 1080. The editable clips render at 1280 × 720 at a higher bitrate than the web version. Poster and storyboard selections come from the decoded final web exports. The packaged sources look for `source/plates/` first. In the portfolio checkout they reuse the original edition assets directly.

| Film | Dimensions | Frames at 24 fps | Sound |
| --- | --- | ---: | --- |
| A margin of error | 1280 × 720 web, 1920 × 1080 master | 864 | Stereo |
| Launch story | 720 × 1280 | 360 | Stereo |
| Read the issue | 720 × 720 | 144 | Stereo |
| Folded mark | 600 × 600 | 96 | Silent loop |
| Type intervals | 960 × 540 | 216 | Silent |
| Keep the fold | 720 × 960 | 168 | Silent |

All seven screen exports use progressive H.264, square pixels, 4:2:0, BT.709 and front-loaded MP4 metadata. The scored films use 48 kHz stereo AAC. The editable mix is 16-bit stereo PCM. For a different duration, retime the shot lengths, picture cues, score, captions and edit together.

## Movement vocabulary

| Behaviour | Movement and hold | Sound |
| --- | --- | --- |
| Aperture | The photograph holds its screen coordinates while two windows open. One closes by frame 150. Its surviving 126-unit strip grows laterally from the same point to reveal the R. The whole letter holds before the cut. | A short drag and tap mark the choice. A quieter flex accompanies the reveal. |
| Registration | The black impression stays fixed. Vermilion separates along a shallow diagonal, comes closer in two measured steps and reaches exact contact at frame 386. The silhouette reverses from black on bone to bone on black and holds. | A firm double contact marks alignment. The red plate makes a quieter preliminary contact at frame 339. |
| Turning edge | The spaced word settles onto the front cover. At frame 586 the outer corner leaves the table. Its 180-degree turn keeps the spine fixed. Near edge-on the page shows a narrow paper edge, then opens onto the flat printed spread at frame 663. | Friction lifts into a sweep and a short landing. The four-second publication portrait is silent. |

## Plates and sound

The 1536 × 1024 acetate still and 1536 × 1024 vermilion publication still life are AI-generated material and art-direction studies already used in the case study. The turn uses the actual 777 × 1102 digital cover and 1554 × 1102 digital spread. The vertical edit uses the individual designed page exports. The still-life portrait fits the entire composition at its original proportions. In the 1080p master it is enlarged by about 5.5% in height. The acetate is intentionally cropped into a macro image. Letter paths, masks, type and folded geometry are drawn at the requested output size.

All three scores are original deterministic synthesis from filtered noise and oscillators. There are no external sound samples, recordings or voiceover. Silence gives the cover and ending room to read.

## Adobe reconstruction

The supplied FCP 7 XML references eight named H.264 clips and the stereo score. For an Adobe motion study, run `source/rebuild-registration.jsx` from the extracted handoff in After Effects. It builds three editable examples for the image mask, two impressions and a bound leaf. The examples use JPEG transfers of the cover and spread and an acetate plate. The feature used the Python compositions above.

The XML structure, timing, media references and reads from the archive were checked. Premiere import, After Effects script execution and native Adobe round trips remain unverified. No native AEP or Premiere project is supplied.
