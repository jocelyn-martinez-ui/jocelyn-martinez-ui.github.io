# PROOF / The image desk

Three self-directed digital editorial plates. The retained PROOF studio scene and the new acetate concept plate are AI-generated imagery. The corrections, masks, perspective transforms, typography and shadows are deterministic digital composites authored for this case study. The depicted paper object and studio are fictional.

## Open the masters

Extract the archive and open any file under `masters/` in a layered PSD reader. These are layered 8-bit RGB Photoshop-format documents written by the included Python program. Each stores an embedded sRGB profile and a full-color merged preview. Expand Layers and toggle individual entries. Open a user-mask thumbnail to inspect or repaint its coverage. Near and far shadow masks remain separate. The grading layers in these masters contain rendered pixels. The source kernels, curve points, transform corners and masks remain editable in the rebuild file. The flat SVG type artwork contains live text.

| File | Pixel dimensions | Visible and hidden layers | User masks |
| --- | --- | --- | --- |
| fold.psd | 960 × 640 | source, graded paper, masked perspective ink | 1 |
| index.psd | 900 × 507 | hidden source reference, stock, far shadow, near shadow, strip, type | 4 |
| signal.psd | 900 × 507 | source, tonal proof, masked local color and sharpening | 1 |

These are screen-production files. A full-bleed print adaptation would need a suitable high-resolution plate, its physical dimensions and the supplier’s output profile. The 900-pixel studio scene yields 3 inches of native width at 300 ppi.

## Rebuild

Contents include the exact two source plates, masks as separate grayscale PNGs, editable SVG typography, Python source, three layered PSDs, a Photoshop variant script and the four Liberation font faces used by the renderer. The bundled fonts’ distribution notice is in `source/fonts/LICENSE.txt`.

Run from the archive root with Python 3.10 or later, NumPy and Pillow.

```
python -m pip install numpy pillow
python source/build.py --output rebuild
```

The command writes layered PSDs and masks in `rebuild/masters` and optimized web previews in `rebuild/previews`. The build accepts alternate inputs through `--studio` and `--acetate`. Preserve the source geometry to reuse the existing masks. Replacing the images with differently framed pictures requires redrawing their masks and transform coordinates. Set the `PROOF_FONTS` environment variable to override the bundled font folder.

The published website stores original inputs at `../../assets/hero-studio.webp` and `assets/acetate-source.jpg` relative to the image desk. From its directory, rebuild with `python source/build.py --studio ../../assets/hero-studio.webp --acetate assets/acetate-source.jpg --output build` after installing the named fonts or setting `PROOF_FONTS`.

## Plate decisions

**Fold.** The material plate is 1536 × 1024 pixels. Reduce once to 960 × 640 for the web treatment. A six-point grade opens the middle tones of the paper. Vermilion saturation stays tied to the red-minus-green signal. Print the headline onto the illuminated plane using inverse homography. The white areas of the mask show the perspective-mapped ink. The ink layer combines the paper luminance with a warmer pigment value underneath the film, giving the impression that light passes over the type. A straight screen overlay left the word detached from the edge of the paper. Inspect the intersection of the serif and the orange band.

**Index.** The 900 × 507 source gives a four-corner boundary for the small contact strip. Warp its quadrilateral to the new position in a warm-paper layout. Feather its geometric silhouette with a supersampled grayscale mask. Carry the original orange dot into the final. Place two shadows beneath the reprojected strip. Contact shadow uses a 3 × 4 px offset, 2.2 px blur and 32% peak opacity. Cast shadow uses an 11 × 15 px offset, 9.5 px blur and 27% peak opacity. Very fine seeded paper grain prevents a perfectly flat digital field. The limited source resolution sets the detail ceiling.

**Signal.** The several colored objects in the original studio scene compete for attention. Curve a grayscale proof through (0, 8), (32, 24), (85, 67), (153, 153), (221, 232), (255, 249). Map its endpoints to warm paper and dark ink. Intersect a four-point shape with the local yellow chroma to keep the tint on the reading strip. Reveal a lightly sharpened version of the original through that mask. Sharpening uses a 0.7 px radius, 65% amount and threshold 4. The wider monochrome alternative is included as an intermediate.

## Photoshop reconstruction and live adjustments

Open a copy of a PSD. The source reference, masks and regional treatments already exist as separable layers. For a type change in Fold, edit `type-fold.svg` and use File > Place Embedded in Photoshop. Edit > Transform > Distort aligns the four corners to (298,102), (611,174), (384,468), (95,401) in the 960 × 640 document. Clip at the paper edge and sample/parity-match the ink through the acetate. For regenerating pixel-identical output with the packaged fonts and original text, use the Python source.

The optional `adobe-variant.jsx` duplicates the open master, converts its reference layer to an embedded Smart Object, and creates an editable Curves adjustment named “Shadow separation.” In Photoshop choose File > Scripts > Browse and select the JSX. The alternate curve starts hidden. Turn it on to compare a slightly lighter shadow proof. Use its properties panel to change the curve or paint the layer mask. The script leaves the original document open and unsaved. The JSX was syntax-checked. Its Photoshop execution and cross-version behavior still need an Adobe-host test.

## Verification

All three PSD files were reopened in GIMP 3.0.4. Layer names, mask presence, visibility and dimensions were inspected. Each was flattened independently in GIMP and compared pixel by pixel against the embedded PSD composite read through Pillow. Fold and Signal matched exactly. Index differed by at most one 8-bit code value in the soft shadow and text blending, with mean absolute difference under 0.004. The published WebP previews are lossy, optimized derivatives. No Adobe desktop execution or physical printing was performed for these masters.

## Image provenance

The 900 × 507 studio source is the existing PROOF asset `proof/assets/hero-studio.webp`. Its authorship and synthetic origin are recorded in `proof/PRODUCTION_NOTES.md`. The acetate plate was generated for this project with OpenAI ImageGen. The full-size 1536 × 1024 JPEG in this package is the exact input used for the Fold composite.

Generation brief: A single exceptionally art-directed still-life photograph for PROOF, a contemporary independent Swiss design publication. Landscape 3:2 frame. A single sheet of warm, almost bone-white uncoated drawing paper with a crisply cut slit and one sharp diagonal mountain fold; through its slit passes a long narrow strip of translucent vermilion-orange printer's acetate, bowed very slightly as a physical sheet under tension. The folded paper and acetate create two intersecting architectural planes and one orange shadow transmitted through the film onto the bone paper. Tight asymmetrical framing with portions of the object leaving the frame on the upper and right edges, with the joint and a tactile paper edge clearly legible. A desaturated cool grey studio counter, raking late-afternoon hard light from upper left, short optically accurate sharp contact shadows and longer dissolving shadows. High-end editorial macro material photograph, natural fine paper tooth, sparse material laboratory, restrained and credible art direction, decisive ink-black shadows. Palette of bone, charcoal, vermilion only. No typography, no numbers, no marks, no graphics, no gradients, no scissors, no hands, no devices. The purpose is a clean, text-free source plate for a professional image-compositing demonstration.
