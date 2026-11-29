# LITTORA — A little closer to quiet.

**Self-initiated brand identity concept.** LITTORA is a fictional coastal creative retreat for people who want time for writing, making, and unhurried observation. The work comprises an original identity, two AI-generated source photographs, a welcome set, a field journal, a small wayfinding system, and a portfolio presentation. There is no client commission, operating retreat, completed print production, or measured business result behind this concept.

## Creative direction

The identity is coastal, mineral, spacious, and quietly sculptural. Tidal teal gives the pale paper and limestone a clear visual anchor. Cormorant Garamond contributes an expressive literary voice; DM Sans carries times, instructions, and practical labels. The widely spaced wordmark and original horizon/tide mark share the restraint of the applications.

The central idea is **a horizon to return to**. A level rule does a real job throughout the system: it separates invitation from information, gives an arrival programme a clear beginning, anchors a journal's prompts, and holds the hierarchy of a directional sign. The applications follow one coherent sequence: invitation → arrival → making → keepsake.

### What was refined

The recovered earlier hero used a wordmark over coastal scenery. It established atmosphere, but gave little evidence of a tangible identity. The earlier board explained colour and type more clearly than it explained how the brand would work. The revised hero shows precisely positioned, editable artwork on a new stationery photograph. The board demonstrates an actual programme hierarchy. The journal contains two genuinely different guided spreads, and the signage provides arrival, direction, and quiet-room information. The horizon is now a repeatable functional rule.

The recovered preview PNGs were viewed for critique and continuity, then kept outside the deliverables. Reference A informed broad coastal mood, restrained colour relationships, and generous space. Its layouts, text, and branding were not traced or included. All supplied artwork was rebuilt for this concept.

## Palette and typography

| Colour | HEX | Role |
| --- | --- | --- |
| Tidal teal | `#214E54` | Primary type, mark, rules, and dark presentation field |
| Shell | `#F3EEE5` | Main paper and identity ground |
| Sand | `#D7C5AF` | Presentation ground and mineral warmth |
| Mist | `#9CAFAE` | Quiet boundaries and supporting colour |
| Ink | `#2C3937` | Supporting dark tone |
| Paper | `#FCFAF6` | A lighter working-page ground |

The typography is **Cormorant Garamond** regular/italic and **DM Sans** regular. The supplied fonts are distributed under the SIL Open Font License; their original licence texts are in `assets/fonts/`. Source filenames are preserved. The fonts are embedded in every SVG containing text, so browser display does not require a remote font service.

## Finished presentation assets

Each listed composition has an editable `.svg` master and a same-name optimized `.webp` preview in `assets/`.

| Basename | Dimensions | Content |
| --- | --- | --- |
| `hero` | 1600 × 1000 | Art-directed stationery photograph with exact live vector brand artwork |
| `brand-board` | 1600 × 1600 | Primary identity, secondary mark, palette, typography, image direction, and hierarchy proof |
| `welcome-set` | 1600 × 1000 | Invitation and an illustrative daily programme |
| `journal-spread-01` | 1600 × 1000 | Listening and close-observation journal presentation |
| `journal-spread-02` | 1600 × 1000 | Making and keeping journal presentation |
| `wayfinding` | 1600 × 1000 | Three actual sign masters presented as a coordinated system |
| `system-detail` | 1600 × 900 | Enlarged functional horizon rule and typographic hierarchy |

### Individual identity and application masters

| File | Dimensions | Intended use |
| --- | --- | --- |
| `wordmark.svg` | 1000 × 280 | Teal primary lockup on transparency |
| `wordmark-reversed.svg` | 1000 × 280 | Shell primary lockup on transparency; use over a dark ground |
| `mark.svg` | 256 × 256 | Teal secondary horizon/tide mark on transparency |
| `mark-reversed.svg` | 256 × 256 | Shell secondary mark on transparency |
| `invitation.svg` | 900 × 1200 | Complete introductory invitation |
| `schedule.svg` | 900 × 1200 | Useful illustrative programme with times, activities, and short descriptions |
| `journal-cover.svg` | 900 × 1200 | Field-journal cover with a personal name line |
| `journal-interior-01.svg` | 1800 × 1200 | Flat listening/observation spread |
| `journal-interior-02.svg` | 1800 × 1200 | Flat making/keeping spread |
| `arrival-sign.svg` | 600 × 900 | Arrival guidance and welcome-table direction |
| `studio-sign.svg` | 900 × 600 | Making-studio direction |
| `quiet-sign.svg` | 600 × 900 | Quiet-room identification and etiquette |

Same-name WebP versions are also supplied for convenient preview. Dimensions are artwork coordinates, not a specification for an existing physical site or print job. Production bleed, stock selection, and sign measurements would be set with a real fabricator.

## Photography and provenance

The two source photographs were created specifically for this concept with OpenAI's image-generation tool. The coastal photograph is an original imaginary landscape; the blank materials photograph is a fictional still life. Neither is documentary evidence of a place, event, or physical print run.

- `assets/coast-source.jpg` and `assets/coast-source.webp`: optimized landscape source, 1536 × 1024.
- `assets/materials-source.jpg` and `assets/materials-source.webp`: optimized blank stationery source, 1536 × 1024.
- `assets/IMAGE_PROMPTS.md`: complete original prompts and generation disclosure.
- The downloadable kit preserves both unmodified original PNG outputs in `photography/originals/`.

The only processing of the generated raster sources was file-format conversion and compression. The hero's lettering and identity were authored as editable SVG elements over the blank photograph, using transforms aligned to its paper planes. All other layouts, lines, arrows, typography, and symbols are code-authored vector artwork.

## Editing and rebuilding

### Editable SVG masters

`src/build_assets.py` uses the Python standard library. It reads the bundled WOFF2 fonts and optimized JPG source photographs, and writes self-contained SVGs. Text remains text; graphic marks remain editable paths. No browser, third-party package, image service, or network connection is needed to rebuild the masters.

Run from this project directory:

```bash
python3 src/build_assets.py
```

To rebuild selected compositions only:

```bash
python3 src/build_assets.py hero.svg brand-board.svg
```

The SVG font-family aliases are `Littora Serif` and `Littora Sans`, mapped to the embedded original fonts. Browsers support those embedded faces. Some desktop vector editors ignore SVG font-face declarations; in that case assign Cormorant Garamond and DM Sans to the live text in the editor. Do not silently substitute a different typeface when exporting.

### Optional WebP renderer

`src/render_previews.py` makes the website previews using the exact supplied fonts. It requires Python `fonttools` with WOFF2/Brotli support, Node.js with `sharp`, and Fontconfig on Linux. These are production helpers only; the published static website has no runtime dependency on them.

```bash
python3 src/render_previews.py
```

For selected assets and external QA images:

```bash
python3 src/render_previews.py --only hero.svg brand-board.svg --qa-dir /tmp/littora-qa
```

The renderer temporarily converts the fonts for Fontconfig and removes those working files afterward. Preview fonts and PNG QA captures are not part of the repository. Both authoring scripts write production files atomically, so a preview process cannot read a half-written asset.

## Website integration

Use the `.webp` presentation images for the website, with their intrinsic width and height, meaningful alternative text, and normal responsive sizing. The supplied `index.html` in the portfolio repository is the site presentation; the kit focuses on editable artwork and production source. Keep explanatory case-study copy as selectable HTML. Link individual `.svg` masters when editable artwork is useful, rather than loading the embedded SVGs as the primary page images.

The standalone package is `downloads/littora-brand-kit.zip`. It includes this README, all source artwork and previews, the authoring scripts, original photo PNGs, and fonts with their licences. It excludes the recovered old artwork and temporary QA files.

## Verification performed

All 19 SVG masters were parsed as XML, checked against their corresponding WebP dimensions, and verified to use embedded image resources. The compositions were raster-rendered using the actual supplied fonts. Visual review covered the hero's paper-plane alignment, brand board, welcome set, journal cover, both journal spread presentations, wayfinding system, and system detail. The journal presentation captions were moved clear of the page edge after that review. The website's responsive layout is verified separately by the site integration workflow.

No required artwork is missing. The schedule, sign wording, and journal content are original fictional copy for this self-initiated concept.
