"""Write the flat archive's accessible HTML from the same paper/trim data as the PDF build."""
from html import escape
from pathlib import Path
from build import make, mechanism, SPECS
root=Path(__file__).resolve().parents[1]
items=make();mechanics=mechanism(items)
def panel_preview(offset, description):
    """Crop the live flat to one 150 × 214 mm face without a second artwork file."""
    return (f'<svg class="face-preview" viewBox="{offset} 0 150 214" role="img" '
            f'aria-label="{escape(description)}"><image href="artwork/journal-slip-sleeve.svg" '
            'x="-3" y="-3" width="328" height="220"/></svg>')

front = panel_preview(0, 'Front face of the sleeve with its PROOF masthead and folded vermilion linework.')
back = panel_preview(154, 'Back face of the sleeve showing the fold continuing across the unprinted stock.')
intro=f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#eeede7">
  <meta name="description" content="The A5 sleeve for PROOF Issue 01. Study the wrap at object scale, unfold the editable artwork and inspect the cut and score plate.">
  <meta property="og:title" content="The outer fold · PROOF print room">
  <meta property="og:image" content="https://jocelyn-martinez-ui.github.io/proof/edition/print/media/sleeve-still-life.webp">
  <title>The outer fold · PROOF print room | Jocelyn Martinez</title>
  <link rel="icon" href="../../../assets/jm-mark.svg"><link rel="stylesheet" href="print.css">
</head>
<body>
<a class="skip" href="#main">Skip to print work</a>
<header class="print-nav"><div class="shell"><a class="brand" href="../../" aria-label="PROOF case study">PROOF<span aria-hidden="true"></span></a><nav aria-label="Print room"><a href="#sleeve-art"><span class="nav-context">Sleeve&nbsp;</span>Artwork</a><a href="#flats"><span class="nav-context">Print&nbsp;</span>Files</a><a href="../../">Case study</a></nav></div></header>
<main id="main">
<section class="cover" id="sleeve" aria-labelledby="cover-title">
  <picture class="cover-image">
    <source media="(max-width:760px)" srcset="media/sleeve-detail.webp">
    <img fetchpriority="high" src="media/sleeve-still-life.webp" width="1672" height="941" alt="The cream PROOF journal emerging from its dark sleeve, with the orange drawing folding around the sleeve’s edge.">
  </picture>
  <div class="cover-inner"><div class="cover-type">
    <p class="eyebrow">Print room / A5 journal sleeve</p>
    <h1 id="cover-title">The outer <em>fold.</em></h1>
    <p class="lead">A folded sheet runs off the edge of the sleeve. Slide the journal free and the drawing picks up again on its cover.</p>
    <a class="cover-link" href="#sleeve-art">Unfold the artwork</a>
  </div></div>
</section>
<div class="shell cover-caption"><span>PROOF · Between Intention and Execution</span><a href="../../image-credits.html#sleeve">AI-assisted packaging mockup</a></div>
<div class="shell">
<section id="sleeve-art" class="inspection" aria-labelledby="inspection-title">
  <div class="inspection-copy">
    <p class="eyebrow">Packaging / Issue 01</p>
    <h2 id="inspection-title">Across <em>the spine.</em></h2>
    <p>The black face holds the tightest turn of the drawing. A strip of vermilion crosses the narrow spine and opens onto the bone reverse.</p>
    <dl class="dimensions">
      <div><dt>Front face</dt><dd>150 × 214 mm</dd></div><div><dt>Spine</dt><dd>4 mm</dd></div><div><dt>Unfolded</dt><dd>322 × 214 mm</dd></div>
    </dl>
    <div class="textlinks"><a href="artwork/journal-slip-sleeve.svg">Editable flat</a><a href="flats/journal-slip-sleeve.pdf">Print PDF</a><a href="guides/journal-slip-sleeve-tooling.pdf">Tooling PDF</a></div>
  </div>
  <fieldset class="proof-desk">
    <legend class="visually-hidden">Choose a view of the sleeve</legend>
    <input class="visually-hidden" id="face-front" type="radio" name="proof-view" aria-controls="front-proof">
    <input class="visually-hidden" id="face-back" type="radio" name="proof-view" aria-controls="back-proof">
    <input class="visually-hidden" id="face-flat" type="radio" name="proof-view" aria-controls="flat-proof" checked>
    <input class="visually-hidden" id="show-template" type="radio" name="proof-view" aria-controls="tooling-proof">
    <div class="picker"><label for="face-front">Front</label><label for="face-back">Back</label><label for="face-flat">Full flat</label><label for="show-template">Cut &amp; score</label></div>
    <div class="proof-views">
      <figure id="front-proof"><div class="light-table">{front}</div><figcaption>Front · The ruled planes change direction at the crease.</figcaption></figure>
      <figure id="back-proof"><div class="light-table">{back}</div><figcaption>Back · The printed fold crosses from ink onto bare stock.</figcaption></figure>
      <figure id="flat-proof"><div class="light-table"><img class="flat" src="artwork/journal-slip-sleeve.svg" width="328" height="220" loading="lazy" alt="Full sleeve artwork, with the two faces, narrow spines and glue lap laid flat."></div><figcaption>Full flat · Includes 3 mm of bleed beyond trim.</figcaption></figure>
      <figure id="tooling-proof"><div class="light-table"><div class="plate-stack"><img src="artwork/journal-slip-sleeve.svg" width="328" height="220" loading="lazy" alt=""><img src="artwork/journal-slip-sleeve-tooling.svg" width="328" height="220" alt="Magenta outer cut and four blue vertical score lines over the ink artwork."></div></div><figcaption>Cut in magenta, scores in blue · The 14 mm glue lap closes inside.</figcaption></figure>
    </div>
  </fieldset>
</section>
<section class="section" aria-labelledby="geometry"><p class="eyebrow">Studio identity / Vector construction</p><h2 id="geometry">Inside the <em>studio mark.</em></h2><p class="deck">The logotype and aperture share a circular starting point. The visual rules stay simple enough to reproduce in one ink on a letterhead or across a room on a sign.</p><div class="twocol"><figure><a class="artboard" href="artwork/wordmark-construction.svg"><img src="artwork/wordmark-construction.svg" loading="lazy" width="216" height="154" alt="Custom PROOF wordmark showing its circular O, cap-height grid and small-size study."></a><figcaption><h3 class="gallery-title">One cap height, two counters</h3><p>The paired O shapes establish the spacing. The P and R share their bowl while the diagonal leg gives the R its own silhouette.</p></figcaption></figure><figure><a class="artboard" href="artwork/aperture-construction.svg"><img src="artwork/aperture-construction.svg" loading="lazy" width="216" height="154" alt="Seven concentric arcs with a small offset orange segment beside the construction angles."></a><figcaption><h3 class="gallery-title">A measured offset</h3><p>Each of the seven breaks rotates a further 5.5 degrees. Only the short segment shifts, leaving a stable outline for larger formats.</p></figcaption></figure></div><div class="textlinks"><a href="guides/vector-standards.pdf">Vector standards PDF</a><a href="source/symbol-library.svg">Reusable shop symbols</a><a href="proof-print-room.zip" download>Illustrator reconstruction kit</a></div></section>
<section class="section" id="flats"><p class="eyebrow">Print archive</p><h2>Artwork at <em>trim size.</em></h2><p class="deck">Open a row to compare the flat artwork with its stock, finishing assumptions and editable source. The dimensions below describe trim or the bounding rectangle of a shaped net.</p><div class="files">'''
rows=[]
for slug in ['foldout-poster','services-brochure','business-card','letterhead','postcard-reverse','exhibition-invitation','presentation-folder','journal-slip-sleeve','belly-band','sticker-label-sheet','exhibition-sign']:
    faces=items[slug];f=faces[0];title,stock,method,test=SPECS[slug]
    sources=''.join(f'<li><a href="artwork/{face.slug}.svg">{"Editable SVG" if len(faces)==1 else ("Front or outside SVG" if i==0 else "Back or inside SVG")}</a></li>' for i,face in enumerate(faces))
    tools=f'<li><a href="guides/{slug}-tooling.pdf">Separate tooling PDF</a></li>' if slug in mechanics else ''
    original='<li><a href="../../marketing/print/postcard-a6.svg">Earlier RGB front</a></li>' if slug=='postcard-reverse' else ''
    rows.append(f'<details><summary>{escape(title)}<span class="measure">{f.w} × {f.h} mm</span></summary><div class="filepanel"><img src="artwork/{f.slug}.svg" width="{f.w+6}" height="{f.h+6}" loading="lazy" alt="{escape(title)} flat artwork preview"><div><p>{escape(method)}</p><p class="proposed">Proposed stock · {escape(stock)}. {escape(test)}</p><ul><li><a href="flats/{slug}.pdf">Artwork PDF</a></li>{sources}{tools}{original}</ul></div></div></details>')
end='''</div></section><section class="section proofs" aria-labelledby="quality"><h2 id="quality">What the files prove.</h2><p>Every new artwork PDF uses process CMYK vector shapes. The page boxes carry 3 mm of bleed on all four edges. The text uses embedded font subsets. Seven separate finishing PDFs carry named spot separations for cutting, scoring, kiss cutting or the optional blind finish.</p><p>The screen artwork renders bone as the stock colour. In the process PDFs the same area has zero ink. Stock, grain, caliper, adhesives and finishing remain proposed. A press profile, contract proof and physical samples belong to the supplier review.</p><p>The existing postcard front and A5 advertisement remain available as earlier RGB campaign samples. The separate A6 reverse gives the postcard a writable message and address field.</p><div class="textlinks"><a href="guides/preflight.csv">Per-page preflight</a><a href="guides/finishing-matrix.csv">Finishing matrix</a><a href="README.md">Handoff notes</a><a href="../../marketing/print/advert-a5.svg">Earlier A5 advert</a></div></section></div></main><footer class="shell"><a href="../../">Return to the PROOF case study</a><a href="proof-print-room.zip" download>Download the print kit</a></footer></body></html>'''
(root/'index.html').write_text(intro+'\n'.join(rows)+end)
