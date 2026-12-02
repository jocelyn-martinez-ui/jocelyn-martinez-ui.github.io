# BRUME motion production

The 24-second brand study animates the existing 21-rib register. The revised twelve-second social film uses matched product plates at three signature hours, followed by an evening comparison. Both files are silent H.264, 24 fps, yuv420p and fast-start MP4. Play each on request. Posters and the storyboard cover reduced-motion viewing.

## Art direction and timing

| Time | Brand study | Motion |
| --- | --- | --- |
| 0–4 s | The anatomy of light | A fixed diagonal register carries a single traveling reflection. Dense display and italic lines stay legible on the left. |
| 4–9 s | Ivory / 07:10 | Faces brighten to an opal color and the middle band remains visibly offset. |
| 9–14 s | Amber / 16:40 | The narrow bright ridge passes across the ribs in honey-colored light. |
| 14–19 s | Plum / 20:15 | Faces darken and the displaced edges retain their highlights. |
| 19–24 s | Borrowed Hours title returns | The phase of the light returns to its opening position for a continuous 24 s loop. |

The upper shoulder, middle splice and lower curves use the 21 unequal positions from `brume/identity/register.svg`. The motion export applies a gradual intensity change, a fixed 11.75° tilt, and a maximum 1.65-unit middle-band travel. The graphic is an interpretation of the visual identity. It does not model physical glass. A three-second Amber detail GIF at 8 fps ends after a single play.

The portrait social edit shows Ivory in morning light (0–2.8 s), Amber in afternoon light (2.8–5.6 s), and Plum in evening light (5.6–8.4 s). Three fixed evening views give the end card a fair comparison. At each boundary the prior plate yields through 21 staggered shutters for 0.54 s. The product, camera and text are stationary during the holds. The actionable end card occupies the last 3.6 s.

## Editable sources and rebuild

- `source/render.py` is the production master that rendered both MP4s, the GIF, stills and storyboard. It works from the checkout with Python 3, Pillow with WOFF2 font support, NumPy and FFmpeg. Run `python brume/hours/anatomy/motion/source/render.py` at the repository root. To rebuild one film, append `--only study` or `--only portrait`.
- `source/build-register.jsx` is an After Effects ExtendScript **reconstruction** for editing the underlying motion. Run it from **File → Scripts → Run Script File** in a duplicate or new project. It adds a composition with 21 editable shape layers, a shared angle/position controller, and live title layers. Adjust the light-phase expression on one rib, then apply it across the group and preview a full cycle. The shape rig isolates the structure you can edit. The rendered film also uses complex specular gradients and feathered crossfades in Python. The JSX does not reproduce those pixel effects. After Effects was unavailable for application testing. This source is an exchange script; no native AEP is supplied.
- Install DM Sans, Barlow Condensed ExtraBold, Newsreader Italic and IBM Plex Mono for the JSX exercise, or select those fonts in the resulting editable text layers. The renderer uses the repository’s existing webfonts directly. The body and wordmark use the variable font’s actual weight axis.
- The revised social MP4 and its poster retain the original `brume/hours/social/exports/brume-hours-film-borrowed-hours-1080x1920` stem, preserving the existing gallery and tagged placement. The previous moving-room edit remains in Git history. The existing static social archive contains source layers for the earlier portrait-film direction.

## Review

The new procedural motion, corrective grade and retiming were created with coding assistance for this portfolio review. Jocelyn’s individual After Effects edits can be documented after she runs the rig, saves her own project, and exports a before/after. No playback, click, sales or audience results have been recorded.
