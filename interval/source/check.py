"""Playwright regression walkthrough. Run from the repository root.
Set CHROMIUM to use an installed browser in place of Playwright's own.
"""
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(('127.0.0.1', 0), Quiet)
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/interval'
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    page = browser.new_page(viewport={'width': 1280, 'height': 850})
    page.set_default_timeout(4500)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
    loc = page.locator
    def enter(selector):
        loc(selector).first.press('Enter')
    def action(name):
        enter('[data-action="'+name+'"]')
    def open_page(path):
        page.goto(url+path)
        page.evaluate('document.fonts.ready')
    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), page.url

    open_page('.html')
    page.keyboard.press('Tab')
    assert loc('.skip').evaluate('e=>e===document.activeElement')
    page.keyboard.press('Enter')
    loc('#sheet-gap').press('Home')
    expect(loc('#gap-reading')).to_have_text('0 mm')
    loc('#sheet-gap').press('End')
    expect(loc('#gap-reading')).to_have_text('24 mm')
    page.set_viewport_size({'width':390,'height':844})
    expect(loc('#chapter-links')).to_be_hidden()
    enter('#index-toggle')
    expect(loc('#chapter-links')).to_be_visible()
    enter('#index-toggle')
    page.set_viewport_size({'width':1280,'height':850})
    expect(loc('#chapter-links')).to_be_visible()
    loc('#registration').press('Home')
    expect(loc('#registration-reading')).to_have_text('0%')
    assert loc('#registration-art circle').evaluate_all("els => els.every(el => Number(el.getAttribute('cx')) === 0)")
    loc('#registration').press('End')
    enter('[data-plate="7"]')
    expect(loc('#reader-title')).to_have_text('After the signal')
    expect(loc('#reader-vector')).to_be_visible()
    page.keyboard.press('ArrowRight')
    expect(loc('#reader-pdf')).to_have_attribute('href', url+'/downloads/INTERVAL-Afterimage.pdf#page=2')
    page.keyboard.press('Escape')
    enter('#festival-sheets summary')
    enter('[data-plate="1"]')
    expect(loc('.plate-reader')).to_be_visible()
    page.keyboard.press('ArrowRight')
    expect(loc('#reader-pdf')).to_have_attribute('href', url+'/downloads/INTERVAL-Campaign-Posters.pdf#page=2')
    expect(loc('#reader-title')).to_have_text('Rest')
    expect(loc('#reader-note')).to_contain_text('session title')
    page.keyboard.press('Escape')
    expect(loc('[data-plate="1"]')).to_be_focused()
    for i in range(7):
        key = loc('.keys button').nth(i)
        key.press('Enter')
        assert key.get_attribute('aria-pressed')=='true'
        assert loc('#field circle').count() > 0
    loc('#phase').press('ArrowRight')
    assert loc('#phase').input_value()=='45'
    enter('#play')
    page.wait_for_function("document.querySelector('#phase').value !== '45'")
    enter('#play')
    assert loc('#play').inner_text()=='Play score'
    page.emulate_media(reduced_motion='reduce')
    expect(loc('#play')).to_have_text('Next phase')
    enter('#play')
    value=loc('#phase').input_value()
    page.wait_for_timeout(150)
    assert loc('#phase').input_value()==value
    enter('[data-change-session]')
    assert loc('[data-break-value]').inner_text()=='45'
    enter('[data-primary-sample]')
    loc('.break-duration').wait_for()
    expect(loc('.break-duration')).to_contain_text('45')
    assert not page.evaluate("localStorage.getItem('interval-plan-v1')")
    print('PASS  Scores, reduced motion, keyboard and linked example')

    open_page('/index.html')
    enter('[data-day=Sunday]')
    loc('#seated-filter').check()
    assert loc('.session-row').count()==3
    loc('#seated-filter').uncheck()
    loc('#experience-filter').select_option('Amplified')
    assert loc('.session-row').count()==1
    loc('#session-search').fill('xxxx')
    assert loc('.session-row').count()==0
    action('clear-filters')
    assert loc('.session-row').count()==4
    enter('[data-day=Saturday]')
    enter('.visit-window summary')
    loc('#leaving-time').fill('10:00')
    enter('#window-form button')
    assert loc('#window-error').is_visible()
    loc('#leaving-time').fill('12:00')
    enter('#window-form button')
    assert loc('.session-row').count()==1
    action('clear-window')
    enter('[data-id=deep-listening]')
    enter('[data-id=objects-in-motion]')
    assert loc('dialog').is_visible()
    assert loc('dialog [autofocus]').evaluate('e=>e===document.activeElement')
    page.keyboard.press('Escape')
    assert loc('[data-id=objects-in-motion]').evaluate('e=>e===document.activeElement')
    enter('[data-id=objects-in-motion]')
    action('replace')
    assert loc('[data-action=remove]').get_attribute('data-id')=='objects-in-motion'
    action('undo')
    assert loc('[data-action=remove]').get_attribute('data-id')=='deep-listening'
    enter('[data-id=objects-in-motion]')
    action('replace')
    enter('[data-id=tape-as-landscape]')
    enter('[data-nav=plan]')
    loc('#break-preference').select_option('30')
    assert '20' in loc('.break-duration').inner_text()
    enter('.break-options a')
    action('use-alternative')
    expect(loc('.break-duration')).to_contain_text('45')
    page.reload()
    expect(loc('.break-duration')).to_contain_text('45')
    print('PASS  Day, format, seating, time, search, conflicts, Undo, breaks and persistence')

    enter('a[href="#review"]')
    enter('#pass-form button')
    assert loc('#consent-error').is_visible()
    loc('#pass-name').fill('A listener')
    loc('#demo-consent').check()
    enter('#pass-form button')
    assert loc('.pass-name h2').inner_text()=='A listener'
    with page.expect_download() as download:
        action('download-plan')
    assert 'Tape as landscape' in download.value.path().read_text()
    page.emulate_media(media='print')
    assert not loc('.masthead').is_visible() and loc('.sample-pass').is_visible()
    page.emulate_media(media='screen')
    enter('.pass-room')
    assert loc('.room-heading h1').inner_text()=='Listening room'
    enter('[data-nav=plan]')
    action('remove')
    assert page.evaluate("JSON.parse(localStorage.getItem('interval-plan-v1')).pass===null")
    enter('[data-nav=access]')
    action('large-text')
    page.set_viewport_size({'width':320,'height':740})
    fits()
    enter('[data-nav=programme]')
    loc('#session-search').wait_for()
    fits()
    enter('a[href="#session/between-the-notes"]')
    action('interest')
    fits()
    print('PASS  Pass validation, download, print styling, room links, invalidation and large type')

    open_page('/guide.html')
    enter('#next-spread')
    loc('[data-spread="1"]').wait_for()
    loc('#page-select').select_option('7')
    loc('#page-7').wait_for()
    enter('#previous-spread')
    loc('#page-4').wait_for()
    open_page('/identity.html')
    assert loc('#motion-toggle').is_disabled()
    enter('#sample-add')
    assert loc('#sample-add').get_attribute('aria-pressed')=='true'
    open_page('/screens.html')
    enter('[data-size=mobile]')
    for i in range(8):
        loc('#study-scene').select_option(index=i)
        page.wait_for_function("document.querySelector('iframe').contentDocument?.querySelector('main h1') && document.querySelector('iframe').contentWindow.location.href === document.querySelector('iframe').src")
    print('PASS  Spread reader, motion preference, component states and eight embedded routes')
    for path in ['.html','/index.html','/screens.html','/identity.html','/guide.html','/visitor-note.html','/directions.html']:
        open_page(path)
        page.evaluate("""async()=>{await Promise.all([...document.images].map(img=>{
            img.loading='eager';return img.decode()}))}""")
        assert not loc('img:not([alt]),iframe:not([title])').count()
        assert loc('h1').count()==1
        for width in [320,390,768,1024,1440]:
            page.set_viewport_size({'width':width,'height':850})
            fits()
    assert not errors, errors
    print('PASS  Image decoding, headings, frame titles, page widths and network checks')
    browser.close()
server.shutdown()
