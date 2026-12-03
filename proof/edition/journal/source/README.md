# PROOF / Issue 01 — Between Intention and Execution

Jocelyn Martinez portfolio · self-directed fictional studio · 24-page independent journal.

## Open a proof

The web reader and reading PDF show single A5 pages or reader spreads. The separate print master contains single pages, 3 mm bleed and a process-CMYK output intent. The original twelve-page raster publication remains in the archive.

## Contents

| Item | Purpose |
|---|---|
| build.py | Editable typesetting, design logic, vector paths, crop geometry, chapter copy and image conversion. Measurements are millimetres except point sizes. |
| layout.json | Baselines, swatches, named type roles and copy for all pages as emitted by the build. |
| rebuild-indesign.jsx | InDesign ExtendScript that reconstructs the edition using live type and the linked art-only PDF. |
| links/artwork.pdf | Art-only 24-page CMYK PDF for the reconstruction, including photograph placements and vectors. |
| links/hero-studio.webp, links/acetate-source.jpg | Generated source photographs used in the editorial plates. |
| fonts/ | Four unmodified Liberation TrueType faces and their license. |
| check_pdf.py, requirements.txt | Independent PDF object checks and versioned Python dependencies. |

## Rebuild the PDF edition

Install Python 3.12 and the versions in requirements.txt in a virtual environment. Install a CMYK ICC profile and point the **PROOF_CMYK_PROFILE** environment variable at the full file path. The supplied print proof used Ghostscript’s **Artifex CMYK SWOP Profile**. That working condition serves this digital study and needs replacement with the supplier’s actual paper/press profile for production. Converting the source photography under another output condition changes its color and the rebuilt checksum.

Run **python build.py** in this directory. By default it writes the reading and print PDFs in the parent folder, regenerates links/artwork.pdf and layout.json, and writes plates.json with the crop calculations. Override the PDF destination with **PROOF_OUTPUT**. Run **python check_pdf.py /path/to/output** to inspect both finished PDFs.

## Reconstruct in Adobe InDesign

1. Unzip the entire package. Install the four supplied fonts before starting InDesign. Keep **links/** and **layout.json** beside the JSX.
2. In the InDesign Scripts panel, reveal the User folder. Copy the extracted source folder there, keeping its subdirectories, and run **rebuild-indesign.jsx**. The script asks for an INDD save location at the end.
3. The document uses facing A5 pages, 3 mm bleed, a 5.35 mm baseline interval and three parent-page grid arrangements: Cover, Reading and Plate. The script places the CMYK plates on a locked layer and reconstructs headings, captions, folios and body type on a separate editable layer. Paragraphs keep their proofed line breaks. The italic character style and named process swatches can be edited in their native panels.
4. Inspect every spread beside **issue-01-screen.pdf**. Check font substitution, optical spacing, the joined illustration at pages 10–11, live folios and text overflow. Body frames preserve the issue’s approved line endings. Clear the forced breaks and retune the measure for substantially rewritten copy.
5. In Links, confirm the art PDF resolves. To edit original shapes, edit **build.py** and rerun the build, then update the placed PDF. For a substantial change to imagery or composition, rerun the reconstruction from a fresh document.
6. The print supplier must specify the ICC output condition and acceptable total ink coverage. For a requested PDF/X-4 delivery, select the supplier’s preset, use single pages, embed the approved destination profile, include document bleed, and run Acrobat Preflight against that exact PDF/X standard. Check separations, any process-to-spot conversion and overprint preview. Request a physical color proof and folded dummy.

The PDFs were generated using ReportLab and tested programmatically. Adobe InDesign and Acrobat execution remain unverified. The JSX creates an INDD only when run in InDesign. No native INDD or certified PDF/X file is included.

## Editorial and production decisions

The 24-page self-cover fits six folded sheets. A 120 gsm uncoated sheet with grain parallel to the spine and two-wire saddle stitching is proposed. Actual grain, caliper, creep, sheet size, stock, ink absorption and tolerances require a printer's approval. The output is unimposed.

The quiet reading grid gives paragraphs a single measure and separates captions from prose. Heavy sans-serif sets display and italic serif signals a shift into commentary. The original 900 px studio photograph is used at small physical sizes so its detail survives. A second AI-generated acetate study demonstrates how a fold touches and shadows a surface. A new full-bleed vector illustration carries scale across the central visual spread. The orange sheet returns on the covers, while acid yellow is reserved for the action on the corrected launch card.

The studio, stakeholder feedback and review dates are fictional. The two photographs are AI-generated concept imagery. Editorial text, typography, illustration and production code were developed with AI assistance. The package does not document a physical press run.
