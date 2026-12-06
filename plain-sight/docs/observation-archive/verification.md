# Observation Archive — implementation review

6 December 2026. Self-directed design project by Jocelyn Martinez.

[Open the paired browser captures](review.html) · [View the case study](../../case-study.html)

## Baseline and editorial audit

The baseline was commit `af7857adedb5e0d334c6206c8b63d18bb9947d31`. HTTP responses for all eleven public project pages, the shared project CSS, the portfolio homepage and INTERVAL's homepage matched the checked-out files byte for byte. The first set of browser captures used that unedited checkout. Both sets use the same browser, dimensions, page states and image selections.

| Material inspected | Decision |
| --- | --- |
| Seated scene, portrait crop, wall crop | Retain the Gestures spread. The same chair edge makes the change in subject legible. Place the spread in a maintained source template to preserve it through a rebuild. |
| Fabric scene, head-and-hand crop, cloth crop | Retain the full vertical movement. Give the cloth a trim-edge plate on p. 10 to change the pace after the two smaller details. |
| Anthurium, stem crop, lower ledge crop | Lead the identity with the dark flower. Make the glass, linen and stone a transferable secondary image for the card, invitation and motion. |
| Table, grouped vessels, branch and glass | Use the denser still life in the middle of Arrangements. Pair its stemmed glass with the low tumbler on p. 16. |
| Room, doorway, chair and floor | Give the room the opening of the digital archive. On the light table, locate each detail against the original tall interior. |
| 24 PDF pages, reader masters, thumbnails, font files and scripts | Retain the existing chapter starts and image destinations. Rebuild the cover, contents, chapter openings, interior plates, field assignment and colophon. Generate page images and text directly from the finished PDF. |
| Six posters, six square images, twelve carousel slides, four stories, three banners, three stationery SVGs, three contact sheets | The earlier signs, settings and repetitions remain available as prior campaign material. The current exhibition adds two distinct uses, an A3 invitation to the digital exhibition and an A6 card to write on. |
| Existing email, motion, filter, focus, light table and navigation | Keep earlier email and motion specimens on linked edition-03 pages. The current specimens lead back to OBS. 003. Retain working filters, manual image navigation, page URLs and no-script access to the collection. |
| Bodoni Moda and DM Sans | Keep the local fonts. Bodoni roman and italic carry the title and observations. DM Sans sets interactive controls and record information. |
| Portfolio front door | Update the PLAIN SIGHT card and its image to match the journal. Preserve the direct Gestures spreads link and the other projects. |

## Files and reproducibility

| Responsibility | Repository locations |
| --- | --- |
| Portfolio card | `index.html`, `career-polish.css` |
| Site templates and static output | `plain-sight/src/build_site.py`, `src/archive-home.tpl.html`, `src/case-study.tpl.html`, `src/sequence.html`, `src/*-edition03.html`; project HTML routes |
| Record metadata | `src/collection.json` contains source dimensions and measured detail bounds in parent-image pixels [left, top, width, height]. `assets/app.js` converts the rectangle to percentages at display time. |
| Identity, interaction and navigation | `assets/styles.css`, `assets/app.js`, `assets/mark.svg` |
| Book and exhibition applications | `src/build_publication.py`, `src/publication-pages.json`, `assets/publication/`, `assets/exhibition/`, `downloads/` |
| Research, comparison, production and checks | `docs/observation-archive/`, `docs/PRINT_SPECS.md`, `tests/plain-sight-edition2.test.mjs` at repository root |

From the project directory run `python src/build_publication.py` and then `python src/build_site.py`. The first requires Pillow, ReportLab, pypdf and Poppler's pdftoppm. The second uses Pillow. The deployed site is static. Its primary pages need no runtime CDN, third-party font or database.

## Verification performed

- Ran the full repository quality test command on the complete checkout. All 66 tests passed, including 17 PLAIN SIGHT tests. The two added regressions cover crop rectangle geometry and regeneration of the existing portfolio spread.

- Checked 13 project routes in Chromium 140 at widths 320, 390, 768, 1024 and 1440. All 65 viewport/route combinations stayed within the viewport. The browser recorded zero page exceptions and zero failed HTTP responses in these checks. Image decoding was checked on every route.
- Ran axe-core 4.10.3 with WCAG 2 A/AA and 2.1 A/AA rule tags across all 13 routes at 390 and 1440. Corrected the dark-band caption contrast and repeated the sweep. The repeat reported zero violations for those states.
- Measured representative foreground/background contrast ratios. Ink on paper is 10.84:1, muted ink on paper 6.13:1, paper on mulberry 9.75:1, rose on mulberry 6.85:1 and ink on sage 7.65:1.
- Opened each of the eleven crop URLs and verified the parent, selected detail, mapped outline, overlay toggles and publication destination. Re-cropped the parent pixels from each measured rectangle, resized to the supplied derivative, and compared decoded RGB pixels. The largest per-channel RMS difference across the eleven comparisons was 3.51 on a 0–255 scale. Compression and resampling introduce small differences.
- Selected all 24 reader pages. Checked image filename, extracted transcript, enlargement and the return link from page 13 to its second detail. Independently rasterized the linked PDF at 1200 px high. All 24 reader images matched the 849 × 1200 geometry. The largest per-channel RMS difference after WebP compression was 2.26 or less.
- Used keyboard controls for the Gestures spread, mobile menu and focused viewer. Tested scoped arrow navigation, Escape, return of focus to the originating photograph, and native PDF-spread disclosure. Exercised filter counts and both manual and reduced-motion states.
- Disabled JavaScript at 320 px. Checked navigation, the five full records and their crop links, all 24 publication image links and the native two-spread selector.
- Recorded local cold-load transfer sizes using Chromium's Resource Timing entries at 390 × 844 and device pixel ratio 1. The case-study opening requested about 269 kB across 11 requests. The archive opening requested about 247 kB across 12. Both selected a 480-pixel-wide hero candidate. These measurements describe the local HTTP server and this browser.
- Verified A4, A3 and A6 page geometry, embedded type, RGB raster content and effective image resolution. See [the print specifications](../PRINT_SPECS.md).

## Remaining validation

The checks cover Chromium, automatic accessibility rules and selected keyboard journeys. VoiceOver, NVDA, physical-device testing, reader interviews, email-client delivery and vendor press proofs remain untested. A useful next observation is whether a reader can identify two details of the same source without prompting.
