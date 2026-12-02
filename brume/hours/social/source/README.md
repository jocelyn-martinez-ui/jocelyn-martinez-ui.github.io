# Borrowed hours · social artwork

Open the SVG masters inside **brume-hours-social-editable.zip** to adjust text, color, clock marks, rules or individual photographic layers. Fonts and image crops are embedded for browser proofing. A vector editor can use locally installed DM Sans, Barlow Condensed ExtraBold, IBM Plex Mono and Newsreader Italic to edit text. The site’s webfonts and source photographs remain in the existing BRUME repository.

The export directory includes two 1080 × 1350 feed posters, two 1080 × 1080 square ads, two 1080 × 1920 Stories, two 1200 × 628 landscape ads and a sequential five-slide 1080 × 1350 carousel. The placement sheet pairs each file with its caption, image description and tagged destination. Social platforms attach click-throughs during placement. For Stories, attach the native link sticker beside the printed call to action.

The organic carousel uses one profile URL across all five cards. Its closing image holds the three registered product photographs at 20:15. The signed bands place the break high for Ivory, in the middle for Amber and low for Plum. Their SVG paths come from `hours/anatomy/identity/`. Captions, descriptions and the Instagram destination are in [`placements.csv`](../placements.csv). The 1080 × 1350 source uses a 4:5 frame within Instagram’s documented range at 1080 px. [Instagram photo resolution](https://my.workplace.com/help/instagram/1631821640426723)

The 12-second silent film is 1080 × 1920, H.264, 24 fps, yuv420p and web-optimized. The review film uses fixed matched photographs, a 21-strip transition and an evening comparison hold. Its [current motion source](../../anatomy/motion/source/render.py) also generates the poster. Four editable overlays in the static ZIP document the earlier room-film edit.

## Rebuild

From a checkout with Python, Pillow, NumPy, fontTools with WOFF2 decoding, Playwright, Chromium and FFmpeg installed:

```sh
python brume/hours/social/source/build.py --film
```

To point the script at a specific Chromium executable, set BRUME_CHROME. Omit the film flag to regenerate only the static JPGs, editable archive and placement CSV. Full-size photography, fonts and destination settings are resolved from the checkout. The generated film has no audio track. A transcript appears beside the video in the social gallery.
