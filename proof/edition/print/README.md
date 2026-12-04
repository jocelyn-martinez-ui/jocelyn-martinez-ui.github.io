# PROOF / The print room

The open register is an A2 foldout for Issue 01. Seven leaves open from one spine. Each sheet carries a set of curved ink lines, with the turning leaf picked out in a second colour. The invitation crops the outer leaves against its vermilion edge. On the letterhead, wider openings keep the same silhouette legible at 14 mm. The card’s separate blind-finish plate follows the lower edge of the front leaf.

## Contents

| Path | What a designer can use |
| --- | --- |
| `flats/` | Eleven full-size process-CMYK print PDFs. Cards, invitations and brochures contain two faces. |
| `artwork/` | RGB SVG for each face, editable text, paths, named groups and separate tooling drawings. The bone fill previews the paper. |
| `guides/*-tooling.pdf` | Seven separate tooling plates. Named spot channels carry cut/score/kiss-cut or optional blind-finish instructions. The business-card guide traces the contour of a proposed shallow blind deboss. |
| `guides/vector-standards.pdf` | Three plates covering the PROOF wordmark, the Pleat line study and the process colour formulas. |
| `guides/finishing-matrix.csv` | Stock, grain or construction notes and material tests for each item. |
| `guides/preflight.csv` | Box geometry, embedded font count, raster image count and colour resources for each rendered PDF page. |
| `source/symbol-library.svg` | Reusable trim, fold and registration symbols with referenced instances and a clipped enlargement. |
| `source/build.py` | Geometry, copy, source SVG, PDF and preflight generator. |
| `source/rebuild-in-illustrator.jsx` and `source/artboard-data.js` | Illustrator ExtendScript reconstruction into a new editable, unsaved CMYK document. Adobe execution remains unverified. |
| `source/gallery.py` | Publication of the web archive from the production matrix. |
| `source/campaign-template.svg` | Editable exhibition announcement template with headline, venue, timing, direction icon and image-window guides. |

## Open or rebuild

View print PDFs with a PDF reader. Use a separation-aware tool such as Acrobat Pro Output Preview to inspect print plates. File properties were checked programmatically using pypdf and PyMuPDF. No Acrobat execution, printer certification or physical press run took place.

To edit an individual screen flat, open an SVG in a vector application. Install Liberation Sans Regular and Bold, Liberation Serif Italic, and Liberation Mono Regular so the editable text retains its metrics. All logotype geometry consists of paths. An SVG imported into Illustrator is an RGB exchange document and must receive the intended global inks again to match the print artwork.

For the Illustrator reconstruction, extract the entire ZIP to a local directory. Keep the JSX and JavaScript data file together. In Illustrator choose **File > Scripts > Other Script** and open `source/rebuild-in-illustrator.jsx`. It builds 24 named trim-size artboards for artwork, construction and finishing, with editable paths, compound counters, text, a clipping group and global process/spot colour definitions. Set document bleed to 3 mm, inspect small text and ensure paper uses zero ink. Inspect tool plate overprint, compare the result with the supplied PDFs and save the native AI file. The supplied script is source code. Naming and scripting compatibility need to be checked against the installed Illustrator version. If the font lookup fails, install the indicated families before reopening the script.

To rebuild the supplied PDF/SVG outputs, install Python 3 with reportlab, pypdf and PyMuPDF and all four named Liberation TTFs. Set `PROOF_FONT_DIR` if needed. From this folder run `python source/build.py`. For the portfolio HTML index run `python source/gallery.py`. The website links the earlier project's A6 postcard front and A5 advertisement through their existing repository paths, so those references resolve when this folder resides under `proof/edition/print/`.

The poster gallery uses the SVG master. To refresh the lossless WebP fallback, export `artwork/foldout-poster.svg` at 1440 pixels wide with Inkscape, then encode the RGB image as `media/open-register-poster.webp` using lossless WebP.

## File checks and release decision

Each page contains an explicit trim box and a media/bleed box 3 mm larger in every direction. Artboards use vector paths and live embedded text where lettering is not deliberately custom drawn. There are no linked raster images or effective-PPI dependencies in these new PDFs. Ink artwork uses DeviceCMYK and knockout graphics. Ink recipes peak at 163% combined process ink in a single fill. The screen provides an illustrative paper colour. Choose a cream stock or request a white-stock drawdown to judge the two accents.

Tooling shares the artwork's page origin and boxes. On rectangular items the guide marks the trim. On the presentation folder and label sheet the shape inside the envelope defines the cut. Print-design stroke widths are a nominal 0.105 mm for cut/finish and 0.15 mm for scores; the die maker must provide its own tooling standard. Spot alternate process colours serve only as screen labels. No Pantone ink match has been established. Guide strokes request overprint; production artwork intentionally knocks out. On a blank guide the overprint setting can be inspected only in the PDF graphics state and in the intended merged workflow. Never image a tooling guide on an ordinary process plate.

The unprofiled CMYK PDFs support review and prepress discussion. A real shop must name the output condition and supply a profile before a PDF/X export, separations check, or contract proof. Artwork assumes 3 mm exterior bleed, with additional placement tolerances and stock caliper confirmed by folded and assembled dummies. Avoid varnish on adhesive zones. A blind deboss has a separate contour; foil, emboss or spot varnish require dedicated approved plates, minimum feature sizes and sample impressions. Confirm recycled/uncoated stock accepts the selected finish before quoting.

The folder is intended for A4 inserts with a 6 mm spine. Score the two spine positions, then the pocket hinge and side tabs. Glue the two pocket tabs onto the interior, leaving the top open. The slip sleeve and belly band fit the new A5, saddle-stitched journal; fit depends on the actual bound sample. Check left/right artwork alignment and transfer between art and separate tooling without fit-to-page scaling.

## Provenance and inherited work

This is a self-directed fictional studio and exhibition, developed with AI assistance. The new print system uses constructed vector geometry. No acquired photography, external icon set, customer data or realized print order is represented here. The original web archive includes an RGB A6 postcard front, A4 sell sheet and A5 advert. The downloadable reverse adds a physical function to that original front. The new press checks apply only to this edition's PDF files.
