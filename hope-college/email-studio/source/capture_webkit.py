"""Capture HTML proofs on Linux with WebKitGTK 4.1 and an active GTK display.

Run with system Python 3, PyGObject GTK 3 and libwebkit2gtk-4.1. Supply the
output directory for three screenshots and browser-checks.csv. Use GDK_SCALE=2
for double-resolution proofs. The screen must fit the largest preview window.
"""
import csv
import ctypes
import json
from pathlib import Path
import sys
import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, GLib, Gtk
from gi._gi import pygobject_new_full

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(sys.argv[1])
OUTPUT.mkdir(exist_ok=True, parents=True)
webkit = ctypes.CDLL('libwebkit2gtk-4.1.so.0')
webkit.webkit_web_view_new.restype = ctypes.c_void_p
webkit.webkit_web_view_load_uri.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
webkit.webkit_web_view_run_javascript.argtypes = [ctypes.c_void_p, ctypes.c_char_p] + [ctypes.c_void_p] * 3
view = pygobject_new_full(webkit.webkit_web_view_new(), False)
window = Gtk.Window()
window.set_decorated(False)
window.add(view)
window.show_all()
rows = []
failures = []
proofs = {('launch', 600), ('alumni', 375), ('thank-you', 375)}
messages = json.loads((ROOT/'manifest.json').read_text())
queue = [(m['slug'], w) for m in messages for w in (320, 375, 600, 768)]
current = None
probe = b'''document.title=JSON.stringify({
 width:innerWidth, layout:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth),
 images:[...document.images].every(i=>i.complete&&i.naturalWidth>0),
 title:!!document.querySelector('h1')?.textContent,
 links:[...document.links].filter(a=>a.getBoundingClientRect().width>0).length
})'''


def load_next():
    global current
    if not queue:
        Gtk.main_quit()
        return False
    current = queue.pop(0)
    slug, width = current
    window.resize(width, 830)
    uri = (ROOT/'previews'/f'{slug}.html').as_uri()
    webkit.webkit_web_view_load_uri(hash(view), f'{uri}?proof={width}'.encode())
    return False


def inspect():
    webkit.webkit_web_view_run_javascript(hash(view), probe, None, None, None)
    return False


def loaded(_view, phase):
    if int(phase) == 3:
        GLib.timeout_add(180, inspect)


def recorded(_view, _property):
    title = view.get_property('title') or ''
    if not title.startswith('{'):
        return
    state = json.loads(title)
    slug, width = current
    if not (state['width'] == width and state['layout'] <= width and state['images']
            and state['title'] and state['links'] >= 3):
        failures.append((current, state))
    rows.append(dict(message=slug, viewport_px=width, browser='WebKitGTK 4.1',
                     all_images_decoded=state['images'], content_width_px=state['layout'],
                     live_heading=state['title'], visible_links=state['links']))
    if current in proofs:
        win = window.get_window()
        frame = Gdk.pixbuf_get_from_window(win, 0, 0, width, 830)
        frame.savev(str(OUTPUT/f'{slug}-{width}.png'), 'png', [], [])
    GLib.idle_add(load_next)


view.connect('load-changed', loaded)
view.connect('notify::title', recorded)
GLib.idle_add(load_next)
GLib.timeout_add_seconds(60, lambda: (Gtk.main_quit(),False)[1])
Gtk.main()
if queue or len(rows) != 40 or failures:
    raise SystemExit(f'Incomplete render checks: {len(rows)}/40, {failures}')
with (OUTPUT/'browser-checks.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f'{len(rows)} WebKitGTK viewport checks passed.')
