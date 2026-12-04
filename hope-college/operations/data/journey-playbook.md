# Room to Learn donor journey playbook

**Status.** Independent retrospective portfolio simulation. Profiles, gifts and event IDs are invented. Every simulated marketing checkpoint has a consent gate. The browser holds state during one run and performs no email delivery or CRM writes.

| Trigger | Entry conditions | First checkpoint | Second checkpoint and exit |
|---|---|---|---|
| New subscriber welcome | Confirmed subscription today and zero lifetime gifts | Immediately offer reading preferences and a fund introduction | Day +3, send the chosen topic. Exit on a first gift. |
| First-time donor stewardship | Settled first lifetime gift | Day +7, explain the chosen fund | Day +21, offer topic preferences. Exit if another gift or recurring enrollment supersedes it. The appreciation workflow owns the immediate thank-you. |
| Giving Day reminders | Sample Giving Day calendar opens for a subscribed prospect or past supporter | Week 3 Thursday, 10 a.m., tailor the invitation to role and interest | Week 4 Thursday, 4 p.m., issue the last reminder if still eligible. A gift during the sequence closes the appeal. |
| Post-donation appreciation | One settled gift event with a unique ID | Immediately choose first-time, returning or monthly appreciation copy | Day +14, offer a fund note to eligible returning donors. First-time stewardship owns the follow-up for new donors. Exit if a newer gift supersedes this one. |
| Lapsed donor re-engagement | At least one prior gift, latest at least 365 days ago, no active monthly plan | Morning of entry, send a reading note | Day +10, invite a return. Exit on a gift or a new monthly plan. |
| Alumni event follow-up | Attended the completed event; permission independently verified | Day +1, send the promised reading list | Day +9, send an interest-specific note only if the first link was clicked. An RSVP alone does not qualify. |
| Recurring invitation | At least two gifts in the past year, last gift 30–364 days ago, no recurring plan | Morning of entry, explain an optional monthly amount | Day +14, answer a frequency question only after a link click. Exit on new support. |

## Decision order

The simulator checks the event conditions, reserves one workflow entry per profile/workflow/event ID, then checks each message at its due time. All above communications are optional marketing. Formal gift receipts require a separate transactional system and sit outside this model.

Before each message, check email consent and deliverability. For asks, check fundraising preferences, an active recurring commitment and the 14-day ask pause following a gift. Re-evaluate any event or click condition, then the contact cap. The cap allows up to two ordinary marketing contacts in the previous rolling seven days. A missed checkpoint expires. A courtesy acknowledgment has higher priority and counts toward subsequent frequency checks.

Following the first checkpoint, a scenario can simulate a gift, start a recurring commitment, click a link, withdraw consent or mark a hard bounce. An undelivered first touch cannot produce a click. Estimated sends are eligibility decisions only. All schedule clocks use Eastern time.

## Acceptance cases

- June, Giving Day, new gift after first checkpoint: the announcement is eligible; the reminder is suppressed and the new gift belongs with appreciation.
- June, Giving Day, updates only: both appeals are suppressed. Monthly supporters are also suppressed from general appeals.
- Avery’s first gift, replayed: a single workflow enrolls. Post-donation appreciation owns the initial message; first-time stewardship owns later follow-up.
- Marin, event follow-up, no click: recap only. Simulate clicking the first reading link to open the second checkpoint.
- Ellis, recurring invitation, new monthly plan: first invitation only. The second ask is suppressed.
- Morgan, new subscriber, withdrawn consent after first checkpoint: the second message is suppressed. Initial unchecked consent suppresses both.
- June, two recent contacts: the announcement is held; the contact history ages out of the rolling cap before the reminder.

## Data handoff

Fictional CRM attributes needed here are giving count and recency, settled gift ID, recurring status, form of consent, deliverability, contact dates, interests, relationship, event attendance and link interaction. The eight audience definitions are in [the segment matrix](segment-matrix.csv). The source in [journey-rules.js](../journey-rules.js) runs these conditions. Each simulation uses a fresh ledger.
