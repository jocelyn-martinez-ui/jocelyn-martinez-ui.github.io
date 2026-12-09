# INTERVAL print, motion and web edition

Run the production scripts from the `interval` directory. All finished assets are checked in. The site serves static files.

- `python source/edition.py` reads the fictional programme in `data.js` with Node. It builds six trim-and-bleed PDFs, trimmed WebP proofs, four social frames, one story and three display ads. It also packages the live-type poster PDF with six outlined SVG plates. Dependencies are FontTools, ReportLab, PyMuPDF and Pillow. The local Instrument Sans licence is in `assets/fonts`.
- `python source/material.py` projects the exact trimmed pages onto the procedural wall and reader’s spread. It uses Pillow, NumPy and SciPy.
- `python source/film.py` renders a silent 12-second H.264 ident at 1280 × 720 and 24 fps, plus a still image. It uses Pillow, FontTools and FFmpeg with libx264. The film holds the fully opened mark between 5.30 and 7.60 seconds.
- Run `python interval/source/check.py` from the repository root for the keyboard, reduced-motion, planner, reader and responsive walkthrough. Set `CHROMIUM` to the installed browser executable when needed.

## Artwork and production

The cut sits at 67% of the period’s height. On the opening sheet the foot moves right by approximately 10% of the diameter and down by 6%. The poster, cover mark and film use the same proportion. Pages 2–3 continue one mark across the binding. Pages 4–5 pair the actual Saturday timetable with the tape session.

The two A4 leaves in `INTERVAL-Between-Sheets.pdf` share one circle across their long edges. Trim the 3 mm bleed and place the leaves together. In the web study the lower leaf moves two millimetres right for every millimetre of vertical separation. The Conditions poster screens the room illustration into variable-radius vector dots.

The PDFs contain RGB artwork. The A5 publication is in reader order with 3 mm bleed. Stock, ink density, imposition, fold alignment and installed sign legibility require physical proofing. The room codes target the public portfolio domain.

## Image credits

Fons Hickmann’s *Seltene Platten* (2000) appears as a credited visual reference in the case study. [Designer’s project record](https://fonshickmann.com/work/lab_seltene_platten_poster/)

The opening still life is an AI-assisted visualization made from the exact two-leaf print layout. Its art direction uses a charcoal worktable, uncoated paper, raking daylight and a hand moving the lower leaf. The foyer is an AI-assisted placement study made with the finished Hold poster as its artwork input. The art direction called for a near-front elevation, a thin aluminium frame, pale plaster, a recessed glass doorway, diffuse light and restrained monochrome grain. The PDFs and SVGs are the artwork masters. The room, tape and string images are illustrations. The mockups depict a proposed festival.
