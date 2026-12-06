# Room to Learn donor correspondence

Ten retrospective, AI-assisted portfolio specimens for Jocelyn Martinez’s Hope College case study. Open index.html for the gallery or a file in previews for a single message. Each displayed recipient is fictional. Credited photographic JPEG crops sit alongside the original PNG/SVG artwork in assets. Layout, reading order and image treatment are set in source/editorial.py.

## Edit and hand off

1. Use send-sheet.csv to choose the message, audience, subject and preheader.
2. Give the matching templates/ HTML and TXT to the email producer. Browser previews substitute a fictional profile and local consent controls. The templates/ sources contain Klaviyo merge tags, full public asset URLs and UTM-tagged links to the demonstration microsite.
3. The parallel mailchimp/ directory contains the ten Mailchimp HTML and text pairs. Set the audience FNAME default to “friend.” Choose the matching platform in the gallery or use the paths in the send sheet. For Klaviyo, import the templates/ HTML as a coded template. Set the subject and preheader from the sheet and use the TXT as the plain-text alternative. Keep the recipient list restricted to controlled fictional fixtures for this portfolio campaign. A live account supplies the sender address and preference destinations.
4. Inspect rendered results for a named profile and an empty first name. Apply consent, current gift status, deduplication, frequency and audience exclusions before enabling any production use. See handoff.html and qa.csv for test coverage.

The download opens offline with its local artwork. The cross-channel campaign links in downloaded previews point to the published demonstration and require a connection. Local browser security can limit automatic iframe sizing for files opened directly. Opening individual previews or serving the folder locally gives the full reading experience.

## Source

The manifest describes all ten messages. Reusable row fragments in modules/ can be inserted in the main table. Each fragment is a complete table row with inline styles. Text and student-story facts are edited in source/messages.json.

From the repository’s email-studio directory, use Python 3 to run source/build.py, then source/gallery.py, then source/package.py. source/make_art.py optionally regenerates the PNGs from the illustrated artwork with Inkscape and Pillow. The JSON, CSS, HTML, SVG, JavaScript and plain text remain directly editable. No build is required for the published static site.

## Editorial notes

The scholarship story cites Hope’s exhibition record. The museum program and the scholarship fund are described independently. The Giving Day progress example and monthly arithmetic are illustrative. The archive includes the eight recovered vector artwork masters, their PNG exports and the photographic crops and archival postcard detail. The launch pairs a live serif headline with a portrait crop of Dimnent Memorial Chapel. The alumni digest pairs Graves Hall with a 1909 PCK Series postcard from Calvin University’s Conrad and Dee Bult Postcard Collection. The thank-you uses Van Vleck Hall, and the reminder isolates the stonework at Graves. The modern campus photographs by MSwierenga retain their CC BY-SA 4.0 license. The three botanical crops reproduce Anna Atkins’s Ferns. Specimen of Cyanotype, 1840s, National Gallery of Art, 2007.15.1. https://www.nga.gov/artworks/136477-ferns-specimen-cyanotype. The student story uses the wide fern detail as its accompanying collection study. The gallery links the individual sources.

Klaviyo personalization reference  
https://help.klaviyo.com/hc/en-us/articles/4408802648731

Hope College annual giving  
https://hope.edu/give/annual-giving.html

Kruizenga student-curated exhibit record  
https://calendar.hope.edu/event/telling-their-stories-student-curated-exhibitions


## Presentation evidence

The three excerpts in proofs/correspondence-spread.webp and the detail in proofs/alumni-mobile.webp are screenshots of the actual HTML. Chromium rendered every revised message at 320, 375, 600 and 768 CSS pixels. See proofs/browser-checks.csv for measured widths, decoded images and live links. qa.csv records source, consent and tracking checks. Native inbox, dark-mode and sender-account tests remain pending.

To reproduce the proofs on a Linux display with system GTK 3, WebKitGTK 4.1 and PyGObject installed, run `GDK_SCALE=2 /usr/bin/python3 source/capture_webkit.py /tmp/mail-proofs`. Then run `python source/render_layout_proof.py /tmp/mail-proofs` with Pillow installed. source/render_proofs.py provides a separate Chromium workflow using Playwright.

The Giving Day invitation uses a cropped, ink-toned detail of *Hope College Campus, Circa 1875* (H88-PH5910-003), Hope College Library, Archives and Special Collections. The image was reproduced on page 31 of the August 2011 issue of *News from Hope College*. The doorway vector remains available as an alternate. The linked JPEG is sized to 1,200 × 480 pixels for a 600-pixel-wide email.

https://digitalcommons.hope.edu/envisioning_hope_college/5/
https://magazine.hope.edu/wp-content/uploads/2016/11/2011-NfHC-Aug.pdf#page=23

The monthly invitation pairs a live headline with the full-height campus walk from the photographic plate facing the title page of *The Milestone* (1926). Hope College’s junior class published the volume. The scan comes from the Allen County Public Library Genealogy Center via Internet Archive. The 456 × 684 px JPEG crops the page margins and tones the halftone print in navy and warm paper. It displays at up to 190 px wide in the email.

https://archive.org/details/milestone1926hope/page/n5/mode/1up
https://digitalcommons.hope.edu/milestone/11/
