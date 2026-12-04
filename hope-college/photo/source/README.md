# Room to Learn image production

The portfolio pairs a documentary campus photograph with an explicitly fictional studio illustration. The contained files are retrospective campaign specimens. Jocelyn’s documented campus and museum work supplies the professional context. This collection assigns photographic authorship to the original photographer.

## Source rights and provenance

| Source | Provenance and alterations | Use in a layout |
| --- | --- | --- |
| `graves-original.jpg` | **Graves Hall at Hope College**, photographed by MSwierenga, May 18, 2023. Full 4,080 × 3,072 px camera JPEG downloaded from Wikimedia Commons. The editing study adapts the image through tonal correction, local masking, cropping, conversion to tagged sRGB and resizing. The full source file is unchanged. | Credit MSwierenga, name the adaptation, and keep the attribution, source link and share-alike license with the picture or in the publication’s credits. The edited photographs remain CC BY-SA 4.0. |
| `studio-source.jpg` | A fictional environmental portrait generated with OpenAI image generation for this campaign. A high-quality JPEG working copy was made from the 1,536 × 1,024 px synthetic original. The PSD embeds a reduced copy. A tonal edit and crop highlight the hands, print and face. | Caption it as an AI-generated illustration of a fictional person and studio. The subject has no documented affiliation with Hope or a scholarship. |

Campus credit line for print or web: **Graves Hall at Hope College, MSwierenga (2023). Cropped and color-corrected for Room to Learn. CC BY-SA 4.0.** [Original and license record](https://commons.wikimedia.org/wiki/File:Graves_Hall_at_Hope_College.jpg) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Studio credit line: **Illustrative printmaking studio scene. AI-generated; subject and setting are fictional.**

Full source checksums, SHA-256:

```
7ae2c337007e1c691c3b2869a81dcd0594e73394bf0dabc7116fc93f68b5059a  graves-original.jpg
904166c3900672edb75f255be2878a9638d07c0000e69cf264010b7aa96c773e  studio-source.jpg
```

## Editable PSD files

| File | Structure | Inspection |
| --- | --- | --- |
| `graves-study.psd` | 900 × 678 px, 8-bit RGB, embedded sRGB. An embedded uncorrected JPEG smart object, red/blue channel Curves, global Curves, and a local Curves layer with a feathered pixel mask. | Hide the upper three layers to inspect the source. Toggle the local curve to see the entry and stonework brighten. Open the mask on its own to inspect the falloff. |
| `studio-study.psd` | 900 × 600 px, 8-bit RGB, embedded sRGB. The same layer order with its own channel anchors, tonal curve, and an independently sized mask centered around the face and workbench. | Isolate the local curve to compare hands, paper and face. Toggle the unmasked curves individually to see changes to the full frame. |
| `editorial-diptych.psd` | 1,080 × 600 px, 8-bit RGB, embedded sRGB. Paper background, two embedded edited photo placements, and an independent orange divider. | Reposition or resize each picture separately. The underlying campus rectangle and studio inset are independent objects. Include both image credits wherever this composition travels. |

The PSD files were written programmatically with psd-tools 1.27.0. Validation reopened them, extracted and decoded each embedded JPEG, checked the Curves records and mask bounds, and recomputed their layer composites. Photoshop desktop was unavailable for the application-level opening test. The embedded source objects intentionally use a reduced resolution to keep public downloads manageable. The two separately supplied source JPEGs retain the working originals’ pixel dimensions.

`render.py` recreates the responsive web and print exports with Pillow and NumPy. Run `python render.py` in an environment containing those dependencies. `build_psd.py` recreates the editable PSD files with psd-tools 1.27.0, Pillow, NumPy and SciPy. Run `python build_psd.py` after rendering the rasters. Both scripts locate the input files next to themselves. The flat export recipe interpolates between tonal anchors linearly. The native Curves layers interpolate between the same controls using the editor's curves engine, so small tonal differences are expected. WebP compression depends on the encoder version. `export-specifications.csv` records hashes of the distributed files.

## Output and proofing

| Placement | Prepared file | Layout decision |
| --- | --- | --- |
| Campaign hero | `../assets/campus-wide.jpg`, `campus-wide.webp`, `campus-800.webp` | 16:9 composition retains the tower and entry. Serve the 800 px file when its actual display width is sufficient. |
| Portrait social module | `../assets/campus-tall.webp`, `studio-tall.webp` | Separate 4:5 crops maintain the entrance or the subject's face, hand and brayer. |
| Email header | `../assets/campus-email.jpg` | 1,200 × 480 px output provides a 2× image for a 600 × 240 CSS-pixel surface. Preserve live text outside the picture. |
| Campus print placement | `../assets/campus-print.jpg` | 3,150 × 2,310 px. At 300 ppi the maximum placed size is 10.5 × 7.7 inches. Allow both trim and bleed when checking effective resolution. |
| Studio print placement | `../assets/studio-print.jpg` | 1,536 × 1,024 px. At 300 ppi place no larger than 5.12 × 3.41 inches. Crop tighter only after recalculating effective ppi. |

The JPEG print assets carry sRGB profiles. Convert at final production using the press, paper and output intent agreed with the printer. For a physical proof, inspect the entrance shadows, mortar detail, paper highlights and the separation between the face and navy shirt at final trim size. Check the folds, placement and image credits on a full-size folded proof. Keep the layered PSD or source image for future color revisions.

### Generation brief for the illustrative scene

An anonymous adult printmaker in profile at a Midwest liberal arts studio worktable, rolling ink over a linocut. Place the subject right of center, with the face and hands in the same plane. Use natural window light and retain the physical context of a drying rack, marked tabletop, scrap paper, muted navy work shirt and small rust-orange detail. Use a horizontal 3:2 composition that can also accommodate a 4:5 crop. Preserve natural skin texture. Omit text, graphics and logos. The scene and person are fictional.
