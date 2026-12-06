"""Image and typography layouts used by the donor correspondence builder."""
from html import escape

PAPER, NAVY, ORANGE = "#f8f4ea", "#002244", "#f46a1f"
CREAM, GREY, INK = "#fffdf7", "#53606a", "#17303e"
SANS, SERIF = "Arial,Helvetica,sans-serif", "Georgia,'Times New Roman',serif"
TABLE = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'
PUBLIC = "https://jocelyn-martinez-ui.github.io/hope-college/"
PHOTOS = {
    "van-vleck-letter": ("jpg",1200,564,"Van Vleck Hall and its shaded porch on the Hope College campus.","van-vleck"),
    "graves-arch": ("jpg",960,490,"A detail of the stone facade and arched windows at Graves Hall.","campus"),
    "campus-postcard-1909": ("jpg",300,196,"Illustrated front of a campus postcard postmarked September 1909.","archive"),
    "chapel-portrait": ("jpg",610,850,"Dimnent Memorial Chapel rises above the walk on Hope’s campus.","chapel"),
    "bench-portrait": ("jpg",812,1000,"A fern silhouette from an 1840s cyanotype by Anna Atkins.","studio"),
    "work-in-detail": ("jpg",1200,576,"Pale fern leaflets in a detail from Anna Atkins’s cyanotype.","studio"),
    "press-detail": ("jpg",1200,420,"A horizontal detail of fern fronds from Anna Atkins’s cyanotype.","studio"),
    "campus-panorama": ("jpg",1200,510,"Graves Hall at Hope College, seen through trees along the front walk.","campus"),
    "campus-door": ("jpg",520,760,"The entrance and tower of Graves Hall at Hope College.","campus"),
    "scholarships": ("png",1200,304,"An illustrated framed print and museum label beside a notebook.","vector"),
    "campus-1875": ("jpg",1200,480,"Bird’s-eye drawing of early Hope College, with Van Vleck Hall among groves of trees and campus walks.","campus-archive"),
    "year-end": ("png",1200,304,"A letter, envelope and orange postage mark.","vector"),
    "milestone-1926": ("jpg",456,684,"A narrow campus walk curves past tall shade trees in Hope’s 1926 yearbook.","yearbook"),
}
HERO = {"launch":"chapel-portrait","scholarships":"work-in-detail","alumni":"campus-panorama",
        "giving-day":"campus-1875","reminder":"graves-arch","returning":"campus-door",
        "thank-you":"van-vleck-letter","impact":"campus-panorama","monthly":"milestone-1926","year-end":"year-end"}


def small(text, color=INK):
    return f'<p style="margin:0;font:700 12px/17px {SANS};letter-spacing:1.2px;text-transform:uppercase;color:{color}">{escape(text)}</p>'


def image(key, preview, width, cls=""):
    ext, w, h, alt, _ = PHOTOS[key]
    root = "../assets/" if preview else PUBLIC + "email-studio/assets/"
    return f'<img class="{cls}" src="{root}{key}.{ext}" width="{width}" height="{round(width*h/w)}" alt="{escape(alt)}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;font:normal 15px/22px {SANS};color:{NAVY};background:{PAPER}">'


def label_row(text, bg=PAPER, fg=INK, top=18, bottom=12):
    return f'<tr><td class="pad" bgcolor="{bg}" style="padding:{top}px 36px {bottom}px;background:{bg}">{small(text,fg)}</td></tr>'


def title(msg, color, emphasis, size=52, centre=False, br=True):
    sep = '<br>' if br else ' '
    alignment = 'center' if centre else 'left'
    return (f'<h1 class="headline" style="margin:0;color:{color};font:normal {size}px/{size}px {SERIF};'
            f'letter-spacing:-1.8px;text-align:{alignment}">{escape(msg["head"])}{sep}'
            f'<em style="font-weight:normal;color:{emphasis}">{escape(msg["emphasis"])}</em></h1>')


def cover(msg, preview):
    slug = msg["slug"]
    key = HERO[slug]
    deck = escape(msg.get("dek", ""))
    kicker = msg["kicker"]
    def picture(key=key, width=600, bg=PAPER):
        return f'<tr><td align="center" bgcolor="{bg}" style="padding:0;line-height:0;background:{bg}">{image(key,preview,width)}</td></tr>'
    def heading(bg=PAPER, fg=NAVY, accent=NAVY, align="left", size=52, br=True, before=26, after=24):
        return (f'<tr><td class="pad" align="{align}" bgcolor="{bg}" style="background:{bg};padding:{before}px 36px {after}px">'
                +title(msg,fg,accent,size,align=="center",br)
                +f'<p style="margin:14px 0 0;color:{fg};font:normal 18px/25px {SERIF};text-align:{align}">{deck}</p></td></tr>')
    if slug in ("launch","returning"):
        is_launch = slug=="launch"
        bg, fg, accent = (NAVY,"#ffffff",ORANGE) if is_launch else (PAPER,NAVY,"#8b361c")
        width = 270 if is_launch else 168
        text = (f'<td class="split-text" width="{600-width}" valign="middle" bgcolor="{bg}" '
                f'style="width:{(600-width)/6:.2f}%;padding:27px 18px 27px 30px;background:{bg}">'
                +small(kicker,ORANGE if is_launch else fg)+'<div style="height:17px;font-size:1px;line-height:17px">&nbsp;</div>'
                +title(msg,fg,accent,51)+f'<p style="margin:14px 0 0;font:normal 16px/23px {SERIF};color:{fg}">{deck}</p></td>')
        plate = (f'<td class="split-plate" width="{width}" valign="middle" align="center" '
                 f'style="width:{width/6:.2f}%;padding:0;line-height:0;background:{bg}">{image(key,preview,width)}</td>')
        return f'<tr><td bgcolor="{bg}"><table width="100%" {TABLE}><tr>{text+plate}</tr></table></td></tr>'
    if slug=="scholarships":
        return (label_row(kicker)+heading(PAPER,NAVY,"#8b361c",size=58,br=False,before=4,after=21)+picture()
                +label_row("Portfolio art selection  /  Anna Atkins  /  National Gallery of Art",NAVY,CREAM,8,8))
    if slug=="alumni":
        return (label_row(kicker,PAPER,NAVY,23,0)
                +heading(PAPER,NAVY,NAVY,size=62,br=False,before=7,after=22)
                +picture()
                +label_row("Graves Hall  /  Holland, Michigan",NAVY,CREAM,8,8))
    if slug=="giving-day":
        return (label_row(kicker,CREAM,"#854018",21,4)
                + f'<tr><td class="pad" bgcolor="{CREAM}" style="padding:0 36px 17px;background:{CREAM}">'
                + f'<h1 class="headline" style="margin:0;font:normal 53px/56px {SERIF};letter-spacing:-1.9px;color:{NAVY}">'
                + f'<span style="white-space:nowrap">{escape(msg["head"])}</span> '
                + f'<em style="white-space:nowrap">{escape(msg["emphasis"])}</em></h1></td></tr>')
    if slug=="reminder":
        return picture()+label_row(kicker,PAPER,INK,24,6)+heading(PAPER,NAVY,NAVY,size=49,br=False,before=2,after=17)
    if slug=="thank-you":
        return heading(PAPER,NAVY,"#964221","center",size=69,before=38,after=33)+picture()
    if slug=="impact":
        return label_row(kicker,NAVY,"#f7ae7d",24,6)+heading(NAVY,CREAM,"#ffad7c",size=57,br=False,before=4)+picture()
    if slug=="monthly":
        # A photo from the front matter faces the headline, like a yearbook frontispiece.
        return (f'<tr><td class="pad" bgcolor="{PAPER}" style="padding:20px 36px;background:{PAPER}">'
                + f'<table {TABLE} width="100%"><tr><td width="64%" valign="middle" style="width:64%;padding-right:12px">'
                + small(kicker, "#88401f")
                + f'<h1 class="headline" style="margin:15px 0 0;color:{NAVY};font:normal 60px/58px {SERIF};letter-spacing:-2px">'
                + f'{escape(msg["head"])}<br><em>{escape(msg["emphasis"])}</em></h1>'
                + f'<table {TABLE} width="32"><tr><td height="18" style="font-size:1px;line-height:18px;border-bottom:2px solid {ORANGE}">&nbsp;</td></tr></table>'
                + f'<p style="margin:12px 0 0;max-width:200px;font:italic 15px/21px {SERIF};color:{INK}">{deck}</p></td>'
                + f'<td width="36%" valign="middle" align="right" style="width:36%;line-height:0">{image(key,preview,190)}</td>'
                + '</tr></table></td></tr>')
    return label_row(kicker,PAPER,INK,26,10)+heading(PAPER,NAVY,"#8b361c",size=53,before=0,after=24)


def endplate(msg,preview):
    if msg["slug"]=="alumni":
        target=' target="_top"' if preview else ''
        return (f'<tr><td class="pad" bgcolor="{PAPER}" style="padding:24px 36px;border-top:1px solid #acb8c1">'
                +small("From the postcard collection")
                +f'<p style="margin:9px 0 15px;font:normal 21px/28px {SERIF};color:{NAVY}">By September 1909, someone had already put this view of Hope in the mail.</p>'
                +image("campus-postcard-1909",preview,212)
                +f'<p style="margin:10px 0 0;font:normal 13px/19px {SANS};color:{INK}">PCK Series · '
                +f'<a href="https://digitalcommons.calvin.edu/hh_bult_postcards/93/"{target} style="color:{NAVY}">Conrad and Dee Bult Postcard Collection</a></p></td></tr>')
    if msg["slug"]!="year-end":
        return ""
    return f'<tr><td style="font-size:0;line-height:0">{image("year-end",preview,600)}</td></tr>'


def credits(msg, preview):
    kind = PHOTOS[HERO[msg["slug"]]][4]
    if kind in ("vector", "campus-archive"):
        return ""
    style = f'font:normal 12px/18px {SANS};color:{INK};text-decoration:underline'
    href = (("../../photo/#credits" if preview else PUBLIC+"photo/#credits"))
    if kind=="yearbook":
        copy='Photograph from <em>The Milestone</em> (1926), published by Hope College’s junior class.'
        link=f'<a href="https://archive.org/details/milestone1926hope/page/n5/mode/1up" style="{style}">View the yearbook</a>'
    elif kind=="studio":
        copy='Anna Atkins, Ferns. Specimen of Cyanotype, 1840s. National Gallery of Art, 2007.15.1. Detail.'
        link=f'<a href="https://www.nga.gov/artworks/136477-ferns-specimen-cyanotype" style="{style}">Museum record and image</a>'
    else:
        name, page, treatment = ('Dimnent Memorial Chapel', 'Dimnent_Memorial_Chapel', 'Portrait crop') if kind=='chapel' else ('Graves Hall', 'Graves_Hall_at_Hope_College', 'Color edit and crop')
        if kind == "van-vleck":
            name, page, treatment = "Van Vleck Hall", "Van_Vleck_Hall_at_Hope_College", "Landscape crop"
        copy=f'{name} · MSwierenga, 2023. {treatment}.'
        link=(f'<a href="https://commons.wikimedia.org/wiki/File:{page}.jpg" style="{style}">Source</a>'
              f' · <a href="https://creativecommons.org/licenses/by-sa/4.0/" style="{style}">CC BY-SA 4.0</a>')
    target=' target="_top"' if preview else ''
    return (f'<tr><td class="pad" bgcolor="{PAPER}" style="padding:13px 36px;background:{PAPER};border-top:1px solid #b9bab0;'
            f'font:normal 12px/18px {SANS};color:{INK}">{copy} {link.replace("<a ", "<a"+target+" ")}</td></tr>')
