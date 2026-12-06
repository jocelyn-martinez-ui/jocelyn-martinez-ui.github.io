"""Build the portfolio previews, Klaviyo and Mailchimp sources, module fragments and campaign manifest."""
import json
from html import escape
from editorial import cover, endplate, credits, image, HERO, PHOTOS
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
MESSAGES = json.loads((ROOT / "source/messages.json").read_text())
PUBLIC = "https://jocelyn-martinez-ui.github.io/hope-college/"
PAPER, NAVY, ORANGE, WHITE, INK = "#FAF8F1", "#002244", "#F46A1F", "#FFFFFF", "#152D40"
NAME = "{{ first_name|default:'friend' }}"
PREFS = "{% manage_preferences_link %}"
UNSUB = "{% unsubscribe_link %}"
ADDRESS = "{{ organization.full_address }}"
SANS = "Arial,Helvetica,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
TABLE = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'
BASE_UTM = {"utm_source":"philanthropy_email","utm_medium":"email","utm_campaign":"room_to_learn"}


def destination(message, preview, placement="primary", event=False):
    query = dict(message["params"] if not event else {})
    query.update(BASE_UTM)
    query["utm_content"] = message["slug"].replace("-", "_") + "_" + placement
    root = "../../giving/" if preview else PUBLIC + "giving/"
    path = "giving-day.html" if event else message["path"]
    fragment = "" if event or not message["anchor"] else "#" + message["anchor"]
    return root + path + "?" + urlencode(query) + fragment


def anchored(url, label, preview, style=""):
    target = ' target="_top"' if preview else ""
    return f'<a href="{escape(url, quote=True)}"{target} style="{style}">{escape(label)}</a>'


def tracked_link(message, preview, label, event=False):
    return anchored(destination(message, preview, "event" if event else "primary", event),
                    label, preview, f"color:{NAVY};text-decoration:underline;font-weight:bold")


def label(text, color=NAVY):
    return f'<p style="margin:0 0 8px;font:700 13px/19px {SANS};letter-spacing:1.4px;text-transform:uppercase;color:{color}">{escape(text)}</p>'


def paragraph(text, margin="0 0 15px", color=INK):
    return f'<p style="margin:{margin};font:normal 18px/27px {SERIF};color:{color}">{escape(text, quote=False)}</p>'


def h2(text, color=NAVY):
    return f'<h2 style="margin:0 0 9px;color:{color};font:700 25px/30px {SANS}">{escape(text)}</h2>'


def row(content, bg=WHITE, pad="0 44px 24px", cls="pad"):
    return f'<tr><td class="{cls}" bgcolor="{bg}" style="background:{bg};padding:{pad}">{content}</td></tr>'


def cta(message, preview):
    link = anchored(destination(message, preview), message["cta"], preview,
                    f"display:inline-block;padding:14px 20px;font:700 16px/22px {SANS};color:{WHITE};background:{NAVY};text-decoration:none;mso-padding-alt:0")
    return f'<table {TABLE} style="border-collapse:separate"><tr><td align="center" bgcolor="{NAVY}" style="background:{NAVY};mso-padding-alt:14px 20px">{link}</td></tr></table>'


def module(message, preview):
    spec = message.get("module")
    if not spec:
        return ""
    # Inline HTML attributes and inline styles allow each fragment to travel independently.
    kind = spec["kind"]
    if kind == "event":
        # A live caption stays readable when a mail client blocks the archival plate.
        credit = anchored(spec["url"], spec["link"], preview, f"color:{NAVY};text-decoration:underline")
        return (f'<tr><td bgcolor="#fffdf7" style="padding:0;background:#fffdf7;line-height:0">'
                + image(HERO[message["slug"]], preview, 600) + '</td></tr>'
                + row(f'<p style="margin:0;color:{NAVY};font:italic 14px/20px {SERIF}">{escape(spec["title"])}'
                      + f' · c. 1875</p><p style="margin:3px 0 0;color:{INK};font:12px/18px {SANS}">{credit}</p>',
                      bg="#fffdf7", pad="10px 36px 14px"))
    if kind == "stats":
        caption = (f'<h2 style="margin:0;font:normal 25px/30px {SERIF};color:{NAVY}">{escape(spec["title"])}</h2>')
        eyebrow = f'<span style="font:700 12px/18px {SANS};color:#88401f;letter-spacing:1px;text-transform:uppercase">{escape(spec["label"])}</span>'
        figures = []
        for value, description in [(spec["first"], spec["firstLabel"]), (spec["second"], spec["secondLabel"])]:
            figures.append(f'<td width="50%" valign="top" style="padding:9px 6px 12px 0">'
                          + f'<strong style="font:normal 38px/42px {SERIF};color:{NAVY}">{escape(value)}</strong><br>'
                          + f'<span style="font:15px/22px {SANS};color:{INK}">{escape(description)}</span></td>')
        schedule = (f'<table {TABLE} width="100%" style="border-top:1px solid {NAVY};border-bottom:1px solid #bbc1c2">'
                    + f'<tr><td colspan="2" style="padding-top:10px"><table {TABLE} width="100%"><tr>'
                    + f'<td>{caption}</td><td align="right" style="padding-left:6px">{eyebrow}</td></tr></table></td></tr>'
                    + f'<tr>{"".join(figures)}</tr></table>'
                    + f'<p style="margin:10px 0 0;font:14px/20px {SANS};color:{INK}">{escape(spec["body"])}</p>')
        return row(schedule, pad="0 36px 16px")
    contents = label(spec["label"])
    if kind == "digest":
        for item in spec["items"]:
            contents += h2(item["title"]) + paragraph(item["body"])
        contents += '<div style="border-top:1px solid #BDBDB3;margin:18px 0"></div>'
        contents += h2(spec["eventTitle"]) + paragraph(spec["eventBody"], "0 0 8px")
        contents += f'<p style="margin:0;font:15px/24px {SANS}">{tracked_link(message,preview,spec["eventCta"],True)}</p>'
    else:
        contents += h2(spec["title"])
        if kind == "impact":
            cells = []
            for number, descriptor in [(spec["first"],spec["firstLabel"]), (spec["second"],spec["secondLabel"])]:
                cells.append(f'<td width="50%" valign="top" style="padding:10px 7px 16px 0"><strong style="color:{NAVY};font:normal 38px/43px {SERIF}">{escape(number)}</strong><br><span style="font:15px/23px {SANS};color:{INK}">{escape(descriptor)}</span></td>')
            contents += f'<table {TABLE} width="100%"><tr>{"".join(cells)}</tr></table>'
        if kind == "progress":
            contents += f'<table {TABLE} aria-hidden="true" width="100%" style="margin:14px 0"><tr><td width="60%" height="9" bgcolor="{ORANGE}" style="background:{ORANGE};font-size:1px;line-height:9px">&nbsp;</td><td width="40%" height="9" bgcolor="{NAVY}" style="background:{NAVY};font-size:1px;line-height:9px">&nbsp;</td></tr></table>'
        contents += paragraph(spec["body"], "0")
        if kind == "story":
            source = anchored(spec["url"], spec["link"], preview, f"color:{NAVY};text-decoration:underline")
            contents += f'<p style="margin:10px 0 0;font:14px/22px {SANS}">{source}</p>'
    card = f'<table {TABLE} width="100%"><tr><td bgcolor="{PAPER}" style="padding:19px 20px;border-left:3px solid {ORANGE};background:{PAPER}">{contents}</td></tr></table>'
    return row(card, pad="0 44px 24px")


def footer(preview):
    preferences_url = "../preferences.html#preferences" if preview else PREFS
    unsub_url = "../preferences.html#unsubscribe" if preview else UNSUB
    address = "Fictional recipient preview · Sender address field" if preview else ADDRESS
    small_link = f"color:{WHITE};text-decoration:underline"
    links = anchored(preferences_url, "Email preferences", preview, small_link) + " &nbsp;·&nbsp; " + anchored(unsub_url, "Unsubscribe", preview, small_link)
    return row(
        f'<p style="margin:0 0 8px;color:{WHITE};font:normal 22px/28px {SERIF}">Room to Learn</p>' +
        f'<p style="margin:0 0 10px;font:14px/22px {SANS};color:{WHITE}">Independent Hope College portfolio specimen by Jocelyn Martinez. All gift actions are demonstrations.</p>' +
        f'<p style="margin:0 0 8px;color:{WHITE};font:13px/20px {SANS}">{address}</p>' +
        f'<p style="margin:0;font:14px/24px {SANS}">{links}</p>', NAVY, "23px 44px 28px")


def masthead():
    return row(f'<table {TABLE} width="100%"><tr><td style="border-bottom:1px solid {NAVY};padding:0 0 12px;font:normal 26px/30px {SERIF};letter-spacing:-.8px;color:{NAVY}">Room to <em>Learn.</em></td>'
               +f'<td align="right" style="border-bottom:1px solid {NAVY};padding:0 0 12px;font:700 11px/16px {SANS};letter-spacing:1px;color:{NAVY}">HOPE COLLEGE<br><span style="font-weight:400;letter-spacing:0">Portfolio edition</span></td></tr></table>',
               "#fffefa", "17px 30px 0")


def render(message, preview):
    name = "Robin" if preview else NAME
    # Keep the macro literal so a sender's template engine receives its quotation marks.
    body = f'<p style="margin:0 0 14px;color:{NAVY};font:normal 20px/28px {SERIF}">Dear {name},</p>'
    body += "".join(paragraph(t) for t in message["body"])
    content = masthead() + cover(message, preview)
    if message["slug"] in ("impact", "giving-day"):
        content += module(message,preview)
    content += row(body, pad="25px 36px 12px")
    if message["slug"] == "alumni":
        content += row(cta(message, preview)) + module(message, preview)
    else:
        if message["slug"] not in ("impact", "giving-day"):
            content += module(message, preview)
        if "closing" in message:
            content += row(paragraph(message["closing"],"0"))
        content += row(cta(message, preview), pad="0 36px 29px")
    content += endplate(message,preview) + credits(message,preview) + footer(preview)
    return f'''<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>{escape(message["subject"])}</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->
<style>
body{{margin:0!important;padding:0!important;-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%}}
table{{border-collapse:collapse;mso-table-lspace:0;mso-table-rspace:0}}
img{{-ms-interpolation-mode:bicubic}}
a:focus{{outline:3px solid #5482AB;outline-offset:2px}}
@media only screen and (max-width:480px){{.pad{{padding-left:21px!important;padding-right:21px!important}}.headline{{font-size:38px!important;line-height:40px!important}}.split-text{{padding:17px 10px 17px 17px!important}}.split-text p{{overflow-wrap:break-word}}.split-text .headline{{font-size:33px!important;line-height:34px!important;letter-spacing:-1px!important}}}}
</style>
</head>
<body style="margin:0;padding:0;background:#e9eef1">
<div style="display:none;font-size:1px;line-height:1px;color:#EAE9E2;max-height:0;max-width:0;overflow:hidden;opacity:0;mso-hide:all">{escape(message["preheader"])}</div>
<table {TABLE} width="100%" bgcolor="#EAE9E2" style="background:#e9eef1"><tr><td align="center">
<!--[if mso]><table role="presentation" cellpadding="0" cellspacing="0" border="0" width="600"><tr><td><![endif]-->
<table {TABLE} width="100%" align="center" bgcolor="#FFFFFF" style="width:100%;max-width:600px;background:#FFFFFF">
{content}
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table>
</body></html>
'''


def plaintext(message):
    lines = ["Room to Learn · Hope College portfolio specimen", message["preheader"], message["headline"]]
    if message.get("dek"):
        lines.append(message["dek"])
    lines.extend([f"Dear {NAME},", *message["body"]])
    spec = message.get("module")
    action = message["cta"] + "\n" + destination(message, False)
    if message["slug"] in ("alumni", "giving-day"):
        lines.append(action)
    if spec:
        lines.append(spec["label"])
        if spec["kind"] == "digest":
            lines += [item["title"] + "\n" + item["body"] for item in spec["items"]]
            lines += [spec["eventTitle"], spec["eventBody"], spec["eventCta"] + "\n" + destination(message,False,"event",True)]
        else:
            lines.append(spec["title"])
            if spec["kind"] in {"stats","impact"}:
                lines.append(f'{spec["first"]} {spec["firstLabel"]}; {spec["second"]} {spec["secondLabel"]}.')
            lines.append(spec["body"])
            if "url" in spec:
                lines.append(spec["link"] + "\n" + spec["url"])
    if "closing" in message:
        lines.append(message["closing"])
    if message["slug"] not in ("alumni", "giving-day"):
        lines.append(action)
    if message["slug"] == "alumni":
        lines.append("From the postcard collection\nAn illustrated view of Hope, postmarked September 1909. PCK Series, Conrad and Dee Bult Postcard Collection.\nhttps://digitalcommons.calvin.edu/hh_bult_postcards/93/")
    if message["slug"] == "monthly":
        lines.append("Photograph from The Milestone (1926), published by Hope College’s junior class.\nhttps://archive.org/details/milestone1926hope/page/n5/mode/1up")
    lines.extend(["Independent Hope College portfolio specimen by Jocelyn Martinez. All gift actions are demonstrations.", ADDRESS, "Email preferences\n" + PREFS, "Unsubscribe\n" + UNSUB])
    return "\n\n".join(lines) + "\n"


def mailchimp_source(content, html):
    fields = {NAME: "*|FNAME|*", PREFS: "*|UPDATE_PROFILE|*", UNSUB: "*|UNSUB|*",
              ADDRESS: "*|HTML:LIST_ADDRESS_HTML|*" if html else "*|LIST:ADDRESSLINE|*"}
    for original, replacement in fields.items():
        if original not in content:
            raise ValueError(f"Missing platform field {original}")
        content = content.replace(original, replacement)
    return content


def write_templates():
    export = []
    (ROOT / "mailchimp").mkdir(exist_ok=True)
    for msg in MESSAGES:
        slug = msg["slug"]
        html_path = f"templates/{slug}.html"
        text_path = f"templates/{slug}.txt"
        preview_path = f"previews/{slug}.html"
        html = render(msg, False)
        text = plaintext(msg)
        (ROOT/html_path).write_text(html)
        (ROOT/text_path).write_text(text)
        mail_html = f"mailchimp/{slug}.html"
        mail_text = f"mailchimp/{slug}.txt"
        (ROOT/mail_html).write_text(mailchimp_source(html, True))
        (ROOT/mail_text).write_text(mailchimp_source(text, False))
        (ROOT/preview_path).write_text(render(msg,True))
        if msg.get("module"):
            (ROOT/f'modules/{msg["module"]["kind"]}.html').write_text(module(msg,False) + "\n")
        export.append({**{k:msg[k] for k in ["slug","title","stage","subject","preheader","audience","objective","eligibility","measurement","cta","schedule","stream"]},
                       "mailchimp_html":mail_html,"mailchimp_text":mail_text,"html":html_path,"text":text_path,"preview":preview_path,"image":f"assets/{HERO[slug]}.{PHOTOS[HERO[slug]][0]}",
                       "url":destination(msg,False)})
    (ROOT/"modules/button.html").write_text(row(cta(MESSAGES[0],False)) + "\n")
    (ROOT/"modules/institutional-footer.html").write_text(footer(False) + "\n")
    (ROOT/"manifest.json").write_text(json.dumps(export,ensure_ascii=False,indent=2) + "\n")
    return export


if __name__ == "__main__":
    write_templates()
