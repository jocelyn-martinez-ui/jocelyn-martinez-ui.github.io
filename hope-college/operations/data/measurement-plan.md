# Room to Learn measurement plan

**Status.** Retrospective portfolio specification with synthetic reporting fixtures. The microsite emits five browser-local DOM CustomEvents on the document. It has no analytics destination. Interactions never update the reporting fixtures.

## Event contract

All five events carry `demo: true`. Event names are case-sensitive. Gift amounts represent USD units, with up to two decimals.

| Event | Firing condition | Additional parameters | Counting rule and use |
|---|---|---|---|
| `demo_gift_start` | First interaction with the gift form, or its first submission with defaults | `fund`, `frequency` | Once per form attempt. Count distinct sessions with a start for the form funnel. |
| `demo_designation_select` | The fund selector changes | `fund` | Count changes to understand exploration. The first prefilled option alone is not a change. |
| `demo_gift_complete` | The reader confirms a valid, reviewed demo gift | `amount`, `currency`, `fund`, `frequency` | Mark as the primary key event in a dedicated demo property if a future test integration is authorized. The live demo consumes the pending preview on confirmation. |
| `demo_newsletter_signup` | The fictional signup is submitted with its explicit opt-in | `preference`, `consent` | Secondary key event for a future test. The sample address and names are excluded from the event. |
| `demo_story_open` | A story disclosure opens | `story` | May repeat if reopened. Count unique sessions with a story open when comparing reach. |

For a proposed QA property, allow-list `fund` as scholarships, academic or community, `frequency` as once or monthly, `currency` as USD, and `story` as museum or watershed. Register categorical parameters as event-scoped custom dimensions where analysis requires them. Keep amount numeric. Restrict the preference dimension to the fixed options on the form. A future transaction pipeline needs its own stable transaction key and idempotent processing; the local preview contains no actual transaction. Interactive reports use synthetic fixture IDs for reproducibility.

## UTM dictionary

Use lowercase ASCII values and underscores. Set tags only on the incoming channel link. Keep internal navigation clean so the original acquisition context survives a trip from a story to the form. Place the query string before a page fragment.

| Placement | Source | Medium | Campaign | Content example |
|---|---|---|---|---|
| Donor email | philanthropy_email | email | room_to_learn | launch_primary |
| Launch test | philanthropy_email | email | room_to_learn | launch_a_primary, launch_b_primary |
| Instagram / LinkedIn / Facebook | instagram, linkedin, facebook | organic_social | room_to_learn | scholarship_carousel_01 |
| Display placement | campus_display | display | room_to_learn | givingday_300x250 |
| Donor postcard | alumni_postcard | qr | room_to_learn | scholarship_reverse |
| Alumni invitation | alumni_invitation | qr | room_to_learn | event_back |

Example landing path:

`/hope-college/giving/?utm_source=philanthropy_email&utm_medium=email&utm_campaign=room_to_learn&utm_content=launch_primary#give`

Direct or untagged sessions use the unassigned bucket. In this demonstration a gift receives credit only for the last tagged arrival in its converting session. Email retries, forwarded links, separate sessions and platform click filtering can make website sessions differ from email clickers. The website does not record spend, view-through exposure, multichannel influence or acquisition cost.

## Scope and validation

1. Use the DOM event listener in a development console to inspect allowed keys on a test machine. Skip identity fields, free text and sensitive form data. The fixture files contain fictional IDs.
2. Open the form with defaults, change a fund, enter a valid amount, review, edit, then confirm. One pending gift consumes exactly one completion. Opening a confirmation view alone is insufficient. Invalid input must never complete a gift.
3. Open and close each story. Verify events only on open. Submit signup without ticking the example opt-in, then with the opt-in. Only the second attempt produces an event.
4. Isolate any future QA analytics stream from production and configure the available consent controls before attaching a receiver. No connector or analytics tag is active on this public portfolio demo.
5. Reconcile the sample donor export with gifts by sample donor ID. Count a recurring installment once in cash received. Never annualize it. All rates aggregate counts before division.

Reference documentation: [GA4 custom events](https://support.google.com/analytics/answer/12229021), [traffic-source dimensions](https://support.google.com/analytics/answer/11242870), [engaged sessions](https://support.google.com/analytics/answer/13391283), [PII guidance](https://support.google.com/analytics/answer/6366371).
