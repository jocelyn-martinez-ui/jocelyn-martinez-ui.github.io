# BRUME · Borrowed hours.

A self-initiated commercial lighting campaign for Jocelyn Martinez’s portfolio. Serve the portfolio root as a static site to resolve the shared brand fonts and image register.

## Work and production files

| Entry | Contents |
| --- | --- |
| [Portfolio case study](studio/) | Brief, direction selection, channel executions and proposed headline test |
| [Campaign destination](./) | Nine finish and light combinations, independent controls and PNG study-card export |
| [Direction studies](directions/) | Three editable campaign plates and seven linked research references |
| [Paid display](display/) | Seven native placements, A/B headline tests, layered SVGs, JPGs, GIFs, traffickable HTML5 ZIPs and delivery sheet |
| [Email series](email/) | Three responsive HTML letters, six mobile/desktop proofs, subject lines, preheaders, reusable source modules and ESP handoff |
| [Social and motion](social/) | Thirteen static placements, a 12-second vertical film, captions, placement URLs and editable sources |
| [Design system](design/) | Downloadable .fig with 29 editable artboards, CTA components, type styles and color variables |

## Links and measurement

A creative can land on `?finish=amber#compare`. The optional `light` parameter selects morning, afternoon or evening. With no light parameter each finish opens at its signature hour. User selections preserve incoming campaign parameters.

The comparison dispatches a `brume:study` DOM event for finish changes, hour changes, signature selections and successful creation of a download. The event detail contains the action, finish, light and available campaign attribution. A future media test can connect a consent-aware analytics listener and count the first finish change per landing session. The portfolio does not send those events to a service. The Figma design file and channel-specific sources can be opened independently.

## Verification

The website was exercised at 320, 390, 768, 1024 and 1440 CSS pixels. Browser checks covered finish and light deep links, keyboard access, the download flow, carousel controls and media playback. Display proofing included native dimensions, motion, reduced motion, click targets and per-unit package size. Email proofing included images on/off, primary link targets and three finish-specific downloads. The .fig was independently read back and representative frames rendered. An import in the hosted Figma editor and rendering in individual inbox clients remain unverified.
