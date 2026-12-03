# PROOF / Issue 01 campaign handoff

## The release

The campaign gives a design journal a recognizable silhouette at a glance. The black hinge of the sheet stays fixed while twelve contours open toward the free edge. The three-word line “Pull a proof.” describes an action a designer actually takes. Orange marks the moving sheet. Acid identifies the studio and reading prompts. The event takes the same drawing into a separate orange field.

Open [the format room](index.html) with a local HTTP server or the published GitHub Pages site. Both artwork selectors show a single creative file in context. The actual-pixels option displays a CSS pixel for every source pixel. Large files scroll inside the frame. Device pixel ratio and display scaling affect physical size on a monitor.

| File or directory | Contents | Use |
| --- | --- | --- |
| [formats.json](formats.json) and [placement-matrix.csv](placement-matrix.csv) | Thirteen placements, goals, canvas dimensions, art decisions, source paths and byte counts | Media and creative handoff |
| `art/` · [A5 magazine PDF](art/magazine-a5.pdf) | Nine edition SVGs, thirteen RGB JPEG exports, one A5 CMYK magazine advertisement | Vector editing, creative inspection and display delivery |
| [emails.json](emails.json) | Eight subjects, preheaders, audiences, objectives and tracked destinations | Editorial planning and proofing |
| `email/` · [launch sample](email/launch.html) | Eight responsive HTML files, eight plain-text versions, three photographic crops and a vector-study JPEG | ESP integration and downloadable proofs |
| `source/` · [file checker](source/check_release.py) | Reproducible Python artwork, print and email builders and file verification | Continued design production |

Four original campaign SVGs are referenced directly from the existing project. They are [landscape](../../marketing/ads/landscape-read.svg), [portrait](../../marketing/ads/portrait-process.svg), [story](../../marketing/social/story-01.svg) and [owned banner](../../marketing/ads/display-banner.svg). The square revision replaces an image containing a second cropped headline with a clean photograph from the original PROOF studio study. [Earlier print work](../../marketing/print/advert-a5.svg) and [the original carousel sequences](../../marketing/index.html#carousels) remain inspectable. For the broader physical collection, see the [print archive](../print/).

## Artwork and prepress

The nine requested digital dimensions appear as named rows in the matrix. The final four rows add the exhibition entrance, transit shelter, roadside board and owned website. The landscape shelter and roadside masters use artwork coordinates and a stated aspect ratio. Their inch or millimetre size depends on the media owner's mechanical drawing. Final outdoor safe area, viewing distances, mounting obstructions, output profile and vendor proof remain installation decisions.

The magazine PDF has a 148 × 210 mm trim and 3 mm of bleed on every edge. The 154 × 216 mm MediaBox equals the BleedBox. The image-free illustration is vector throughout. Black uses K only. Signal orange uses CMYK 0 / 75 / 83 / 0. Four Liberation font subsets embed in the file. The publisher URL is clickable. This PDF 1.4 layout proof has no output intent or PDF/X certification. Agree a printing condition with the publication and proof the orange before a production run.

Keep the SVGs for editable type and paths. Their Arial, Georgia and Courier-family declarations use local equivalents where needed. Raster delivery is fixed at the pixel dimensions in the matrix. First-party project photography is AI-generated imagery from the original PROOF archive. The sheet study is original vector artwork constructed by interpolating twelve curves around a common hinge.

## Mail modules and tracking

The 600 px table shell has a restrained publication header, section label, live headline, lead paragraph, supporting rows, button and footer. The launch and invitation use an orange headline panel before the image. The process feature puts the decision first. The newsletter is a short digest, and the appreciation note gives the reader an exercise before linking back to the journal. Mobile rules switch to 21 px gutters and a 45 px headline at 620 px and below. The primary links use live text over a fixed background. JPG image assets are hosted by the portfolio.

All eight CTA URLs carry `utm_source=proof_journal`, `utm_medium=email`, `utm_campaign=issue_01` and an individual `utm_content` slug. The text alternative preserves the full destination, including any reader-page fragment. The purchase reminder links to an edition preview. The online event opens a local sample reservation without collecting information.

The format room can load each HTML email in a 600, 390 or 320 px preview constrained by the available width. Its blocked-images simulation shows the written alternative in the image slot. The dark preview applies the intended dark palette. Vendor auto-inversion, Outlook’s Word engine, Gmail rewriting, real unsubscribe handling and ESP delivery still need inbox testing and production configuration. No message was sent or paid placement booked.

## Rebuild and verify

Start with the full portfolio checkout so the four retained SVGs and original PROOF photographs resolve. Dependencies are Python 3, Pillow, lxml, pypdf, ReportLab, Inkscape and Liberation fonts. The magazine program accepts a custom TTF directory through `PROOF_FONT_DIR`.

```sh
python source/build_campaign.py
python source/build_emails.py
python source/build_magazine.py
python source/check_release.py
```

The checker inspects each JPEG's encoded dimensions and mode, each SVG's declared dimensions, byte inventory, email structure and CTA consistency, and PDF boxes, embedded fonts, color operators and live type. The campaign contact sheet and rendered magazine proof were visually inspected. Inkscape's older SVG 1.1 decoder needed a temporary PNG representation of the retained masters' embedded WebP photographs during JPEG export. The original editable SVG payloads remain intact.

## Inspection record

The square, portrait, banner, and long-form placements were inspected together as a contact sheet. The magazine PDF was rasterized and inspected at page scale. A Node DOM-model check exercised all thirteen selectors' file and landing choices, comparison visibility, 1:1 dimension assignment, the seat-confirmation toggle and all eight email metadata panels. Those checks cover interaction logic. Native browser layout and inbox service rendering require separate verification.

| Text and background | Contrast |
| --- | ---: |
| Ink on paper | 15.36:1 |
| Ink on orange | 5.51:1 |
| Ink on acid | 14.90:1 |
| White on ink | 17.64:1 |
| Paper on email dark background | 13.42:1 |
| Secondary gray on paper | 6.46:1 |

Issue-specific email links open Observation on page 4, Material on page 10, Revision on page 16 and Release on page 20. The page numbers were checked against the authored journal content.
