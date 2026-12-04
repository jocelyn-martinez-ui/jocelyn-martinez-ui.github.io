# A margin of error
PROOF motion edition. This is the rebuild kit for six playable films and motion studies. The full 36-second film uses eight shots to follow a sheet from image selection through registration, spacing, trimming and release. All imagery is either original graphic artwork or a disclosed AI-generated still from this portfolio. The project depicts a fictional studio.

## Quick rebuild
Unzip the full handoff. Open a terminal in the resulting motion directory. Install Python 3.10 or later, Pillow, NumPy, FFmpeg with libx264/AAC, and the URW Base 35 fonts. Install the URW typefaces under a system font directory listed at the top of source/render.py, or point PROOF_FONTS at the directory containing NimbusSans-Regular.otf, NimbusSans-Bold.otf, P052-Italic.otf, and NimbusMonoPS-Regular.otf. Liberation Sans/Serif/Mono are supported layout approximations. Fonts are not redistributed.

    python -m pip install Pillow numpy
    python source/render.py
    python source/render.py --shots
    python source/make-edit.py

The first command after installation writes six final MP4s, a poster for each and eight storyboard plates. Render one version with, for example, `python source/render.py launch-story`. The next two commands create eight independent picture clips, a 48 kHz stereo WAV and an FCP 7 XML sequence in edit-media. The XML writer resolves absolute file URLs for the current checkout. Run it again after moving the folder. If importing the supplied portable XML example first, use the editor's media relink operation.

## Premiere Pro editorial handoff
Import edit-media/picture-edit.xml after building the shots. The sequence uses a 1280 × 720 progressive, square-pixel, 24 fps timebase. Eight separate video clips occupy V1. The stereo soundtrack is split into source channels one and two, routed to the corresponding outputs. Each clip contains the composed type. Revise the Python source to change copy, or rebuild separate text/plate layers for a different art direction. Re-export or regenerate captions after retiming. User-facing captions are WebVTT. The archive also includes a SubRip companion for the feature. The XML and edit timing were inspected programmatically. An actual Premiere import and relink pass remains unverified.

## After Effects construction study
Run source/rebuild-registration.jsx using File > Scripts > Run Script File in After Effects. The script creates editable type impressions, a shared plate parent, eased position keys and an aperture precomp with an animated mask and alpha track matte. A third composition sequences the two five- and four-and-a-half-second construction studies. The archive includes a JPEG of the image plate for Adobe import. These are reconstruction studies for the registration and framing shots. The site videos are rendered with the Python source. Adobe execution and native project-file round trips have not been verified. A missing font will change the composition; install the fonts above before running.

## Image and sound provenance
- source/plates/acetate.jpg is the original generated photographic source also shown in the project's image-making chapter. It supplies the opening aperture.
- source/plates/hero-studio.webp and detail-spread.webp are retained PROOF generated art-direction studies. Contact-strip panels crop from the same still. The crop is chosen by focal position in normalized image coordinates.
- source/plates/issue-cover.webp reproduces the final typeset journal cover. Its aspect ratio is preserved on the illustrated sheet.
- There is no camera footage. The audio code synthesizes the dry registration clicks, paper-like friction and low tones from oscillators, filtered noise and short envelopes. The deterministic random seed is 20261202. No external sound samples or voice are used.

## Picture and sound decisions
The tabletop stays in view long enough to recognize the open spread before cropping. Three apertures in Observation use a desaturated grade on two unselected panels. The selected detail retains the original orange and acid yellow. The horizontal composition places type beside the image. The vertical opening places the picture below it. The six-second square opens on plate alignment so the purchase cue arrives by frame 48.

Most movement eases through the polynomial 3t² − 2t³; typographic holds and changes of shot stay sharp. The registration animation reunites two impressions. The positive and negative face offsets in the identity loop follow a cosine sampled without duplicating its final frame. The After Effects study enables motion blur on moving plates while retaining a sharp key impression. No simulated press motion is evidence of a real print run.

## Output profiles
All MP4s are H.264 4:2:0, progressive, tagged BT.709 with fast-start metadata. Delivery timing is 24 fps across the family. The feature and two paid/social edits include stereo AAC audio. The other three are intentionally silent. Render output is a compact screen-delivery format. Generate higher-bitrate intermediates and commission a color-managed finishing pass for other distribution.

| Output | Frame | Frames | Time | Editorial use |
| --- | --- | ---: | ---: | --- |
| release-film | 1280 × 720 | 864 | 36 s | Feature film and production reel |
| launch-story | 720 × 1280 | 360 | 15 s | Vertical publication launch |
| read-the-issue | 720 × 720 | 144 | 6 s | Direct-response placement |
| identity-loop | 600 × 600 | 96 | 4 s | Periodic folded mark |
| type-intervals | 960 × 540 | 216 | 9 s | Kinetic type and chapter transitions |
| fold-poster | 720 × 960 | 168 | 7 s | Portrait motion poster |

All players require intentional playback. The site supplies eight captioned still frames, a transcript, downloadable captions for all three sound edits, and static posters for the silent studies. Actual platform safe areas, broadcast loudness and cross-client playback require target-specific review.
