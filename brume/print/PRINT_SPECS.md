# BRUME print and packaging sources

Jocelyn Martinez’s self-initiated lighting identity uses a mark derived from the lamp’s vertically ribbed foot. A horizontal displacement crosses the mark high on Ivory, centrally on Amber and low on Plum. Moving the band identifies the time of day associated with the edition. It indicates a design choice, without expressing a photometric measurement.

## Trim and bleed

Dimensions are in millimetres. Each consumer-facing SVG includes three millimetres beyond the trim on all four sides. Its viewBox places the trim origin at 0,0. Each file contains live editable type. Photographic crops and the display face are embedded so each file can be opened independently.

| Artwork | Intended trim | SVG extent |
| --- | --- | --- |
| Gallery poster | 700 × 1050 | 706 × 1056 |
| Brochure, inside and outside | 297 × 210 | 303 × 216 |
| Edition label | 100 × 150 | 106 × 156 |
| Magazine ad | 148 × 210 | 154 × 216 |
| Postcard front | 148 × 105 | 154 × 111 |
| Product card | 105 × 148 | 111 × 154 |
| Finish sheet | 210 × 297 | 216 × 303 |

The A4 brochure folds at 148.5 mm into A5-format leaves. The outside spread puts the back cover at left and front at right. The inside spread places the detail and silhouette on facing pages. Foreground type is set away from the fold. Both spreads have one outer perimeter of bleed and an uninterrupted central fold.

### Embedded photograph resolution

These effective horizontal PPI values were computed from decoded JPEG pixels divided by their millimetre widths at intended trim. The current export uses the available source crop, capped at 300 ppi. The original masters remain in Git history. Colour photographs and legacy flats are RGB screen proofs.

| Embedded placement | Previous PPI | Review PPI |
| --- | ---: | ---: |
| 700 × 1050 mm poster | 32.4 | 53.8 |
| Inside brochure, left / right | 116.3 / 115.5 | 274.7 / 272.8 |
| Outside brochure | 103.9 | 257.5 |
| A5 ad | 102.3 | 253.3 |
| A6 postcard | 148.4 | 234.3 |
| A6 insert | 125.6 | 300.1 |
| A4 finish sheet | 93.2 | 207.5 |

The brochure now folds on the nominal 148.5 mm centre without printing the former 149 mm rule. All three edition labels and the original carton diagram contain vectors and live type. The retained web mockups show simulated applications.

The 1536 × 1024 px hero plate limits the poster to 53.8 ppi at this crop. Obtain a higher-resolution image or assess a full-size detail strip at the planned installation distance before approval. The artwork uses an RGB palette and has no printer-assigned output intent. Uncoated, lightly textured paper is the proposed finish. Samples should establish ink coverage, colour, legible small type and fold performance on a chosen stock.

## Folding carton and edition labels

The reverse-tuck concept proposes an outer carton of 240 × 240 × 300 mm. The one-piece outer net occupies an envelope of 980 × 824 mm. Its explanatory drawing page is 1040 × 972 mm with a separate key. Inspect the SVG at full size to read the 20 mm side-seam glue flap, four equal 240 mm face widths, 300 mm body height, opposing 240 mm major flaps and 22 mm tucks. Dust flaps appear on both side panels at each end.

Cut is solid, fold is dashed and glue is hatched. Diagram marks and notes on the explanatory drawing belong on a non-printing technical layer in a production file. A centred applied label starts 70 mm from each vertical edge and 75 mm from the top and bottom of the front face. The proposed stock is an uncoated board with an opaque paper label.

| Edition | Identifier | Printed label |
| --- | --- | --- |
| Ivory | BR-02 | Pale mineral field, high register |
| Amber | BR-03 | Copper field, centre register |
| Plum | BR-01 | Wine field, low register |

Lamp dimensions, protective cushioning and drop resistance need engineering and physical samples. A real vendor would supply a substrate-calibrated CAD net and finish proofs. The collection is fictional. Electrical data, commercial release and manufacturing approval fall outside the scope of these design studies.

## Mockups and reconstruction

All three blank settings were generated for this project. The photographed poster frame, paper spread and carton contain no generated lettering. The actual trim artwork is rasterised and registered to each photographed surface. The two brochure pages follow separate strips into the crease. Surface shading carries through the printed artwork. Original blank plates are in [plates](plates/) and placed comparisons are in [mockups](mockups/).

- [Editable flat artwork](svg/) contains the current poster, brochure, carton diagram, seven label and collateral masters.
- [Earlier label versions](archive/) contains the two Plum drafts from the prior identity.
- [Build the editable SVGs](build_print.py) reads the site's bundled Barlow Condensed display font and new lamp photography. Run this script with Python and Pillow.
- [Rebuild photographic placements](build_mockups.py) reads the current flat artwork, trims the bleed and applies the actual composition. It requires Inkscape, Barlow Condensed ExtraBold installed for raster export, Pillow and NumPy.

The SVGs, placements and specifications are digital proofs. The public package includes the actual current source artwork.


## Plum carton revision

[Open the carton study, full-size proof and home paper dummy](../hours/anatomy/print/). The original explanatory drawing remains available alongside the revised 1:1 art. The branch reuses its knife path and twelve fold segments. Only the continuous visual register crosses the front-to-side crease. Wordmark, name and copy have their own panel margins. A single printed ink references the same 21-rib mark as the campaign. Its low, middle and high bands also have written edition identifiers.

| Handoff item | Digital verification | Physical follow-up |
| --- | --- | --- |
| Layered SVG | Seven named groups, editable text and embedded font data. Cut is one closed path. The curved 3 mm offset follows the contour and the glue tab is clear of ink. | Confirm any production offset and board allowances with the cutter. |
| 1:1 two-page PDF | Both MediaBoxes are 1040 × 920 mm. Page 1 carries RGB technical guides and the stock simulation. Page 2 has one named spot separation, BRUME-Plum, with an RGB alternate. Its rectangular TrimBox is 980 × 824 mm and BleedBox is 986 × 830 mm. The editable cut path specifies the irregular outline. All four typefaces embed as subsets; the carton contains no raster images. | Confirm substrate, ink drawdown, grain direction, crease channel, caliper, glue adhesion, surface rub and a safe insert for glass. |
| Quarter-scale paper dummy | Two US Letter pages show a 60 × 60 × 75 mm body, identical 25 mm check rulers, overlapping crosses and a clear glue tab. Both pages rendered successfully. | Print at 100%, align, cut and tape. Measure, photograph, write the actual result and retain the defective first build if it teaches something. |
| Fold projection | Front, side and top use affine views of their actual master artwork. The top typography is turned so it reads from the front. | Compare the assembled paper mockup against the digital view. |

### Adobe exercises and release notes

**Illustrator.** Open the SVG, inspect the seven named groups and install the matching editable fonts if Illustrator substitutes. Lock the technical geometry. Change the register ink on the artwork layer, then compare the low break on the back index and folded front. Keep one working copy with live type and save a separately named outlined output only if requested by a printer. Confirm every output plate and print setting in a PDF proof. The ink-only reference page supplies the intended single separation.

**InDesign.** Unzip the [three-page assembly kit](../hours/anatomy/selected-work/indesign-assembly.zip). Its JSX script and links create editable text frames, graphic frames and paragraph styles when run in the desktop application. It has been syntax-checked here; InDesign import and desktop rendering await verification. Save the resulting native file, revise the ad-page caption or master spacing by hand, then compare the PDF export with the supplied reference at 100%. Record who made the change, a screenshot and the revision date. The PDF excerpt is programmatically typeset.

**Attribution.** The original BRUME concept and portfolio direction belong to Jocelyn Martinez. The product imagery is AI-assisted. The code-built carton adaptation, vector projection, selected-work layout and supplemental print proofs are AI-assisted production for review. A future maker can add their own prototype, photographs and record of decisions. Manufacturer approval and physical safety testing remain open.

**Reference.** [RRD folding-carton style guide](https://www.rrd.com/docs/locations/ocpc/box-styles.pdf) illustrates the opposing closures. [Adobe Acrobat poster printing](https://helpx.adobe.com/acrobat/desktop/print-documents/booklets-posters-banners/posters-banners.html) describes 100% tile printing for an optional full-size unloaded mockup. [Adobe package-print guide](https://www.adobe.com/content/dam/cc/us/en/products/packageprint/new-assets/01eBook_PackageAndLabelPrinting_AdobePDFPrintEngine.pdf) explains separations and structural paths in prepress.
