"""Exercise the print sheet and local privacy boundary with a two-part GPX."""
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

GPX = b"""<gpx version="1.1"><trk><name>Do not print 2025</name>
<trkseg><trkpt lat="49" lon="-120.12345"><ele>20</ele></trkpt>
<trkpt lat="49.01" lon="-120.12445"><ele>70</ele></trkpt></trkseg>
<trkseg><trkpt lat="47" lon="-121"/><trkpt lat="47.02" lon="-121"/></trkseg>
</trk></gpx>"""


def check(browser, base):
    for width in (320, 390, 1160):
        page = browser.new_page(viewport={"width": width, "height": 910})
        page.set_default_timeout(10000)
        page.route("**/assets/tool-metrics.js*", lambda r: r.fulfill(body="", content_type="text/javascript"))
        page.route("https://tile.openstreetmap.org/**", lambda r: r.abort())
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(urljoin(base, 'route-fold/'))
        page.locator('#desk').wait_for()
        assert page.inner_text('#distance') == '300 m'
        assert page.input_value('#heading') == 'Needle pairs'
        assert page.locator('#record a').first.get_attribute('href').endswith('/canopycensus/langley/')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.click('#stops button:nth-child(3)')
        assert page.inner_text('#location') == '150 m'
        page.fill('#front','30')
        page.fill('#back','30')
        assert page.inner_text('#location') == '120 m'
        page.click('#flat')
        page.check('#test')
        page.select_option('#paper','a4')
        assert page.locator('#preview svg > g').count() == 8
        with page.expect_download() as printed:
            page.click('#pdf')
        pdf = printed.value.path().read_bytes()
        assert pdf.startswith(b'%PDF-1.4') and b'/MediaBox [0 0 841.89 595.28]' in pdf
        assert pdf.endswith(b'%%EOF\n')
        page.fill('#front','400')
        assert page.is_disabled('#pdf') and page.is_disabled('#svg')
        assert not page.locator('#preview svg').count()
        requested=[]
        page.on('request',lambda r: requested.append(r.url) if r.url.startswith('http') else None)
        page.set_input_files('#gpx',dict(name='Private.gpx',mimeType='application/gpx+xml',buffer=GPX))
        page.locator('#parts').wait_for()
        assert page.inner_text('#distance') == '1.11 km'
        assert not page.is_checked('#test')
        assert not page.is_visible('#record a')
        page.fill('#title','Lake & hill')
        page.fill('#words','<img src="x"> “Ferry”')
        page.fill('#front','100')
        page.fill('#back','100')
        page.check('#reverse')
        page.check('#mono')
        assert page.inner_text('#distance') == '914 m'
        page.click('#flat')
        with page.expect_download() as printed:
            page.click('#svg')
        svg = printed.value.path().read_text()
        assert 'Lake &amp; hill' in svg and '&lt;img' in svg
        assert not any(private in svg for private in ['Do not print','-120.12345','-120.12445','Private.gpx','<img'])
        assert 'elevation at 2 of 2' in svg
        assert len(ET.fromstring(svg).findall('{*}g')) == 8
        page.select_option('#part','1')
        assert page.inner_text('#distance') == '2.22 km'
        page.set_input_files('#gpx',dict(name='Bad.gpx',mimeType='application/gpx+xml',buffer=b'<xml/>'))
        page.locator('#status').filter(has_text='previous book').wait_for()
        assert page.inner_text('#distance') == '2.22 km'
        assert not requested, requested
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        page.close()
    page = browser.new_page()
    page.route("https://tile.openstreetmap.org/**",lambda r:r.abort())
    page.goto(urljoin(base,'?region=langley&segment=362&name=Fort+to+Fort+Trail'))
    # IDs change between municipal editions. Never assume a particular
    # feature survives, but require the guarded crossover when it does.
    page.locator('#results .segment').first.wait_for()
    if page.locator('#area-note a[href*="canopycensus"]').count():
        assert 'Fort to Fort Trail' in page.inner_text('.segment-pop')
        page.locator('.segment-pop a[href*="route-fold"]').click()
        page.locator('#desk').wait_for()
        assert page.input_value('#heading') == 'Needle pairs'
    page.close()
    print("Verified folding order, GPX privacy, SVG and PDF downloads, trims and three widths.")
