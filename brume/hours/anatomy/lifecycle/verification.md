# Studio letter verification

The portfolio review used the actual three email templates in a desktop browser. The [workbench](index.html) can reproduce four viewport widths, two appearances and the image-blocking check. Choose **Delivery HTML** to inspect the Mailchimp markup. Its photographs resolve to the local branch, while campaign and mailing-list links retain their exported values. The [standalone letters](../../email/) have active campaign links. Each of the six gallery WebPs came from a single complete browser exposure at the stated width. [Desktop and mobile proofs](../../email/index.html) · [390 px dark, images-blocked delivery capture](conversion-dark-blocked.webp).

| Check | Evidence |
| --- | --- |
| Responsive layout | All three delivery letters were inspected at 320, 390, 640 and 768 CSS px, with images visible and blocked in both light and dark appearances. The [48 measured layouts](browser-matrix.csv) record viewport and letter bounds, image loading, action heights and stacking. The letter fitted the 320, 390 and 640 px widths and centered at 640 px in the 768 px viewport. The document stayed within each viewport. |
| Hierarchy and actions | Launch and discovery each kept a 48 px-high primary target. Each of the three named return links measured 45 px. Below 540 px the finish notes stacked in Ivory, Amber, Plum order and the fixed-hour photographs stayed together above them. |
| Dark and blocked images | The paper panel changed from `#f5f4ee` to `#2a282d`. The browser reported the expected loaded image count of one, two or three per letter, and zero loaded images with blocking enabled. Subjects, product names, material notes and campaign actions remained live text. [Open the 390 px return-letter condition](index.html?letter=conversion&width=390&theme=dark&images=off&view=delivery). |
| Fall-back typography | The source declares Arial / Helvetica / sans-serif, Georgia / Times New Roman / serif and Courier New / Courier / monospace. No external font request is needed to read an email. Exact native glyph substitution remains client-dependent. |
| Source checks | Each HTML document declares its language and an article label and uses presentation tables. All six image references have descriptive `alt` text. The three TXT alternatives include the same five campaign links and footer tokens as their matching delivery HTML. |

## Five observed landing states

Each link below was clicked in its standalone letter. At the comparison page the browser showed the selected finish and hour, retained `#compare` and carried the source `studio_letter`, medium `email` and campaign `borrowed_hours`.

| Letter and link | Selected landing state | `utm_content` |
| --- | --- | --- |
| Launch — See Plum at 20:15 | Plum · Evening, 20:15 | `launch_plum` |
| Discovery — Study Amber at 16:40 | Amber · Afternoon, 16:40 | `discovery_amber` |
| Return — Compare Ivory | Ivory · Evening, 20:15 | `conversion_ivory` |
| Return — Compare Amber | Amber · Evening, 20:15 | `conversion_amber` |
| Return — Compare Plum | Plum · Evening, 20:15 | `conversion_plum` |

The organic carousel’s profile link also opened Amber at 20:15 with `utm_source=instagram`, `utm_medium=organic_social`, `utm_campaign=borrowed_hours`, `utm_content=carousel_evening_comparison` and `#compare`. Both pointer activation and the Enter key reached the selected finish. The five cards share this one profile destination. [Carousel](../../social/index.html#carousel) · [Placement sheet](../../social/placements.csv)

## Inbox and release checks

Gmail, Outlook and Apple Mail seed renders, forced palette changes, sender-side clipping or link rewriting, live recipient-specific merge fields and unsubscribe suppression remain unverified. There was no connected sender, seed audience or authorized delivery. Before a send, verify the deployed image host and use the [ESP procedure](../../email/README.md) for a designated seed. Gmail documents its supported CSS separately. [Gmail CSS reference](https://developers.google.com/workspace/gmail/design/css)

For a manual edit, change a material sentence in `email/build.py`, rebuild and open the 320 px return letter with images blocked. Follow the corresponding finish link in the standalone letter and record the selected hour and finish. The original portfolio provided the three letters and AI-assisted photographs. The revised copy, registered image strips, editable layout changes and proof tooling were produced with AI assistance.
