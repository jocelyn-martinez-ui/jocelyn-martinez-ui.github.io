# Plain Sight — print and production notes

## Observation Archive, edition 04

| Artwork | Format verified with Poppler | Placed raster resolution |
| --- | --- | --- |
| [Reading edition](../downloads/PLAIN_SIGHT_Studies_01-03.pdf) | 24 pages, A4 portrait, 210 × 297 mm | 109–1244 ppi |
| [Exhibition poster](../downloads/PLAIN_SIGHT_Observation_Poster.pdf) | 1 page, A3 portrait, 297 × 420 mm | 156 ppi |
| [Observation card](../downloads/PLAIN_SIGHT_Observation_Card.pdf) | 2 sides, A6 landscape, 148 × 105 mm | 273 ppi on the illustrated side |

These are finished RGB review artworks. Type stays vector and the Bodoni Moda and DM Sans fonts used for lettering are embedded. The book uses a 36-point primary margin with intentional edge plates. The media, trim and bleed boundaries coincide. An external bleed, output intent, conversion to a printer's target profile, imposition and a physical proof are pending. The lower-resolution images require a size or source-resolution decision for print.

The two-sided card suggests an uncoated writable stock. The poster uses a solid mulberry field. Paper finish and ink coverage are design proposals. A physical sample is needed to assess the dark field, highlight detail and legibility at viewing distance.

The production source is [build_publication.py](../src/build_publication.py). It embeds the five existing AI-generated source scenes and selected derivatives, writes the final PDFs, and renders the reader pages and exhibition previews from those PDFs. The downloadable edition-02 file and earlier identity guide remain available. Edition 03 can be retrieved from the baseline commit listed in the [verification notes](observation-archive/verification.md).

## Previous-edition identity guide

- **Document:** `downloads/PLAIN_SIGHT_Identity_and_Production_Guide.pdf`
- **Status:** Preserved historical guide; the reconstruction system is documented in `reconstruction/system.md`.
- **Pages:** 8
- **Format:** A4 landscape. Illustrated color, typography, composition and scope notes.

## Posters and social

- **Six posters:** `assets/posters/poster-01.svg` through `poster-06.svg` at an 840 × 1150 design viewBox. Vector type, embedded WebP source imagery. They are editable visual masters, **not press-preflight files**.
- **Six square campaigns:** `assets/social/social-01.svg` through `social-06.svg` at 1080 × 1080 px.
- **Two carousels:** `assets/carousels/` contains 12 SVG slide masters at 1080 × 1350 px.
- **Four stories:** `assets/stories/` at 1080 × 1920 px.
- **Web banners:** `assets/banners/` 1600 × 420, 1200 × 628 and 970 × 250.

## To prepare for physical production

1. Confirm production substrate, vendor profiles and actual finished size.
2. Create final design with 3 mm bleed and vendor-safe marks when required.
3. Replace any full-size images whose effective resolution is below the printer's agreed threshold.
4. Perform ICC-aware CMYK/spot-color conversion with a proofing workflow, if required.
5. Export PDF/X format if requested and embed/outlining policy as agreed with the printer.
6. Run font/bleed/color/overprint preflight and obtain a physical proof.

These steps are not represented as completed.

The previous 24-page publication is preserved in `downloads/archive/PLAIN_SIGHT_Studies_Edition02.pdf`. Rebuild the new PDF and exact previews with `src/build_publication.py`, then regenerate the website with `src/build_site.py`.
