# VERDANT HOUR

**A small ritual. A fuller day.**

Self-initiated fictional brand identity for botanical tea and daily reflection. The intended audience is people who enjoy a small, deliberate pause: making a cup, opening a page, and noticing one thing. No client relationship, research programme, sales result, manufactured product, or health outcome is claimed.

## Creative idea

**Three moments. One daily practice.** Dawn, Noon, and Dusk give the range a clear verbal structure. Each pack shares one typographic grid; the moment name, small sun symbol, and accent color change together. The accompanying guide repeats **Prepare / Pour / Notice**, connecting the packaging to a concrete everyday interaction.

The identity is intimate and grounded. Forest green carries the brand, parchment holds the information, and three earthy accents distinguish the variants. Newsreader supplies the expressive serif hierarchy and italic voice. DM Sans handles functional details. The secondary mark is an original outlined leaf with a measured stem and three short veins.

### Revision decisions

The recovered earlier presentation established an attractive mood but relied on a single unbranded canister and repeated large wordmarks. The revised work demonstrates an actual family: three consistent cartons, three authoritative flat label masters, a reusable label hierarchy, and a sequential ritual guide. The old ambiguous leaf/hour form was replaced with a clearer botanical mark. Photograph composition, label alignment, serif scale, and spacing were reviewed in the rendered artwork.

Reference B's earthy color relationships and coordinated brand presentation informed the direction. The artwork, names, copy, marks, label layouts, and generated scenes are original to this self-initiated concept. No Pinterest artwork is embedded in the deliverables.

## Range and copy

| Moment | Illustrative blend direction | Supporting line | Reflection prompt |
| --- | --- | --- | --- |
| Dawn | Citrus & green tea | First light. Fresh page. | What deserves your attention today? |
| Noon | Garden mint | A moment in the middle. | What can you make more room for? |
| Dusk | Spiced rooibos | Close the day gently. | What would you like to carry into tomorrow? |

The blend names are creative concept directions, not a verified ingredient specification.

### The everyday ritual

1. **Prepare** — Choose a tea. Set out a cup. Make a little space.
2. **Pour** — Let the making be part of the moment.
3. **Notice** — Take one small sip. Write one honest line.

## Palette and typography

| Token | HEX | Role |
| --- | --- | --- |
| Forest | `#263F31` | Brand field, primary type, packaging base |
| Sage | `#A4AB8C` | Noon accent |
| Parchment | `#F1E9DA` | Label stock and light fields |
| Clay | `#B56845` | Dusk accent |
| Ochre | `#C2A66E` | Dawn accent |

Use **Newsreader Regular and Italic** for display and editorial phrases, and **DM Sans Regular / Medium** for functional information. The provided editable SVGs embed the original WOFF2 fonts and photographs as data URIs. Desktop SVG editors may require the supplied font files or the renderer's temporary TTF instances because embedded webfont support differs by application. The optimized WebP previews show the checked typography consistently on the site.

## Completed artwork

All dimensions below are width × height. Each listed SVG master has a corresponding optimized `.webp` preview with the same basename and dimensions.

| Files in `assets/` | Dimensions | Content |
| --- | --- | --- |
| `hero.svg` | 1600 × 1000 | Landscape project introduction with three-pack scene |
| `brand-board.svg` | 1600 × 1600 | Identity, color palette, type hierarchy, image direction, variant symbols |
| `packaging-family.svg` | 1600 × 1100 | Three related product mockups |
| `system-detail.svg` | 1600 × 1100 | Actual label hierarchy and variant coding |
| `ritual-guide.svg` | 1600 × 1100 | Three-panel guide presentation |
| `ritual-guide-flat.svg` | 1800 × 1000 | Flat three-panel guide artwork |
| `ritual-panel-prepare.svg` | 600 × 1000 | Prepare guide panel |
| `ritual-panel-pour.svg` | 600 × 1000 | Pour guide panel |
| `ritual-panel-notice.svg` | 600 × 1000 | Notice guide panel |
| `label-dawn.svg`, `label-noon.svg`, `label-dusk.svg` | 600 × 1200 each | Editable authoritative front label masters |
| `product-dawn.svg`, `product-noon.svg`, `product-dusk.svg` | 800 × 1200 each | Individual product presentations for the digital concept |
| `wordmark.svg`, `wordmark-reversed.svg` | 1000 × 300 each | Transparent horizontal signatures |
| `mark.svg`, `mark-reversed.svg` | 256 × 256 each | Transparent secondary marks |

Additional assets:

- `packs-photo.jpg` — optimized 1536 × 1024 unbranded generated carton scene.
- `ritual-photo.jpg` — optimized 1536 × 1024 unbranded generated cup-and-journal scene.
- `ritual-scene.webp` — optimized 1536 × 1024 full ritual photograph for the digital concept.
- `ASSET_MANIFEST.json` — exact palette, copy, asset dimensions, and scope.
- `IMAGE_PROMPTS.md` — exact generation prompts and provenance.

The portfolio case page is `index.html`. The separate digital application is `ritual.html`; these website files are maintained outside the artwork builder. The standalone brand kit contains the editable artwork and visual assets, not the portfolio's shared site code.

## Photography and provenance

Two original blank scenes were created with OpenAI's built-in image generation tool: a row of three unbranded cartons, and a ceramic cup beside a blank journal. The final labels and all important lettering were subsequently composed as editable SVG text and vector shapes. No generated lettering is used.

The photographs are synthetic concept images. They do not document real products or production. Format conversion and compression were used for delivery; all label composition and image cropping are explicit SVG layout operations. The exact prompts are in `assets/IMAGE_PROMPTS.md`. Original 1536 × 1024 PNG outputs are supplied in `downloads/verdant-hour-source-photography.zip`. Extract that companion archive beside the brand kit to add the project's `source-photography/` folder. The brand kit includes the optimized JPG sources actually used by the editable artwork.

## Editing and rebuilding

The source builder uses Python's standard library. From this directory:

```sh
python3 src/build_assets.py
```

It looks for the shared portfolio font folder at `../assets/fonts`, then falls back to the standalone kit's `fonts/` folder. All SVG text stays editable. Edit the variant copy, palette, and layout constants in `src/build_assets.py`, then rebuild.

Rendering requires **Inkscape**, **Pillow**, **fontTools**, and **Brotli**. Supply a temporary QA folder outside the repository:

```sh
python3 src/render_previews.py --qa-dir /tmp/verdant-hour-artwork-qa
```

The renderer creates temporary static font instances with matching family names, registers them through a temporary fontconfig file, renders the SVGs, and exports WebP previews. Intermediate PNGs, font instances, and renderer configuration remain in the supplied QA directory. Font licenses are included with the standalone kit; the portfolio uses the same SIL Open Font License font files in its shared font folder.

## Review and production boundary

The final hero, brand board, packaging family, individual product views, label system, wordmark, and guide were visually reviewed after rendering with the intended fonts. XML parsing verified the 19 masters, their dimensions, and the absence of external image/font URL dependencies. WebP dimensions were checked against the master viewBoxes. The site uses the raster previews; responsive webpage review is separate from this artwork review.

These are complete concept presentation files. Supplier dielines, physical dimensions, bleed, regulatory packaging copy, barcode data, final formulations, and printer color profiles are outside this fictional portfolio brief. No screen artwork is represented as a supplier-approved print production file.

## Download

`downloads/verdant-hour-brand-kit.zip` includes this README, all editable masters and site previews, reproducible source, optimized photographic sources, original WOFF2 font files, and the corresponding SIL Open Font Licenses. The two unmodified generated PNGs and their prompts are available separately in `downloads/verdant-hour-source-photography.zip`.
