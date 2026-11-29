# LITTORA & VERDANT HOUR — implementation handoff

## What is included

Two self-initiated fictional brand projects are integrated into the portfolio's existing static HTML, CSS, and JavaScript structure. Each includes a landscape hero, an identity board, three applications, editable identity assets, original AI-generated photographic sources, and a documented case study.

The case studies use the portfolio's ivory frame, expressive serif headings, sans-serif supporting text, thin rules, and generous image scale. Their own artwork provides the distinction between the coastal retreat and the botanical tea collection.

### LITTORA — a clear frame for open time

The story follows invitation, arrival, making, and keeping. One horizon rule connects a welcome invitation and sample programme, two usable field-journal spreads, and three wayfinding signs. Each application has a short explanation of how the hierarchy or space serves its task.

Typography: Cormorant Garamond and DM Sans. Palette: tidal teal `#214E54`, shell `#F3EEE5`, sand `#D7C5AF`, mist `#9CAFAE`, and ink `#2C3937`.

### VERDANT HOUR — a daily ritual, made visible

The story follows choosing a blend, preparing, pouring, and noticing. Dawn, Noon, and Dusk share a label grid and distinct moment symbols. A three-panel printed guide and a responsive product selector carry the same idea into practical use.

Typography: Newsreader and DM Sans. Palette: forest `#263F31`, sage `#A4AB8C`, parchment `#F1E9DA`, clay `#B56845`, and ochre `#C2A66E`.

## Routes and source

| Route from the repository root | Purpose |
| --- | --- |
| `littora/index.html` | LITTORA case study and downloads |
| `verdant-hour/index.html` | VERDANT HOUR case study and downloads |
| `verdant-hour/ritual.html` | Working product concept |
| `index.html#identity-collection` | Both projects within the homepage |
| `graphic-design.html#littora` | Graphic-design collection entry |
| `graphic-design.html#verdant-hour` | Graphic-design collection entry |

The product selector supports `?edition=dawn`, `?edition=noon`, and `?edition=dusk`. An unknown edition falls back to Dawn.

Five existing files are updated: `index.html`, `graphic-design.html`, `projects.html`, `image-credits.html`, and `work-paths.js`. The project index now has 36 entries; the homepage filters contain 16 case studies. The original five-item Featured selection is preserved.

New shared presentation files are `brand-identities.css`, `brand-identities.js`, and `assets/identity-collection.css`. The project folders contain the case pages, optimized images, editable SVGs, source scripts, documentation, and downloadable kits. Styles are scoped to the new presentation or its product prototype.

No package installation, framework, server, or build command is added to the deployed site. Existing portfolio styles and local fonts remain dependencies of the case pages. The optional Python artwork scripts are authoring utilities; GitHub Pages serves the already-created assets.

## Integration

The review branch is `design/littora-verdant-portfolio-stories`, based on `be6b4657759217729e447debb358b2a5024c62af`. Review its pull request and preview evidence, then merge through the repository's normal process to include the work in its publishing source.

For manual integration, copy the supplied changed-file overlay into the repository root while preserving its paths. It contains the complete new project folders and the five updated existing files. Review the existing-file changes if the destination has moved beyond the recorded base commit. Keep the existing shared styles, font assets, navigation destinations, and remaining portfolio files in place.

The brand ZIPs are artwork packages. VERDANT HOUR supplies its two unmodified photographic PNGs in a separate source-photography archive; its main kit includes the optimized photographic sources used by the artwork. The repository and integration overlay additionally contain the case pages and working digital application.

## Checks performed

- Visually reviewed both case studies, the VERDANT HOUR product concept, and the new homepage collection in Chromium at nominal widths of 390, 768, and 1440 CSS pixels. No horizontal page overflow was observed. These are responsive browser checks, not physical-device tests.
- Corrected tablet navigation wrapping, package-image cropping, journal caption clearance, the type descriptions, application captions, tablet card-heading alignment, and prototype CTA spacing found during review.
- Opened an artwork enlargement with Enter, closed it with Escape, and verified that focus returned to the original artwork button.
- Verified that selecting Noon updates the pack, name, blend, reflection, and pressed state. Tested Left/Right, Home, and End keyboard selection, a restored Dusk URL, and the fallback for an unknown edition. Checked the mobile Dusk selection and the ritual-section link.
- Verified the homepage's Graphic & Brand filter shows 8 projects, All shows 16, and Featured returns to 5. Both new projects are available through the graphic filter.
- Captured the product's desktop and mobile screenshots from the actual implemented page. These are the images used in its case study.
- Audited 128 `href`/`src` references across the three new HTML pages; all local file and fragment targets resolved. All 17 authored HTML images have descriptions.
- Ran the repository's 62-test quality suite successfully and checked the syntax of the new JavaScript. Both brand archives and the photography companion passed ZIP CRC checks. Both final VERDANT HOUR downloads were tested through the page and matched their local archives by SHA-256.
- Inspected reduced-motion styles in source. This preference was not emulated in the browser.

The screenshots in `previews/` record the actual browser output. The accompanying [design review](REVIEW.md) explains the reference observations and the changes from the recovered earlier work.

## Production scope

All requested website artwork and implementation files are included. No required website assets remain missing.

These projects are fictional concepts with disclosed AI assistance. Physical print, materials, viewing distance, packaging manufacture, tea formulations, and research with participants have not been validated. The editable artwork is suitable for further design development; a printer would need final production specifications and proofs.
