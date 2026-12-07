# INTERVAL print and web edition

Run the following from the `interval` directory. The design uses the local Instrument Sans variable font, with its licence in `assets/fonts`. All deliverables are checked in. The deployed site needs no build step.

- `python source/edition.py` uses Node to read the programme from `data.js`. It creates four PDFs with live type, vector marks, hyperlinks and 3 mm of bleed, then exports trimmed WebP proofs, four social frames, a story and three PNG display ads. It requires FontTools, ReportLab, PyMuPDF and Pillow.
- `python source/material.py` uses NumPy, SciPy and Pillow to project the trimmed artwork onto the wall and book studies. It uses a fixed seed. Run it again after changing the featured sheets.
- From the repository root, run `python interval/source/check.py` with Playwright and Chromium. The optional `CHROMIUM` environment variable selects a local browser executable. The test server binds to loopback.

The PDFs use RGB artwork. The guide is in reader order. Ask the printer for a stock profile, imposition, ink drawdown for Signal and a folded proof before approving production. Check registration and the smallest reversed lines at actual size. Scan the final signs from the intended distance. The QR links use the public portfolio domain. They must change if the festival moves.

The room, tape and string images are illustrative. The wall and spread are procedural studies. None documents a physical installation or an actual print run.
