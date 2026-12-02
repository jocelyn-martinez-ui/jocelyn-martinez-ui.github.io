# Borrowed hours. Media and experiment plan

BRUME is an unmanufactured lighting concept. A useful action is inspecting a finish or saving its study. No campaign has been bought. No analytics service or contact list is connected.

## Placement matrix

| Slot | Proposed audience and stage | Creative job | Opening destination | Status |
| --- | --- | --- | --- | --- |
| 300 × 250 | Contextual architecture or design readers, discovery | Recognize a table light from Plum’s silhouette. A/C isolates the photograph versus a drawn optical section. | Plum, evening | JPG A/B/C, GIF and HTML5 A/B |
| 728 × 90 | Readers considering materials in editorial desktop inventory | See the whole Amber lamp beside a detail of its ribs and enter the comparison. | Amber, afternoon | JPG, GIF and HTML5 A/B |
| 320 × 50 | Assumed returning comparison visitors on mobile | Identify Ivory and return to the comparison. The material window changes once. | Ivory, morning | JPG, GIF and HTML5 A |
| 300 × 600 | Contextual interiors readers, discovery | Connect the morning window with the complete Ivory form. | Ivory, morning | JPG, GIF and HTML5 A/B |
| 336 × 280 | Material-interested readers, consideration | Follow the amber shadow and inspect the finish. | Amber, afternoon | JPG A |
| 160 × 600 | Lighting and interiors readers, discovery | Read the short evening headline and retain the Plum silhouette. | Plum, evening | JPG A |
| 970 × 250 | Return visitors, comparison | See the three finishes, then enter at Ivory. | Ivory, morning | JPG A |

The audiences are planning assumptions. Media inventory, eligibility, consented remarketing audiences, frequency limits and data access require confirmation before a real buy. Do not interpret differences between differently sized placements as creative lift.

## Controlled experiments

| ID and status | Fixed conditions | Single change | Proposed primary outcome | Interpretation guardrail |
| --- | --- | --- | --- | --- |
| H01, artwork ready | Randomize people within a single placement, audience, device class, media format and flight. Keep picture, finish, CTA and landing state fixed. Start with the two 300 × 250 JPGs. | A “Borrowed hours.” vs B “Three finishes.” | Sessions with a first finish change / eligible landing sessions | Compare CTR and finish-interacting sessions per impression. A higher rate among visitors can coexist with fewer visits. |
| I01, artwork ready | 300 × 250 JPG A vs C, same booking and targeting. Type, surrounding register, product descriptor, CTA and destination match. | Full product photo vs original drawn optical section in the same image window | CTR | Check unaided category recognition in the brief usability session and finish changes per landing. Abstraction may prompt more clicks while making the product harder to identify. |
| C01, proposed only | 728 × 90 A still, same image, dimensions, headline and audience | “Compare finishes” vs “View the lamp” in a fixed-width button of identical color and position | Sessions with a first finish change / eligible landing sessions | Obtain a new proof and copy-fit check before trafficking. Both labels must reach the same comparison. |
| R01, proposed only | Randomize within consenting return visitors with a previously selected Ivory finish. Same 320 × 50 still, same destination and CTA. | Neutral product line “Ivory glass table light” vs returning-visitor line “Revisit Ivory glass” | Sessions with a study save / eligible landing sessions | Test audience-specific wording inside one cohort. Compare new and returning audiences descriptively only. |

Run H01 and I01 separately or use a prespecified three-arm design with multiplicity control. Do not run two overlapping A/control comparisons as independent experiments. Assign a visitor consistently within a test if the buying platform supports it, and exclude overlap with concurrent BRUME tests. Set a primary measure, minimum meaningful difference and sample-size plan using a real baseline before launch. Use one agreed analysis date, inspect sample imbalance, and retain inconclusive outcomes. Never use this plan to infer a sale or return on spend.

## Attribution and proposed reporting

Source = display, medium = paid_display, campaign = borrowed_hours. New delivery files use utm_content = placement_variant_format, e.g. 300x250_a_jpg and 320x50_a_html5. The campaign route still accepts historical values such as 300x250_a. The media-format suffix distinguishes static and animated executions while A/B comparisons use the same format. The trafficking sheet gives the complete URL for every file. Raster formats need the URL entered by the buyer. In HTML5, the trafficker can override clickTag.

Ad-server counts supply impressions and clicks. Landing sessions must record campaign fields at arrival and count the first qualifying event once per eligible session. The existing page dispatches brume:study DOM events for finish_change, light_change and study_save. An onscreen choice or a reload by itself does not establish a new campaign session. Existing event dispatch is local. Connecting a consented measurement service, defining session and bot filters, and validating ad-platform to site attribution are open tasks.

- CTR = ad clicks / impressions.
- Arrival rate = eligible attributable landing sessions / ad clicks, with ad-blocking, consent, redirects and repeat visits documented.
- Finish engagement = unique sessions with a finish_change / eligible landing sessions.
- Study-save rate = unique sessions with a study_save / eligible landing sessions. This is a design-interest proxy.
- Finish-interacting sessions per impression = unique sessions with a finish_change / impressions.
- Break down by test, arm, media, booked placement and cohort. Use the same reporting window for numerator and denominator. Do not combine view-through and click-through attribution.

Import test-dashboard.csv into a spreadsheet. Enter measured counts only after a real campaign and retain the raw reports separately. Blank cells and formulas remain blank until there is a usable denominator.

## Platform handoff

| Booking | Applicable specification | Local preflight | Open release gate |
| --- | --- | --- | --- |
| Google Ads uploaded image and GIF display | All seven dimensions are listed. JPG, PNG and GIF have a 150 KB ceiling. Animated GIF must run slower than 5 fps and stop within 30 seconds. | Compare the byte column in delivery.csv with 150,000; inspect the encoded frame delays. The GIF masters use one playthrough, with a shortest frame of 250 ms. | A buyer selects eligible inventory, confirms destination and submits the chosen asset for review. |
| Campaign Manager 360 / Display & Video 360 HTML5 | Standard ZIP with primary HTML, size metadata, legible global clickTag and a new-tab exit; check publisher limits. DV360 specifies up to 100 creative files and 5 MB total served downloads. | Each ZIP includes index.html and two local JPGs. Native keyboard activation, a reduced-motion still, no audio or trackers, and one 2.2 s visual transition. The standalone HTML in html5/ is the website proof; traffic the ZIP. | Actual ad-server import, click-tag detection and publisher sign-off remain unverified. The paid Google Ads account has its own HTML5 eligibility and rules. |

Sources checked December 1, 2026. [Google Ads uploaded display specifications](https://support.google.com/google-ads/answer/1722096?hl=en) · [Campaign Manager 360 HTML5 asset preparation](https://support.google.com/campaignmanager/answer/3145300?hl=en) · [Display & Video 360 HTML5 guidelines](https://support.google.com/displayvideo/answer/10261241?hl=en).
