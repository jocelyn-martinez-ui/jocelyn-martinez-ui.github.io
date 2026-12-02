"""Rebuild the portfolio proofs and Mailchimp HTML from the same modules."""
from pathlib import Path
from PIL import Image, ImageDraw
from xml.etree import ElementTree
import re
from html import escape, unescape
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
SITE = "https://jocelyn-martinez-ui.github.io/brume/hours/"
INK, PAPER, SIGNAL, PLUM = "#151523", "#F5F4EE", "#D8F36A", "#392536"
MUTED, RULE = "#585761", "#C7C6C6"
SANS = "Arial,Helvetica,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
MONO = "'Courier New',Courier,monospace"

LETTERS = {
    "launch": ("Plum, just after dusk", "Find the light beneath the rim at 20:15, then change the hour.", "01"),
    "discovery": ("Follow one rib of Amber glass", "A close-up of the glass and the light it casts at 16:40.", "02"),
    "conversion": ("Compare three finishes at 20:15", "See Ivory, Amber and Plum in the same evening light, then save your favorite.", "03"),
}
FINISHES = [
    ("ivory", "BR-02", "An even glow softens the ribs in the base.", "The Ivory dome glows pale gold above a softly lit, milky base."),
    ("amber", "BR-03", "Look through the honey-colored foot to its far edge.", "In Amber the far wall of the clear, honey-colored foot is visible."),
    ("plum", "BR-01", "A bright line separates the dark dome from its stem.", "A narrow bright rim separates a deep Plum dome from its stem."),
]
LAUNCH_COPY = "The window turns blue. A thin line under the Plum shade catches the eye. Open its evening study, then change the light to see where that line goes."
DISCOVERY_COPY = "Follow one vertical rib down the Amber foot. At the edge of the glass, the band widens into a fan on the stone. Open the afternoon study to see the whole lamp."
CHOICE_COPY = "All three lamps are shown at 20:15. Start with the glass that catches your eye, then try it at another hour."


def make_comparison_photos():
    """Pair the fixed-hour photo with the matching vector register for inboxes."""
    tones = {"ivory": "#E3E8D9", "amber": "#D8A56E", "plum": "#501F36"}
    for finish, *_ in FINISHES:
        with Image.open(ROOT.parents[1] / "images" / "register" / f"{finish}-evening.webp") as plate:
            image = Image.new("RGB", (424, 514), tones[finish])
            image.paste(plate.convert("RGB").resize((424, 424), Image.Resampling.LANCZOS))
        master = ROOT.parent / "anatomy" / "identity" / (finish + ".svg")
        path = ElementTree.parse(master).getroot().find("{http://www.w3.org/2000/svg}path")
        # Render the master’s vertical ribs at 4× before reducing to the JPEG strip.
        mask = Image.new("L", (864, 400))
        draw = ImageDraw.Draw(mask)
        for x, y1, y2 in re.findall(r"M([\d.]+) ([\d.]+)V([\d.]+)", path.attrib["d"]):
            x, y1, y2 = [float(value) * 4 for value in (x, y1, y2)]
            draw.line((x, y1, x, y2), fill=255, width=round(float(path.attrib["stroke-width"]) * 4))
        mask = mask.resize((154, 71), Image.Resampling.LANCZOS)
        image.paste(path.attrib["stroke"], (135, 434, 289, 505), mask)
        image.save(ROOT / "assets" / f"{finish}-vignette.jpg", quality=88, optimize=True)


def table(rows, style="", width="100%", attrs=""):
    return f'<table role="presentation" border="0" cellpadding="0" cellspacing="0" width="{width}" {attrs} style="border-collapse:collapse;{style}">{rows}</table>'

def row(content, style="", attrs=""):
    return f'<tr><td {attrs} style="{style}">{content}</td></tr>'

def panel(content, bg=PAPER, pad="20px 36px", inset=True, extra=""):
    tone = {PAPER: "paper", SIGNAL: "signal", INK: "ink", PLUM: "plum"}[bg]
    classes = f"{tone} inset" if inset else tone
    return row(content, f"padding:{pad};background-color:{bg};{extra}", f'class="{classes}" bgcolor="{bg}"')

def line(text, color=INK, size=16, leading=24, family=SANS, css="", tag="p"):
    return f'<{tag} style="margin:0;font-family:{family};font-size:{size}px;line-height:{leading}px;font-weight:normal;color:{color};{css}">{text}</{tag}>'

def cap(text, color=INK):
    return line(text, color, 13, 19, MONO, "letter-spacing:.3px;")

def headline(text, color, size, leading, family=SANS):
    return f'<h1 class="headline" style="margin:0;font-family:{family};font-size:{size}px;line-height:{leading}px;letter-spacing:-.055em;font-weight:normal;color:{color}">{text}</h1>'

def spread(left, right, right_width="43%"):
    return table(f'<tr><td valign="middle" align="left">{left}</td><td width="{right_width}" valign="middle" align="right">{right}</td></tr>')

def header(kind, bg, fg):
    name = line("BRUME", fg, 33, 34, SANS, "font-weight:900;letter-spacing:-2.8px;")
    return panel(spread(name, cap("LETTER &nbsp;/&nbsp;" + LETTERS[kind][2], fg)), bg, "18px 36px", extra=f"border-bottom:1px solid {fg};")

def caption(left, right, bg, fg):
    return panel(spread(cap(left,fg), cap(right,fg)), bg, "9px 36px")

def photo(name, alt, width, height, delivered, color=INK):
    img = (SITE + "email/" if delivered else "") + "assets/" + name + ".jpg"
    return f'<img src="{img}" alt="{escape(alt)}" width="{width}" height="{height}" border="0" style="display:block;width:100%;max-width:{width}px;height:auto;font:15px/20px {SANS};color:{color};outline:none;text-decoration:none;-ms-interpolation-mode:bicubic">'

def destination(kind, finish, delivered):
    path = SITE if delivered else "../"
    query = urlencode({"finish":finish, "light":("evening" if kind == "conversion" else {"ivory":"morning","amber":"afternoon","plum":"evening"}[finish]), "utm_source":"studio_letter", "utm_medium":"email", "utm_campaign":"borrowed_hours", "utm_content":kind + "_" + finish})
    return escape(path + "?" + query + "#compare", quote=True)

def button(label, url, fg=INK, bg=SIGNAL):
    # Use a live-text target and inline color fallbacks. Classic Outlook still needs an inbox proof.
    return table(row(f'<a class="action" href="{url}" style="display:inline-block;background-color:{bg};border:solid {bg};border-width:13px 20px 13px 20px;color:{fg};font-family:{SANS};font-size:16px;line-height:22px;font-weight:bold;text-decoration:none;mso-line-height-rule:at-least">{label}</a>', f"background-color:{bg};", f'bgcolor="{bg}"'), width="auto")

def launch(delivered):
    return "".join([
        header("launch", PLUM, PAPER),
        panel(cap("THE RIBBED GLASS TABLE LIGHT", SIGNAL), PLUM, "26px 36px 10px"),
        panel(headline('Borrowed <i>hours.</i>', PAPER, 79, 82, SERIF), PLUM, "0 36px 23px"),
        row(photo("plum-at-the-window", "An illuminated Plum lamp beside a window. Blue evening light gives way to warm reflections on the wood.", 640, 354, delivered, PAPER), f"background-color:{PLUM}"),
        caption("20:15 &nbsp;/&nbsp; PLUM", "EVENING", SIGNAL, INK),
        panel(line("A line under the dome.", INK, 38, 41, SERIF, "letter-spacing:-1.5px;", "h2"), PAPER, "34px 36px 10px"),
        panel(line(LAUNCH_COPY), PAPER, "0 36px 22px"),
        panel(button("See Plum at 20:15", destination("launch","plum",delivered), PAPER, PLUM), PAPER, "0 36px 34px"),
    ])

def discovery(delivered):
    plate_a = photo("amber-fluting", "Three raised ribs, each a different shade of amber.", 298, 256, delivered)
    plate_b = photo("amber-caustic", "Parallel strips of amber light fan out across a stone surface.", 298, 256, delivered)
    diptych = table(f'<tr><td width="49%" valign="top">{plate_a}</td><td width="2%" aria-hidden="true"></td><td width="49%" valign="top">{plate_b}</td></tr><tr><td valign="top" style="padding-top:8px">{cap("A / GLASS RIB")}</td><td></td><td valign="top" style="padding-top:8px">{cap("B / CAST LIGHT")}</td></tr>')
    return "".join([
        header("discovery", PAPER, INK),
        caption("16:40 &nbsp;/&nbsp; AMBER", "MATERIAL STUDY", PAPER, INK),
        panel(headline("What a rib does<br>to <i>light.</i>", INK, 67, 66, SERIF), PAPER, "18px 36px 24px"),
        panel(diptych, PAPER, "0 22px 24px", inset=False),
        panel(line("Where the band opens.", SIGNAL, 34, 39, SERIF, "letter-spacing:-1.3px;", "h2"), INK, "28px 36px 8px"),
        panel(line(DISCOVERY_COPY, PAPER), INK, "0 36px 20px"),
        panel(button("Study Amber at 16:40", destination("discovery","amber",delivered)), INK, "0 36px 32px"),
    ])

def finish_strip(delivered):
    photos = []
    labels = []
    for finish, code, detail, alt in FINISHES:
        image = photo(finish + "-vignette", alt, 212, 257, delivered)
        photos.append(f'<td width="33.33%" valign="top">{image}</td>')
        labels.append(f'<td width="33.33%" align="center" style="padding:8px 2px 0">{cap(finish.upper())}</td>')
    return table("<tr>" + "".join(photos) + "</tr><tr>" + "".join(labels) + "</tr>")


def finish_notes(delivered):
    cells = []
    for finish, code, detail, alt in FINISHES:
        url = destination("conversion", finish, delivered)
        link = f'<a class="finish-link" href="{url}" style="display:inline-block;padding:10px 0 11px;color:{INK};font:bold 16px/24px {SANS};text-decoration:underline">Compare {finish.title()}</a>'
        copy = cap(code) + line(finish.title(), INK, 30, 35, SERIF, "padding:3px 0 5px;letter-spacing:-1px;", "h2") + line(detail) + link
        cells.append(f'<td class="finish-note" valign="top" width="33.33%" style="padding:14px 10px 3px;border-top:1px solid {RULE}">{copy}</td>')
    return table("<tr>" + "".join(cells) + "</tr>")


def conversion(delivered):
    return "".join([
        header("conversion", INK, PAPER),
        caption("FINISH COMPARISON", "20:15 / EVENING", SIGNAL, INK),
        panel(headline('One hour.<br><i>Three finishes.</i>', INK, 66, 66, SERIF), PAPER, "26px 36px 14px"),
        panel(line(CHOICE_COPY), PAPER, "0 36px 23px"),
        panel(finish_strip(delivered), PAPER, "0 5px 18px", inset=False),
        panel(finish_notes(delivered), PAPER, "0 22px 20px"),
    ])

def footer(delivered):
    url = SITE + "email/" if delivered else "./"
    closing = cap('BRUME &nbsp;/&nbsp; BORROWED HOURS', SIGNAL)
    if delivered:
        closing += line('*|LIST:DESCRIPTION|*<br>*|LIST:ADDRESSLINE|*<br><a href="*|UPDATE_PROFILE|*" style="color:#F5F4EE">Email preferences</a> &nbsp;·&nbsp; <a href="*|UNSUB|*" style="color:#F5F4EE">Unsubscribe</a>', PAPER, 13, 21, css="padding-top:10px;")
    else:
        closing += line(f'Jocelyn Martinez · Lighting studio concept<br><a href="{url}" style="display:inline-block;padding:7px 0;color:#F5F4EE">Explore the email series</a>', PAPER, 13, 20, css="padding-top:7px;")
    return panel(closing, INK, "18px 36px 20px")

def render(kind, delivered):
    subject, preheader, _ = LETTERS[kind]
    body = {"launch":launch, "discovery":discovery, "conversion":conversion}[kind](delivered)
    document = table(body + footer(delivered), f"width:100%;max-width:640px;table-layout:fixed;background-color:{PAPER};", "640", f'class="letter" align="center" bgcolor="{PAPER}"')
    return f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark"><title>{escape(subject)} · BRUME</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->
<style>
:root{{color-scheme:light dark}} body,td,a{{-ms-text-size-adjust:100%;-webkit-text-size-adjust:100%}}table,td{{mso-table-lspace:0pt;mso-table-rspace:0pt}}img{{-ms-interpolation-mode:bicubic}}a:focus-visible{{outline:3px solid #5966e5;outline-offset:2px}}a[x-apple-data-detectors]{{color:inherit !important;text-decoration:none !important}}
@media(max-width:540px){{.inset{{padding-left:22px!important;padding-right:22px!important}}.headline{{font-size:53px!important;line-height:53px!important}}.finish-note{{display:block!important;width:auto!important;padding:13px 0 4px!important}}}}
@media(max-width:355px){{.inset{{padding-left:15px!important;padding-right:15px!important}}.headline{{font-size:46px!important;line-height:47px!important}}}}
@media (prefers-color-scheme:dark){{
  body,.surround{{background-color:#141418!important}}
  .paper{{background-color:#2a282d!important}}.paper p,.paper h1,.paper h2,.paper img,.paper .finish-link{{color:#f5f4ee!important}}
  .paper .action{{background-color:#f4e3ef!important;border-color:#f4e3ef!important;color:#362333!important}}
  .ink{{background-color:#17161d!important}}.signal{{background-color:#d8f36a!important}}
  .plum{{background-color:#392536!important}}
}}
</style></head>
<body style="margin:0;padding:0;background-color:#DEDEDD"><div role="article" aria-roledescription="email" aria-label="{escape(subject)}" lang="en">
<div aria-hidden="true" style="display:none!important;max-height:0;max-width:0;overflow:hidden;opacity:0;font-size:1px;line-height:1px;mso-hide:all">{escape(preheader)}</div>
<table class="surround" role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0" bgcolor="#DEDEDD" style="width:100%;border-collapse:collapse"><tr><td align="center" valign="top">
<!--[if mso]><table role="presentation" width="640" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
{document}
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></div></body></html>
"""

def plaintext(kind):
    subject, preheader, _ = LETTERS[kind]
    parts = ["BRUME / Borrowed Hours", subject, preheader, ""]
    if kind == "launch":
        parts += ["20:15 / PLUM", LAUNCH_COPY, "", "See Plum at 20:15", unescape(destination(kind, "plum", True))]
    elif kind == "discovery":
        parts += ["16:40 / AMBER", DISCOVERY_COPY, "", "Study Amber at 16:40", unescape(destination(kind, "amber", True))]
    else:
        parts += [CHOICE_COPY]
        for finish, code, detail, alt in FINISHES:
            parts += ["", f"20:15 / {finish.title()}", detail, unescape(destination(kind, finish, True))]
    return "\n".join(parts + ["", "*|LIST:DESCRIPTION|*", "*|LIST:ADDRESSLINE|*", "Email preferences: *|UPDATE_PROFILE|*", "Unsubscribe: *|UNSUB|*", ""])

if __name__ == "__main__":
    make_comparison_photos()
    for name in LETTERS:
        (ROOT / (name + ".html")).write_text(render(name,False),encoding="utf-8")
        (ROOT / "delivery" / ("brume-borrowed-hours-" + name + ".html")).write_text(render(name,True),encoding="utf-8")
        (ROOT / "delivery" / ("brume-borrowed-hours-" + name + ".txt")).write_text(plaintext(name),encoding="utf-8")
