"""Verify source integrity, export the send sheet and build the distribution ZIP."""
import csv
import hashlib
import json
from PIL import Image
from html import unescape
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT/"manifest.json").read_text())
PUB = "https://jocelyn-martinez-ui.github.io/hope-college/"


class Elements(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(markup)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    def select(self, tag):
        return [attrs for item,attrs in self.tags if item == tag]


def csv_file(path, rows):
    with path.open("w",newline="",encoding="utf-8") as handle:
        writer = csv.DictWriter(handle,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def check_message(msg):
    slug = msg["slug"]
    source = (ROOT/msg["html"]).read_text()
    rendering = (ROOT/msg["preview"]).read_text()
    plain = (ROOT/msg["text"]).read_text()
    page, preview = Elements(source), Elements(rendering)
    assert len(page.select("h1")) == len(preview.select("h1")) == 1
    assert msg["preheader"] in unescape(source) and msg["preheader"] in plain
    assert all(tag not in [t for t,a in page.tags] for tag in ("script","iframe","form","input","svg"))
    assert all(a.get("role")=="presentation" for a in page.select("table"))
    assert "<!--[if mso]>" in source and 'width="600"' in source and "(max-width:480px)" in source
    for field in ["{{ first_name|default:'friend' }}","{{ organization.full_address }}","{% unsubscribe_link %}","{% manage_preferences_link %}"]:
        assert field in source and field in plain and field not in rendering
    assert "Dear Robin," in rendering and "Independent Hope College portfolio specimen" in source
    mail_html = (ROOT/msg["mailchimp_html"]).read_text()
    mail_text = (ROOT/msg["mailchimp_text"]).read_text()
    for content, address in [(mail_html, "*|HTML:LIST_ADDRESS_HTML|*"), (mail_text, "*|LIST:ADDRESSLINE|*")]:
        assert all(tag in content for tag in ["*|FNAME|*", "*|UNSUB|*", "*|UPDATE_PROFILE|*", address])
        assert "{{" not in content and "{%" not in content
    assert msg["url"] in [a.get("href") for a in Elements(mail_html).select("a")] and msg["url"] in mail_text
    img, img_preview = page.select("img")[0],preview.select("img")[0]
    assert img["src"] == PUB+"email-studio/"+msg["image"] and img["alt"]
    assert (ROOT/msg["preview"]).parent.joinpath(img_preview["src"]).resolve()==(ROOT/msg["image"]).resolve()
    with Image.open(ROOT/msg["image"]) as plate:
        width, height = plate.size
        assert abs(round(int(img["width"])*height/width)-int(img["height"]))<=1
        image_spec = f"{width} x {height} {plate.format}"
        plate.verify()
    assert msg["url"] in [a.get("href") for a in page.select("a")] and msg["url"] in plain
    url=urlsplit(msg["url"])
    assert url.scheme=="https" and url.netloc=="jocelyn-martinez-ui.github.io" and url.path.startswith("/hope-college/giving/")
    utm=parse_qs(url.query)
    assert [utm[k][0] for k in ["utm_source","utm_medium","utm_campaign"]]==["philanthropy_email","email","room_to_learn"]
    assert utm["utm_content"]==[slug.replace("-","_")+"_primary"]
    for link in preview.select("a"):
        dest=urlsplit(link["href"])
        if dest.netloc:
            continue
        target=(ROOT/msg["preview"]).parent.joinpath(dest.path)
        if dest.path.startswith("../../giving") and not (ROOT.parent/"giving").exists():
            continue  # The standalone kit points to the published microsite.
        if target.is_dir():
            target=target/"index.html"
        assert target.is_file(), target
        if dest.fragment:
            assert 'id="'+dest.fragment+'"' in target.read_text(), (target,dest.fragment)
    assert (ROOT/"modules/institutional-footer.html").is_file()
    return {"message":slug,"html_bytes":len(source.encode()),"header_export":image_spec,
            "html_text_cta_parity":"pass","mailchimp_fields_and_destination":"pass","h1_alt_preheader":"pass","consent_and_personalization_tags":"pass",
            "utm_and_route":"pass","local_preview_links":"pass","fluid_layout_and_outlook_fallback":"pass",
            "responsive_markup":"480 px media query and fluid container verified",
            "native_devices":"Not tested",
            "inbox_clients":"Separate native client testing pending"}


def publish():
    assert len(DATA)==10 and len({x["slug"] for x in DATA})==10
    qa=[check_message(m) for m in DATA]
    csv_file(ROOT/"qa.csv",qa)
    csv_file(ROOT/"send-sheet.csv",[{k:m[k] for k in ["slug","title","subject","preheader","audience","objective","eligibility","schedule","stream","measurement","cta","url","html","text","mailchimp_html","mailchimp_text"]} for m in DATA])
    target=ROOT/"email-kit.zip"
    entries=[]
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path==target or "__pycache__" in path.parts or path.name.startswith("."):
            continue
        relative=path.relative_to(ROOT).as_posix()
        value=path.read_bytes()
        if relative.startswith("previews/"):
            value=value.replace(b'href="../../photo/',('href="'+PUB+'photo/').encode())
            value=value.replace(b'href="../../giving/',('href="'+PUB+'giving/').encode())
        if relative in ["index.html","handoff.html","preferences.html"]:
            value=value.replace(b'href="../operations/',('href="'+PUB+'operations/').encode())
            value=value.replace(b'href="../"',('href="'+PUB+'"').encode())
            value=value.replace(b'href="./"',b'href="index.html"')
            value=value.replace(b'href="email-kit.zip"',('href="'+PUB+'email-studio/email-kit.zip"').encode())
        entries.append((relative,value))
    digests="".join(hashlib.sha256(data).hexdigest()+"  "+name+"\n" for name,data in entries)
    entries.append(("SHA256.txt",digests.encode()))
    with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for name,data in entries:
            info=zipfile.ZipInfo(name,date_time=(2026,12,2,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,data)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for name,data in entries:
            assert archive.read(name)==data
    print(f"{len(qa)} email sources pass; {len(entries)} files in {target.name}; {target.stat().st_size:,} bytes.")


if __name__ == "__main__":
    publish()
