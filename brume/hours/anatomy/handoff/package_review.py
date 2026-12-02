"""Create a shareable review ZIP from a checked-out BRUME edition, keeping source files exact."""
import argparse
from html import unescape, escape
from pathlib import Path
import re
from urllib.parse import urlsplit, urlunsplit
import zipfile

ROOT = Path(__file__).resolve().parents[4]
BRUME = ROOT/'brume'
STUDIO = BRUME/'hours/studio'

LAUNCHER = """from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parent))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        url = f"http://127.0.0.1:{server.server_port}/brume/hours/studio/"
        print("BRUME review:", url, flush=True)
        print("Close this terminal or press Ctrl+C when finished.", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
"""

def local_entry():
    page = (STUDIO/'index.html').read_text()
    def explicit_link(match):
        value = urlsplit(unescape(match.group(1)))
        if value.scheme or value.netloc:
            return match.group(0)
        if not value.path and value.fragment:
            return 'href="../../../Open-BRUME.html#'+escape(value.fragment,quote=True)+'"'
        path = value.path
        if path and (STUDIO/path).is_dir():
            path = path.rstrip('/')+'/index.html'
        return 'href="'+escape(urlunsplit(('', '', path, value.query, value.fragment)), quote=True)+'"'
    page = re.sub(r'href="([^"]*)"', explicit_link, page)
    return page.replace('<head>','<head>\n  <base href="brume/hours/studio/">',1)

def bundle(out):
    if out.resolve().is_relative_to(BRUME):
        raise ValueError('Choose a destination outside the BRUME source tree.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for folder in [BRUME,ROOT/'assets/fonts']:
            for p in sorted(folder.rglob('*')):
                if p.is_file() and not any(part.startswith('.') or part=='__pycache__' for part in p.relative_to(ROOT).parts):
                    z.write(p, p.relative_to(ROOT))
        z.writestr('Open-BRUME.html',local_entry())
        z.writestr('preview.py',LAUNCHER)
        z.writestr('index.html','<!doctype html><html lang="en"><meta charset="utf-8"><title>BRUME review</title><h1>BRUME</h1><p><a href="Open-BRUME.html">Open the campaign case study</a></p><p><a href="https://jocelyn-martinez-ui.github.io/">Jocelyn Martinez’s live portfolio</a></p></html>')
        z.writestr('READ-ME.txt',"""BRUME — The Anatomy of Light
Jocelyn Martinez · Borrowed Hours campaign review

1. Extract the whole ZIP before opening any file.
2. Double-click Open-BRUME.html for the visual case study, or open the print-ready
   excerpt at brume/hours/anatomy/selected-work/brume-selected-work.pdf.
3. For the full interactive website, run "python3 preview.py" from this folder
   (on Windows with Python installed, "py preview.py"). Your browser opens the
   local review. This supports linked directory routes and the PNG canvas download.
   Some browsers restrict these features when opening an HTML file directly.
4. The production handoff is brume/hours/anatomy/handoff/index.html. It links the
   inventory, audit, tests and source files. Each channel includes its own builder.
   The full Git history and review discussion live in GitHub pull request 20.
""")
    with zipfile.ZipFile(out) as z:
        if z.testzip(): raise RuntimeError('ZIP integrity check failed.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    bundle(parser.parse_args().output)
