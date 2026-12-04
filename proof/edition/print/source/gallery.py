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
<header class="print-nav"><div class="shell"><a class="brand" href="../../" aria-label="PROOF case study">PROOF<span aria-hidden="true"></span></a><nav aria-label="Print room"><a href="#sleeve-art">Sleeve</a><a href="#pleat-study">Pleat</a><a href="#flats"><span class="nav-context">Print&nbsp;</span>Files</a><a href="../../">Case study</a></nav></div></header>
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
<section class="section pleat" id="pleat-study" aria-labelledby="geometry">
  <header class="pleat-heading"><p class="eyebrow">PROOF / Print studies</p>
    <h2 id="geometry">A sheet in <em>compression.</em></h2>
  </header>
  <div class="pleat-layout">
    <fieldset class="pleat-viewer">
      <legend class="visually-hidden">Choose a view of Pleat</legend>
      <input class="visually-hidden" type="radio" name="pleat-view" id="select-plate" aria-controls="pleat-plate" checked>
      <input class="visually-hidden" type="radio" name="pleat-view" id="select-paper" aria-controls="pleat-paper">
      <input class="visually-hidden" type="radio" name="pleat-view" id="select-lines" aria-controls="pleat-lines">
      <div class="pleat-tabs"><label for="select-plate">Printed plate</label><label for="select-paper">Paper study</label><label for="select-lines">Line detail</label></div>
      <div class="pleat-views">
        <figure id="pleat-plate"><a href="artwork/aperture-construction.svg"><img src="artwork/aperture-construction.svg" width="216" height="154" alt="Pleat. An ivory paper fan opens across a vermilion field. Fine black lines describe the folded faces. Open the full plate."></a>
          <figcaption>Landscape A5 · Vermilion and black on bone stock.</figcaption></figure>
        <figure id="pleat-paper"><img src="media/pleat-paper-study.webp" width="1440" height="1029" loading="lazy" alt="Cream concertina folds cast deep shadows on a dark surface. Orange light catches the underside of each ridge.">
          <figcaption>Light along the creases · <a href="../../image-credits.html#pleat">AI-assisted material study</a></figcaption></figure>
        <figure id="pleat-lines"><svg viewBox="106 38 78 55.61" role="img" aria-label="Close detail of the plate, showing black hairlines crowding the edge of each ivory plane."><image href="artwork/aperture-construction.svg" x="-3" y="-3" width="216" height="154"/></svg>
          <figcaption>Enlarged from the plate · The black lines draw closer together at each turn.</figcaption></figure>
      </div>
    </fieldset>
    <aside class="pleat-notes" aria-label="About the print">
      <h3>Pleat</h3>
      <p>Eleven ridges open from a narrow heel. One side of each fold catches the light. On the other, fine lines run together until the paper reads as a solid black plane.</p>
      <div class="pleat-files"><a href="artwork/aperture-construction.svg" download="PROOF-Pleat.svg">Editable artwork <span>SVG</span></a><a href="guides/vector-standards.pdf#page=2">Print standards, p. 2 <span>PDF</span></a></div>
      <details class="pleat-wordmark"><summary>How the wordmark is drawn</summary>
        <a class="artboard" href="artwork/wordmark-construction.svg"><img src="artwork/wordmark-construction.svg" loading="lazy" width="216" height="154" alt="PROOF wordmark at display and small sizes, with cap-height and counter guides."></a>
        <p>The two Os share an outline. The same rounded bowl carries into the P and R.</p>
        <a href="source/symbol-library.svg">Reusable shop symbols</a>
      </details>
    </aside>
  </div>
</section>
<section class="section" id="flats"><p class="eyebrow">Print archive</p><h2>Artwork at <em>trim size.</em></h2><p class="deck">Open a row to compare the flat artwork with its stock, finishing assumptions and editable source. The dimensions below describe trim or the bounding rectangle of a shaped net.</p><div class="files">'''
rows=[]
for slug in ['foldout-poster','services-brochure','business-card','letterhead','postcard-reverse','exhibition-invitation','presentation-folder','journal-slip-sleeve','belly-band','sticker-label-sheet','exhibition-sign']:
    faces=items[slug];f=faces[0];title,stock,method,test=SPECS[slug]
    sources=''.join(f'<li><a href="artwork/{face.slug}.svg">{"Editable SVG" if len(faces)==1 else ("Front or outside SVG" if i==0 else "Back or inside SVG")}</a></li>' for i,face in enumerate(faces))
    tools=f'<li><a href="guides/{slug}-tooling.pdf">Separate tooling PDF</a></li>' if slug in mechanics else ''
    original='<li><a href="../../marketing/print/postcard-a6.svg">Earlier RGB front</a></li>' if slug=='postcard-reverse' else ''
    attrs = ''
    preview = f'<img src="artwork/{f.slug}.svg" width="{f.w+6}" height="{f.h+6}" loading="lazy" alt="{escape(title)} flat artwork preview">'
    introduction = ''
    if slug == 'foldout-poster':
        attrs = ' id="open-register" open'
        title = 'The open register · Foldout poster'
        preview = ('<a class="register-sheet" href="artwork/foldout-poster.svg">'
                   '<picture><source type="image/svg+xml" srcset="artwork/foldout-poster.svg"><img src="media/open-register-poster.webp" width="1440" height="1022" loading="lazy" '
                   'alt="The open register. Seven curved leaves rise from one spine, with a vermilion leaf between black engraved lines. Open the full-size poster."></picture></a>')
        introduction = '<p class="register-caption">Seven leaves share one spine. As each page turns, its lines draw closer until the edge reads as solid ink.</p>'
    rows.append(f'<details{attrs}><summary>{escape(title)}<span class="measure">{f.w} × {f.h} mm</span></summary><div class="filepanel">{preview}<div>{introduction}<p>{escape(method)}</p><p class="proposed">Proposed stock · {escape(stock)}. {escape(test)}</p><ul><li><a href="flats/{slug}.pdf">Artwork PDF</a></li>{sources}{tools}{original}</ul></div></div></details>')
end='''</div></section><section class="section proofs" aria-labelledby="quality"><h2 id="quality">What the files prove.</h2><p>Every new artwork PDF uses process CMYK vector shapes. The page boxes carry 3 mm of bleed on all four edges. The text uses embedded font subsets. Seven separate finishing PDFs carry named spot separations for cutting, scoring, kiss cutting or the optional blind finish.</p><p>The screen artwork renders bone as the stock colour. In the process PDFs the same area has zero ink. Stock, grain, caliper, adhesives and finishing remain proposed. A press profile, contract proof and physical samples belong to the supplier review.</p><p>The existing postcard front and A5 advertisement remain available as earlier RGB campaign samples. The separate A6 reverse gives the postcard a writable message and address field.</p><div class="textlinks"><a href="guides/preflight.csv">Per-page preflight</a><a href="guides/finishing-matrix.csv">Finishing matrix</a><a href="README.md">Handoff notes</a><a href="../../marketing/print/advert-a5.svg">Earlier A5 advert</a></div></section></div></main><footer class="shell"><a href="../../">Return to the PROOF case study</a><a href="proof-print-room.zip" download>Download the print kit</a></footer></body></html>'''
(root/'index.html').write_text(intro+'\n'.join(rows)+end)
