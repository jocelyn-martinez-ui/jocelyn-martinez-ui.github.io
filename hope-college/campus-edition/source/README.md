# Room to Learn — Campus Edition

Independent retrospective design study by Jocelyn Martinez. Graves Hall appears in the scholarship appeal, Van Vleck Hall in the alumni correspondence, and Dimnent Memorial Chapel in the Giving Day event invitation.

## Editable layout and output

Open the six SVG files in a vector editor with support for editable text and image clipping. Keep the links folder beside the SVGs. The files retain separate type, rules, background fills, image links and clipping paths. The package uses standard SVG, Python and JPEG formats.

| Layout | Trim or screen size | Output |
| --- | --- | --- |
| scholarship-poster.svg | 9 × 12 in | PDF page 1 |
| alumni-postcard.svg | 6 × 4 in | PDF page 2 |
| alumni-postcard-reverse.svg | 6 × 4 in | PDF page 3 |
| field-notes-screen.svg | 1920 × 1080 px | RGB JPEG |
| alumni-social.svg | 1080 × 1350 px | RGB JPEG |
| scholarship-web.svg | 1200 × 628 px | RGB JPEG |

The print SVG canvases include 0.125 in bleed on all four edges. The PDF embeds subset fonts, preserves live text and defines separate trim and bleed boxes. The color fills use process CMYK, and the linked photographs are RGB. Arrange a destination ICC profile, physical proof and postal clearance with the printer before a production mailing. The specimen uses no personal or address information.

Web colors are Hope Blue #002244 and Hope Orange #F46A1F. Print solids are C100 M76 Y10 K65 and C0 M74 Y100 K0. Source layouts use Liberation Sans and Liberation Serif, with Arial and Georgia editing fallbacks.

## Rebuilding the exports

Place this source folder inside an enclosing output directory. From this source folder run `python build.py`. It rebuilds the SVGs and exports the proofs, screen art, previews and source ZIP to the parent folder. Requirements are Python 3, Pillow, ReportLab, pypdf, Inkscape and Liberation TTF files. Set CAMPUS_FONT_DIR if font files are installed at a different path. The script generates the SVG and printed artwork from shared layout coordinates. Incorporate manual changes into the script before rebuilding or export directly from the edited SVGs.

## Photographs and licensing

Campus photographs by MSwierenga, May 18, 2023. Cropped, resized and recompressed files and the graded Graves Hall photograph are shared under the originals’ Creative Commons Attribution-ShareAlike 4.0 license. The photo adaptations appearing in the exports share this license.

- [Graves Hall at Hope College](https://commons.wikimedia.org/wiki/File:Graves_Hall_at_Hope_College.jpg)
- [Van Vleck Hall at Hope College](https://commons.wikimedia.org/wiki/File:Van_Vleck_Hall_at_Hope_College.jpg)
- [Dimnent Memorial Chapel](https://commons.wikimedia.org/wiki/File:Dimnent_Memorial_Chapel.jpg)
- [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

The placement sheet includes feed copy, alternative text, proposed timing and tagged links for both digital placements. The linked Van Vleck photograph is a 2,800-pixel derivative of the photographer’s full-resolution original.

The reverse carries a vector single-K reply code with a four-module quiet zone and a readable fallback URL. The printed route opens the tagged local giving demonstration. The vendor proof ticket records placed-image resolution, separation decisions and the outstanding physical proof.

## Alumni correspondence reference

The illustrated picture side of a PCK Series campus postcard, postmarked September 1909, is reproduced as a small archival detail. The original published card is in the U.S. public domain. Scan from the Conrad and Dee Bult Postcard Collection, Calvin University, BultPC_Holl1-4_108. The modern landmark photographs retain their CC BY-SA 4.0 credits.

[Archive record](https://digitalcommons.calvin.edu/hh_bult_postcards/93/)
