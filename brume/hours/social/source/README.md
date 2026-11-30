# Borrowed hours · social artwork

Open the SVG masters inside **brume-hours-social-editable.zip** to adjust text, color, clock marks, rules or individual photographic layers. Fonts and image crops are embedded for browser proofing. A vector editor can use locally installed DM Sans, Barlow Condensed ExtraBold, IBM Plex Mono and Newsreader Italic to edit text. The site’s webfonts and source photographs remain in the existing BRUME repository.

The export directory includes two 1080 × 1350 feed posters, two 1080 × 1080 square ads, two 1080 × 1920 Stories, two 1200 × 628 landscape ads and a sequential five-slide 1080 × 1350 carousel. The placement sheet pairs each file with its caption, image description and tagged destination. Social platforms attach click-throughs during placement. For Stories, attach the native link sticker beside the printed call to action.

The 12-second silent film is 1080 × 1920, H.264, 24 fps, yuv420p and web-optimized. The archive contains four editable film overlays. Its source script controls the gentle push toward each lamp, the traveling splice between observations and the final comparison hold.

## Rebuild

From a checkout with Python, Pillow, Playwright, Chromium and FFmpeg installed:

```sh
python brume/hours/social/source/build.py --film
```

To point the script at a specific Chromium executable, set BRUME_CHROME. Omit the film flag to regenerate only the static JPGs, editable archive and placement CSV. Full-size photography, fonts and destination settings are resolved from the checkout. The generated film has no audio track. A transcript appears beside the video in the social gallery.
