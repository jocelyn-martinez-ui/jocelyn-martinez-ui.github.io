import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
items = json.loads((ROOT/"manifest.json").read_text())
first = items[0]
choices = "\n".join(
    f'<li><a data-message="{a["slug"]}" href="?message={a["slug"]}"' +
    (' aria-current="page"' if i==0 else '') +
    f'>{escape(a["title"])}</a></li>' for i,a in enumerate(items))
options = "".join(f'<option value="{a["slug"]}">{escape(a["title"])}</option>' for a in items)
fallback = "".join(f'<li><a href="{a["preview"]}">{escape(a["title"])}</a></li>' for a in items)
core = json.dumps(items,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Donor correspondence · Room to Learn | Jocelyn Martinez</title>
<meta name="description" content="Explore ten responsive donor email templates for a retrospective Hope College annual giving portfolio project. Preview the emails at actual dimensions and inspect copy, segmentation, source and handoff.">
<meta name="theme-color" content="#FAF8F1"><link rel="stylesheet" href="studio.css"><script src="studio.js" defer></script></head>
<body><a href="#main" class="skip">Skip to email gallery</a>
<header class="shell mast"><a class="wordmark" href="../">Room to Learn<span>.</span></a><nav aria-label="Project navigation"><a href="../">Case study</a><a href="email-kit.zip" download>Download email kit</a></nav></header>
<main id="main">
<div class="shell intro"><div><p class="eyebrow">Hope College / Annual giving</p><h1>Donor correspondence<span>.</span></h1></div>
<p class="intro-copy">Ten messages follow a reader from the first scholarship invitation through a post-campaign impact update. Each email has its own audience, timing and reason to click.</p></div>
<div class="workspace"><div class="shell desk">
<aside class="picker" aria-label="Message selection">
<h2 class="eyebrow desktop">Message library</h2>
<nav class="desktop" aria-label="Choose an email"><ul>{choices}</ul></nav>
<label class="mobile select-label" for="small-select">Choose a message<select id="small-select">{options}</select></label>
<section class="purpose"><h2>Send brief</h2><dl>
<dt>Audience</dt><dd id="audience">{escape(first["audience"])}</dd>
<dt>Objective</dt><dd id="objective">{escape(first["objective"])}</dd>
<dt>Eligibility &amp; suppression</dt><dd id="eligibility">{escape(first["eligibility"])}</dd>
<dt>Proposed timing</dt><dd id="schedule">{escape(first["schedule"])}</dd><dt>Measurement</dt><dd id="measurement">{escape(first["measurement"])}</dd>
</dl></section>
</aside>
<section class="reader" aria-labelledby="selected"><div class="message-head"><p class="eyebrow" id="stage">{escape(first["stage"])}</p>
<h2 id="selected">{escape(first["title"])}</h2>
<dl class="envelope-details"><dt>Subject</dt><dd id="subject">{escape(first["subject"])}</dd><dt>Preheader</dt><dd id="preheader">{escape(first["preheader"])}</dd></dl></div>
<div class="toolbar"><div role="group" aria-label="Preview viewport width"><button type="button" data-width="600" aria-pressed="true">600 px</button><button type="button" data-width="375" aria-pressed="false">375 px</button></div>
<a id="open" href="{first["preview"]}">Open full email</a></div>
<div class="artboard"><iframe class="frame" id="email-frame" src="{first["preview"]}" title="{escape(first["title"])} — rendered email preview"></iframe></div>
<div class="reader-footer"><span id="readout" aria-live="polite">Browser preview · Fictional reader Robin</span><div><label for="platform">Source format</label> <select id="platform"><option value="klaviyo">Klaviyo</option><option value="mailchimp">Mailchimp</option></select> <a id="source" href="{first["html"]}" download>Download HTML</a><a id="plain" href="{first["text"]}" download>Download text</a></div></div>
<noscript><section><h3>Open individual previews</h3><ul>{fallback}</ul></section></noscript>
</section></div></div>
<section class="shell handoff"><div><p class="eyebrow">Production handoff</p><h2>Inside the email kit</h2><p>The kit includes editable HTML, plain text, inline modules, credited photographic JPEGs, vector masters, email-safe PNGs and a send sheet. The browser substitutes a fictional first name. The platform selector pairs each message with its Klaviyo or Mailchimp personalization and consent fields.</p></div><div class="handoff-links"><a href="email-kit.zip" download>Download all ten templates <span>ZIP</span></a><a href="send-sheet.csv" download>Campaign send sheet <span>CSV</span></a><a href="handoff.html">Read testing and source notes <span>Guide</span></a></div></section>
</main><footer class="shell end"><p>Retrospective portfolio specimens · Jocelyn Martinez</p><a href="../">Return to the case study</a></footer>
<script type="application/json" id="mail-data">{core}</script>
</body></html>'''
(ROOT/"index.html").write_text(page+"\n")
