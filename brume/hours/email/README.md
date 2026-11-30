# Borrowed Hours studio letters

Three editable marketing emails for the BRUME glass table light. Open `index.html` for paired 640 px and 390 px proofs, inbox copy, and individual HTML downloads. Each direct web proof uses relative links so it can be reviewed in a branch checkout. The send templates in `delivery/` use absolute GitHub Pages image and campaign URLs.

| Letter | Subject | Entry state | Suggested measure |
| --- | --- | --- | --- |
| Launch | Meet the lamp that keeps the last light | Plum at 20:15 | Unique readers opening the campaign comparison per delivered letter |
| Discovery | What a rib does to light | Amber at 16:40 | Users changing the light setting after a discovery click |
| Conversion | Which hour belongs in your room? | The clicked finish at its signature hour | PNG studies saved per unique landing visitor from the letter |

## Editing and handoff

`build.py` is the editable source for all three table-based layouts, preheaders and plain-text versions. Its reusable modules include the masthead, caption strip, image plate, heading, action button, finish row and footer. Change the relevant composition or copy, then run `python3 brume/hours/email/build.py` from the repository root. JPEGs in `assets/` are derived from the BRUME lighting project's own scene plates. Full-width photography uses 1152 px source art. Detail and finish images use 2× source art.

Import one delivery HTML into an ESP, use its matching TXT alternative, and set the subject and preheader shown in the gallery. The footer uses Mailchimp's subscribed-audience address, account-preference and unsubscribe merge tags. An ESP preview with a populated audience record resolves these before sending. The browser proofs replace mailing-list controls with a working link back to the portfolio series. See [Mailchimp's merge-tag reference](https://mailchimp.com/help/all-the-merge-tags-cheat-sheet/).

## Verification

The responsive HTML uses a 640 px Outlook conditional wrapper, system fonts, live copy, descriptive image alternatives, inline styling and fluid tables. The browser proof images were rendered from each letter at 640 and 390 CSS pixels. Each letter also passed a 320 px overflow check. Primary campaign links measured at least 44 px high in all three viewport widths. With the JPEGs blocked, headings, descriptive copy and all destination links remained visible. All three delivery versions carry source, medium, campaign, message and finish in the destination URL. All five email click paths opened the matching finish and room-light controls. Each conversion link produced a valid 1080 × 1350 PNG from the campaign page. The gallery was checked at 320, 390, 640, 1024 and 1440 px. These are browser proofs. Outlook, Gmail, Apple Mail and ESP delivery testing require a connected sender or seed inbox.
