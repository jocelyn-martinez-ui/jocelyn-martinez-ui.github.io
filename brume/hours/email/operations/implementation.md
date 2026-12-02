# BRUME — lifecycle marketing implementation

**Status:** executable local prototype plus real Klaviyo draft assets; no actual recipients or delivery. All reporting values are synthetic. Existing Mailchimp HTML/TXT are in [delivery](../delivery/). Use only an authorized test audience. Do not import the scenario CSV as real contacts.

## Audience and automation
One consented audience, marketing opt-in required. Record opt-in date, source, consent version, subscribed status, hard-bounce status, last visit, last return, saved-study date, assigned experiment arm. Suppress non-consent, unsubscribed, hard bounced and saved-study profiles before each send. Use one enrollment per campaign; enforce an idempotency key per profile/campaign/message. No re-enrollment unless a separately approved future campaign.

| Day | Gate | Message | Exit/skip |
| --- | --- | --- | --- |
| 0 | confirmed marketing opt-in | Launch | suppress if not eligible |
| 2 | qualifying visit since opt-in | Discovery | skip if no visit; suppress if saved |
| 5 | return visit since day 2 | Return visit | skip if no return; suppress if saved |
| Any | consent withdrawn, bounce, saved study | no further messages | global suppression/exit |

Delay timings are proposed, not optimized from performance. Test arms A and B are example assignments; production must randomize within each eligible test, persist the assignment and avoid overlap/confounding (use independent randomization or separate test periods). The local engine demonstrates message eligibility at discrete checkpoints and does not schedule/send.

## Data contract
Use server-side authenticated event collection in an approved deployment, not an exposed secret or public GitHub Pages API key. Link only consented, authenticated or appropriately pseudonymous profiles; never put email addresses in URL parameters. Retain first-party consent and honor withdrawal. Event timestamps UTC, campaign id borrowed_hours, deduplicated event_id and opaque profile_id. Existing brume:study DOM events are local only; bridge successful download to study_saved and comparison interaction to study_changed only after approval. Define qualifying visit and return as distinct consented sessions; event ingestion is not connected. For attribution, preserve source, medium, campaign, message/variant, and click timestamp. Credit one save per profile to last eligible email click within 7 days; no open-through attribution. No revenue or purchase claims for fictional product.

## Mailchimp setup (preferred existing exports)
1. Authenticate an authorized sender domain and verify plan access to custom-code email and automation features. Create a dedicated test audience with consented seed contacts only; no public test addresses. Set approved sender identity, reply-to, mailing address and permission reminder.
2. Import the three existing delivery HTML files into custom HTML templates and matching TXT. Preview merge tags and footer; follow the [original handoff](../README.md).
3. Configure tags or segments for subscribed, campaign enrolled, qualifying visit, return visit, saved study and suppression. Map approved event ingestion to the fields/tags; ensure duplicate events cannot cause duplicate messages.
4. Build a draft automation using the timing and gates above. Recheck consent/status and saved study immediately before each send. Keep paused until seed review. If conditional branching is unavailable on your plan, use manually reviewed segments for the seed exercise; do not represent that as live automation.
5. Create draft experiment variants using the protocol below. Maintain matching HTML/TXT and accessibility; preserve destination and attribution.
6. Test seed deliveries and record actual sender-side screenshots, status and timestamps. Never use sample dashboard numbers as genuine results.

## Klaviyo draft implementation — December 2, 2026

Created via connected Klaviyo account: six hosted images, five HTML/code templates with platform-specific footer tags and plain-text alternatives, three unsent seed-only campaigns (launch subject A/B, discovery CTA A/B, return visit), one empty double-opt-in list, and a draft list-triggered flow with three email actions and two delays (2 and 3 days). Flow creation returned draft status and an email marketing consent filter. The actual draft flow is linear; the browser simulation demonstrates additional behavioral gates that are not yet wired in Klaviyo. Custom visit/return/save events, dynamic segments, winner criteria, allocation, inbox proofs, sender authentication and live suppression checks remain pending. No contact details or private account identifiers are published here. No emails were sent. The dashboard remains synthetic.

## Experiment protocol
Launch subject A: Plum, just after dusk. B: A different light at 20:15. Same body/preheader/time. Discovery CTA A: Study Amber at 16:40. B: Explore the Amber finish. Same subject, placement, destination and time. Record variant in utm_content while retaining message identity, e.g. launch_plum_a and launch_plum_b; use equivalent distinct content tags for discovery. Assign 50/50 before sending; test one variable at a time. Primary unique click rate (unique clickers/delivered), secondary attributed save rate; bounce and unsubscribe guardrails. Opens diagnostic only. Predefine minimum detectable effect and sample size from a real baseline, run for the full seven-day attribution window, avoid peeking and report confidence intervals; if sample insufficient report inconclusive. Synthetic numbers do not imply a winner.

## Reporting
The [interactive dashboard](index.html#reporting) filters example per-message/arm aggregate counts and exports CSV. Delivered=sent-bounced; CTR=unique clicks/delivered; opens=unique opens/delivered; save rate=attributed unique saves/delivered; unsubscribe=unique unsubscribes/delivered; bounce=bounced/sent. Zero denominators are unavailable, not zero. Aggregate counts represent message-recipient opportunities; deduplicate across messages for journey-level person metrics. No revenue field because the goal is a study download. For a real report use ESP exports plus approved event data, record period, source and attribution rules, redact contact identifiers and separate seed data from real results.

## Release checklist
- [ ] Sender/domain authenticated and consented seed list approved.
- [ ] Import HTML/TXT; preview unsubscribe, address and preference merge fields; verify asset URLs and tracking.
- [ ] Render test messages in desktop/mobile Gmail, Outlook and Apple Mail in light/dark and with images blocked; capture actual screenshots with personal data redacted.
- [ ] Verify opt-in, wait steps, visit/return events, saved-study exit, bounce and unsubscribe suppression; avoid live audiences.
- [ ] Confirm experiment variants, primary metric and plan availability; keep draft until approval.
- [ ] Export actual seed report separately, label as seed/test data; verify attribution and suppression.
- [ ] Document platform screenshots only after real setup; don't invent evidence.

Existing verification: [browser rendering checks](../../anatomy/lifecycle/verification.md). See [local logic verification](verification.md).
