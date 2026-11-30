"""Rebuild the portfolio proofs and Mailchimp HTML from the same modules."""
from pathlib import Path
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
    "launch": ("Meet the lamp that keeps the last light", "At 20:15, Plum holds a thin line of light beneath its rim.", "01"),
    "discovery": ("What a rib does to light", "Look closer at Amber, from its glass foot to the stripe it throws across stone.", "02"),
    "conversion": ("Which hour belongs in your room?", "Morning Ivory, late-afternoon Amber or evening Plum. Choose a finish to compare.", "03"),
}
FINISHES = [
    ("ivory", "07:10", "BR-02", "The window is still cool. A soft white dome almost meets the wall.", "Ivory glass lamp in cool light on a gray-green sill."),
    ("amber", "16:40", "BR-03", "Sun catches the ribs. Honey-colored bands stretch across the ledge.", "Amber glass lamp in a stone recess, its shadow stretching across the sill."),
    ("plum", "20:15", "BR-01", "The wall falls back. A narrow line of light stays below the plum dome.", "Plum glass lamp casting a warm glow beside a darkening window."),
]

def table(rows, style="", width="100%", attrs=""):
    return f'<table role="presentation" border="0" cellpadding="0" cellspacing="0" width="{width}" {attrs} style="border-collapse:collapse;{style}">{rows}</table>'

def row(content, style="", attrs=""):
    return f'<tr><td {attrs} style="{style}">{content}</td></tr>'

def panel(content, bg=PAPER, pad="20px 36px", inset=True, extra=""):
    cls = 'class="inset"' if inset else ""
    return row(content, f"padding:{pad};background-color:{bg};{extra}", f'{cls} bgcolor="{bg}"')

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
    query = urlencode({"finish":finish, "light":{"ivory":"morning","amber":"afternoon","plum":"evening"}[finish], "utm_source":"studio_letter", "utm_medium":"email", "utm_campaign":"borrowed_hours", "utm_content":kind + "_" + finish})
    return escape(path + "?" + query + "#compare", quote=True)

def button(label, url, fg=INK, bg=SIGNAL):
    # Borders give the entire 48px-high HTML anchor a click target, including with classic Outlook.
    return table(row(f'<a href="{url}" style="display:inline-block;background-color:{bg};border:solid {bg};border-width:13px 20px 13px 20px;color:{fg};font-family:{SANS};font-size:16px;line-height:22px;font-weight:bold;text-decoration:none;mso-line-height-rule:at-least">{label}</a>', f"background-color:{bg};", f'bgcolor="{bg}"'), width="auto")

def launch(delivered):
    return "".join([
        header("launch", PLUM, PAPER),
        panel(cap("THE RIBBED GLASS TABLE LIGHT", SIGNAL), PLUM, "26px 36px 10px"),
        panel(headline('Borrowed <i>hours.</i>', PAPER, 79, 82, SERIF), PLUM, "0 36px 23px"),
        row(photo("plum-at-the-window", "An illuminated Plum lamp beside a window. Blue evening light gives way to warm reflections on the wood.", 640, 354, delivered, PAPER), f"background-color:{PLUM}"),
        caption("20:15 &nbsp;/&nbsp; PLUM", "EVENING", SIGNAL, INK),
        panel(line("Stay a little longer.", INK, 38, 41, SERIF, "letter-spacing:-1.5px;", "h2"), PAPER, "34px 36px 10px"),
        panel(line("Outside, the window turns blue. Inside, a bright seam runs under the shade. Plum is one of three glass finishes in the Borrowed Hours study."), PAPER, "0 36px 22px"),
        panel(button("See Plum at 20:15", destination("launch","plum",delivered), PAPER, PLUM), PAPER, "0 36px 34px"),
    ])

def discovery(delivered):
    plate_a = photo("amber-fluting", "Three raised ribs, each a different shade of amber.", 298, 256, delivered)
    plate_b = photo("amber-caustic", "Parallel strips of amber light fan out across a stone surface.", 298, 256, delivered)
    diptych = table(f'<tr><td width="49%" valign="top">{plate_a}</td><td width="2%" aria-hidden="true"></td><td width="49%" valign="top">{plate_b}</td></tr><tr><td valign="top" style="padding-top:8px">{cap("A / THE RIB")}</td><td></td><td valign="top" style="padding-top:8px">{cap("B / ITS TRACE")}</td></tr>')
    return "".join([
        header("discovery", PAPER, INK),
        caption("16:40 &nbsp;/&nbsp; AMBER", "MATERIAL STUDY", PAPER, INK),
        panel(headline("What a rib does<br>to <i>light.</i>", INK, 67, 66, SERIF), PAPER, "18px 36px 24px"),
        panel(diptych, PAPER, "0 22px 24px", inset=False),
        panel(line("A soft edge. A sharp line.", SIGNAL, 34, 39, SERIF, "letter-spacing:-1.3px;", "h2"), INK, "28px 36px 8px"),
        panel(line("At the foot of the lamp, each ridge bends the afternoon sun. Follow the reflection past the edge of the glass and it opens into a fan on the stone.", PAPER), INK, "0 36px 20px"),
        panel(button("Study Amber at 16:40", destination("discovery","amber",delivered)), INK, "0 36px 32px"),
    ])

def choice(finish, time, code, detail, alt, delivered):
    url = destination("conversion", finish, delivered)
    img = photo(finish+"-vignette", alt, 188, 163, delivered)
    link = f'<a href="{url}" style="display:inline-block;padding:11px 0 10px;color:{INK};font-family:{SANS};font-weight:bold;font-size:16px;line-height:23px;text-decoration:underline">Compare {finish.title()}</a>'
    text = cap(time+" &nbsp;/&nbsp; "+code) + line(finish.title(),INK,34,37,SERIF,"letter-spacing:-1.5px;","h2") + line(detail, INK, 15, 21) + link
    grid = table(f'<tr><td class="choice-photo" width="33%" valign="top">{img}</td><td class="choice-text" valign="top" style="padding-left:22px">{text}</td></tr>')
    return panel(grid, PAPER, "18px 36px 10px", extra=f"border-top:1px solid {RULE};")

def conversion(delivered):
    return "".join([
        header("conversion", INK, PAPER),
        panel(cap("BORROWED HOURS &nbsp;/&nbsp; FINISH SELECTION"), SIGNAL, "24px 36px 8px"),
        panel(headline('Which hour<br>is <i>yours?</i>', INK, 69, 68, SERIF), SIGNAL, "0 36px 15px"),
        panel(line("Think of the time you settle into your room. Choose a finish, compare the light and save your study."), SIGNAL, "0 36px 24px"),
        *(choice(*item, delivered) for item in FINISHES),
    ])

def footer(delivered):
    url = SITE + "email/" if delivered else "./"
    closing = cap('BRUME &nbsp;/&nbsp; BORROWED HOURS', SIGNAL)
    if delivered:
        closing += line('*|LIST:ADDRESSLINE|*<br><a href="*|UPDATE_PROFILE|*" style="color:#F5F4EE">Email preferences</a> &nbsp;·&nbsp; <a href="*|UNSUB|*" style="color:#F5F4EE">Unsubscribe</a>', PAPER, 13, 21, css="padding-top:10px;")
    else:
        closing += line(f'Jocelyn Martinez · Lighting studio concept<br><a href="{url}" style="display:inline-block;padding:7px 0;color:#F5F4EE">Explore the email series</a>', PAPER, 13, 20, css="padding-top:7px;")
    return panel(closing, INK, "18px 36px 20px")

def render(kind, delivered):
    subject, preheader, _ = LETTERS[kind]
    body = {"launch":launch, "discovery":discovery, "conversion":conversion}[kind](delivered)
    document = table(body + footer(delivered), f"width:100%;max-width:640px;table-layout:fixed;background-color:{PAPER};", "640", f'class="letter" align="center" bgcolor="{PAPER}"')
    return f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><title>{escape(subject)} · BRUME</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->
<style>
:root{{color-scheme:light}} body,td,a{{-ms-text-size-adjust:100%;-webkit-text-size-adjust:100%}}table,td{{mso-table-lspace:0pt;mso-table-rspace:0pt}}img{{-ms-interpolation-mode:bicubic}}a:focus-visible{{outline:3px solid #5966e5;outline-offset:2px}}a[x-apple-data-detectors]{{color:inherit !important;text-decoration:none !important}}
@media(max-width:540px){{.inset{{padding-left:22px!important;padding-right:22px!important}}.headline{{font-size:53px!important;line-height:53px!important}}.choice-text{{padding-left:14px!important}}.choice-photo{{width:29%!important}}}}
@media(max-width:355px){{.inset{{padding-left:15px!important;padding-right:15px!important}}.headline{{font-size:46px!important;line-height:47px!important}}}}
</style></head>
<body style="margin:0;padding:0;background-color:#DEDEDD"><div role="article" aria-roledescription="email" aria-label="{escape(subject)}" lang="en">
<div aria-hidden="true" style="display:none!important;max-height:0;max-width:0;overflow:hidden;opacity:0;font-size:1px;line-height:1px;mso-hide:all">{escape(preheader)}</div>
<table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0" bgcolor="#DEDEDD" style="width:100%;border-collapse:collapse"><tr><td align="center" valign="top">
<!--[if mso]><table role="presentation" width="640" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
{document}
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></div></body></html>
"""

def plaintext(kind):
    subject, preheader, _ = LETTERS[kind]
    parts = ["BRUME / Borrowed Hours", subject, preheader, ""]
    if kind == "launch":
        parts += ["20:15 / PLUM", "Outside, the window turns blue. Inside, a bright seam runs under the shade. Plum is one of three glass finishes in the Borrowed Hours study.", "", "See Plum at 20:15", unescape(destination(kind, "plum", True))]
    elif kind == "discovery":
        parts += ["16:40 / AMBER", "At the foot of the lamp, each ridge bends the afternoon sun. Follow the reflection past the edge of the glass and it opens into a fan on the stone.", "", "Study Amber at 16:40", unescape(destination(kind, "amber", True))]
    else:
        parts += ["Choose a finish, compare the light and save your study."]
        for finish, time, code, detail, alt in FINISHES:
            parts += ["", f"{time} / {finish.title()}", detail, unescape(destination(kind, finish, True))]
    return "\n".join(parts + ["", "*|LIST:ADDRESSLINE|*", "Email preferences: *|UPDATE_PROFILE|*", "Unsubscribe: *|UNSUB|*", ""])

if __name__ == "__main__":
    for name in LETTERS:
        (ROOT / (name + ".html")).write_text(render(name,False),encoding="utf-8")
        (ROOT / "delivery" / ("brume-borrowed-hours-" + name + ".html")).write_text(render(name,True),encoding="utf-8")
        (ROOT / "delivery" / ("brume-borrowed-hours-" + name + ".txt")).write_text(plaintext(name),encoding="utf-8")
