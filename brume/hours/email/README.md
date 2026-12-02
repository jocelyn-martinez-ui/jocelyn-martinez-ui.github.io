# Borrowed Hours studio letters

The [gallery](index.html) pairs the responsive letters with desktop and mobile proofs. Each link opens the working comparison on this branch. The [proof workbench](../anatomy/lifecycle/) also opens the exported delivery HTML, where the ESP fields stay visible for inspection.

| Letter | Subject and preheader | Proposed audience | Proposed measure |
| --- | --- | --- | --- |
| Launch | **Plum, just after dusk**<br>Find the light beneath the rim at 20:15, then change the hour. | Consented campaign subscribers receiving the launch. | Unique recipients clicking through per delivered letter. |
| Product discovery | **Follow one rib of Amber glass**<br>A close-up of the glass and the light it casts at 16:40. | Consented readers who visited the launch study and have yet to save a finish. | Share of referred sessions in which the reader changes the hour. |
| Return visit | **Compare three finishes at 20:15**<br>See Ivory, Amber and Plum in the same evening light, then save your favorite. | Returning, consented finish viewers with no saved study. This existing third letter serves the re-engagement role. | Share of referred sessions with a study download, counted once per session. |

These are proposed audience rules and measures for a fictional product. A sender would need consent records, event collection and a suppression rule for unsubscribed recipients and previous savers before activating the sequence. The portfolio has no active audience journey or measured campaign results.

## Edit and export

`build.py` holds the copy and shared masthead, caption, image, action, finish-note and footer modules. The send HTML and plain text share the same subject, preheader and tagged destinations. The return letter uses the canonical [Ivory](../anatomy/identity/ivory.svg), [Amber](../anatomy/identity/amber.svg) and [Plum](../anatomy/identity/plum.svg) registers and the three evening photographs from the campaign’s existing image set. Names and material descriptions stay live when images are disabled. In a checkout with Python 3 and Pillow, rebuild all three pairs from the repository root.

```sh
python3 brume/hours/email/build.py
```

## Mailchimp handoff

1. Select a subscribed, consented audience with an approved From name, sending domain, permission reminder and physical mailing address. In an account with custom-code access, choose **Code Your Own → Paste in code** and paste one file from `delivery/`. Use the matching TXT version for the plain-text alternative. [Mailchimp’s custom HTML guide](https://mailchimp.com/help/paste-in-html-to-create-an-email/)
2. Set the corresponding subject. The hidden preheader is already in the HTML. If the campaign builder also inserts preview text, verify the inbox snippet contains it once. Check `*|LIST:DESCRIPTION|*`, `*|LIST:ADDRESSLINE|*`, `*|UPDATE_PROFILE|*` and `*|UNSUB|*` in live merge-tag preview with an authorized test contact. Preserve the unsubscribe link in both formats. [Footer fields](https://mailchimp.com/help/about-campaign-footers/) · [Merge-tag troubleshooting](https://mailchimp.com/help/troubleshooting-merge-tags/)
3. The delivery files use absolute HTTPS URLs on the portfolio’s GitHub Pages host. After this branch is deployed or assigned a staging host, load the actual six image URLs from that destination. Confirm each CTA preserves `utm_source=studio_letter`, `utm_medium=email`, `utm_campaign=borrowed_hours`, its message-specific `utm_content`, finish, hour and `#compare`. The workbench maps images to this branch for review.
4. With an authorized seed audience, check desktop and mobile Gmail, classic and new Outlook, and Apple Mail on macOS and iOS. Inspect light/dark rendering, blocked images, line wraps, button hits and the plain-text alternative. Verify preferences and unsubscribe using only a designated test contact, then check suppression in the sender’s audience. [Unsubscribe merge tag](https://mailchimp.com/help/the-unsubscribe-merge-tag/)

The [verification record](../anatomy/lifecycle/verification.md) lists completed browser checks and outstanding inbox and sender checks. No email was sent.
