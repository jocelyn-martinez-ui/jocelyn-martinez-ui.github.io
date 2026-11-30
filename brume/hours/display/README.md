# Borrowed hours. / Display advertising

Open `index.html` to inspect the seven placements at their actual CSS-pixel sizes. Choose **Fit to width** on narrow screens. A media buyer can use `delivery.csv` to associate each JPG or GIF with its own landing URL. A JPG or GIF file alone cannot carry a click target.

## Delivery

| Placement | Lead treatment | Executions |
|---|---|---|
| 300 × 250 | Plum, photograph cut by a time ticket | A and B in JPG, GIF and HTML5 |
| 728 × 90 | Amber, horizontal sequence with a dedicated action field | A and B in JPG, GIF and HTML5 |
| 300 × 600 | Ivory, stacked headline and windowsill portrait | A and B in JPG, GIF and HTML5 |
| 320 × 50 | Ivory, close-cut miniature and a compact verb | JPG |
| 336 × 280 | Amber, vertical image paired with an observation | JPG |
| 160 × 600 | Plum, tall glass silhouette and a low time stamp | JPG |
| 970 × 250 | Three finished lamps shown side by side | JPG |

**Static** — native-size RGB JPGs are in `exports/`.  
**Animated** — the GIFs play one reveal and hold a readable last frame. The first frame contains the headline and action.  
**HTML5** — traffic one ZIP from `html5/` for each size and variant. Each ZIP includes an entry `index.html`, font notices, inline size metadata, and one overridable global `clickTag`. The media stays inside the file. Native link activation supports keyboard input. A reduced-motion preference shows the final image immediately.  
**Editable artwork** — `artwork/` holds one SVG per layout and headline. Photography and subsetted fonts are embedded. Copy, colored shapes, time labels, and image layers remain separate. The master font families are DM Sans, DM Serif Display, Barlow Condensed and IBM Plex Mono. Font availability and SVG text interpretation vary by design editor.

## Headline test

Randomize A (“Borrowed hours.”) and B (“Three finishes.”) evenly within the same size, audience, placement and media type. All other artwork and the chosen finish remain fixed within a pair. Use the exported URL in the trafficking sheet. Only the variant in `utm_content` changes between destinations for the same size.

The primary proposed outcome is the fraction of landing sessions in which the visitor first changes the finish. Read alongside CTR and saves per landing session. A may make more people curious enough to visit. B may prepare more visitors to use the comparison. This concept includes no paid-media results.

## Edit and rebuild

Edit positions, crops, line breaks and copy in `source/layouts.py`. Text coordinates are baseline references. Run `python source/build.py` with Python 3.10+, Pillow, fontTools and Brotli. `build.py` uses the original BRUME plates and website fonts when run from the portfolio checkout. The downloadable kit also includes these inputs under `source/assets/` for offline rebuilding. The finished files are static and can be viewed without Python.

Photography comes from Jocelyn Martinez’s BRUME lighting concept. The original project identifies its product photographs as AI-generated. The three times are editorial scene settings. The compared product is an unmanufactured concept.
