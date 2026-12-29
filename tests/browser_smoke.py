"""Check real municipal GPX exports and local GPX import in Chromium."""
import json
import os
import sys
from urllib.parse import urlsplit, parse_qs
import xml.etree.ElementTree as ET
from pathlib import Path

from playwright.sync_api import sync_playwright
from fold_browser import check as check_fold

root = Path(__file__).resolve().parents[1]
gpx_ns = {"g": "http://www.topografix.com/GPX/1/1"}
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
    check_fold(browser, sys.argv[1])
    for width, region in [(1200, "vancouver"), (390, "halifax"), (360, "toronto"), (1200, "langley"),
                          (390, "surrey"), (360, "saanich"), (1200, "hamilton"),
                          (390, "kitchener"), (1200, "waterloo")]:
        page = browser.new_page(viewport={"width": width, "height": 900}, accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
        page.goto(sys.argv[1])
        assert page.locator('#ride-widgets iframe').count()==0
        if region=='vancouver':
            page.route('https://api.weather.gc.ca/collections/climate-daily/**',lambda route:route.fulfill(json={'features':[{'properties':{'LOCAL_DATE':'2026-11-24 00:00:00','CLIMATE_IDENTIFIER':'1108824','TOTAL_PRECIPITATION':18.3,'TOTAL_RAIN':None}}]}))
            page.route('https://api.weather.gc.ca/collections/citypageweather-realtime/**',lambda route:route.fulfill(json={'properties':{'name':{'en':'West Vancouver'},'forecastGroup':{'timestamp':{'en':'2026-11-26T04:00:00Z'},'forecasts':[{'period':{'textForecastName':{'en':'Tonight'}},'textSummary':{'en':'Periods of rain.'}}]}}}))
            page.route('https://api.open511.gov.bc.ca/**',lambda route:route.fulfill(json={'events':[{'status':'ACTIVE','headline':'Highway closure fixture','description':'Test road report','updated':'2026-11-26T03:00:00Z','severity':'MAJOR'}]}))
            page.locator('#ride-load').click()
            page.locator("#ride-rain").filter(has_text="18.3 mm").wait_for()
            assert 'Rain-only total not supplied' in page.locator('#ride-rain').inner_text()
            assert 'Highway closure fixture' in page.locator('#ride-roads').inner_text()
            page.route('https://www.trailforks.com/**',lambda route:route.fulfill(content_type='text/html',body='<p>Official widget fixture</p>'))
            page.locator('#ride-widget-load').click()
            assert page.locator('#ride-widgets iframe').count()==2
            assert 'rid=3009' in page.locator('#ride-widgets iframe').first.get_attribute('src')
            page.select_option('#ride-region','whistler')
            assert page.locator('#ride-widgets iframe').count()==0
            assert page.locator('#ride-rain').inner_text()==''
            page.route('https://api.open511.gov.bc.ca/**',lambda route:route.fulfill(status=503,body='Unavailable'))
            page.locator('#ride-load').click()
            page.locator("#ride-roads").filter(has_text="source is unavailable").wait_for()
        page.locator("#region").select_option(region)
        page.locator("#results .segment").first.wait_for()
        if region == "toronto":
            page.locator("#query").fill("Martin Goodman")
            page.select_option("#type", "Multi-Use Trail")
            page.locator("#results .segment").filter(has_text="Martin Goodman").first.wait_for()
            assert page.locator("#results .segment").count() >= 2
        example = {"surrey":"Bear Creek Park", "hamilton":"Red Hill Valley", "saanich":"Bare Earth",
                   "kitchener":"Iron Horse", "waterloo":"Keats Way"}.get(region)
        if example:
            page.locator("#query").fill(example)
            # Wait for the debounced filter even if an initial result already matches.
            snapshot_rows = json.loads((root / "dist/data" / (region + ".json")).read_text())["features"]
            count = sum(example.lower() in " ".join(row["properties"].get(k,"") for k in
                        ("name","street","type","surface","id")).lower() for row in snapshot_rows)
            page.locator("#summary").filter(has_text=f"{count:,} mapped segments").wait_for()
            page.locator("#results .segment").filter(has_text=example).first.wait_for()
        page.locator("#tile-notice").wait_for()
        page.unroute("https://tile.openstreetmap.org/**")
        tile = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#cadfc9"/></svg>'
        page.route("https://tile.openstreetmap.org/**", lambda route: route.fulfill(content_type="image/svg+xml", body=tile))
        page.locator("#retry-tiles").click()
        page.wait_for_selector("img.leaflet-tile-loaded")
        assert page.locator("#tile-notice").is_hidden()
        page.locator("#results .segment").nth(1).click()
        page.get_by_role("button", name="Inspect and export segment").click()
        credit = page.locator("#track-credit").inner_text()
        snapshot = json.loads((root / "dist/data" / (region + ".json")).read_text())
        assert snapshot["source"]["publisher"] in credit
        shared = page.locator("#track-credit").get_by_role("link", name="Link to this municipal segment").evaluate("a => a.href")
        assert f"region={region}&segment=" in shared
        with page.expect_download() as download:
            page.locator("#export-gpx").click()
        exported = Path(download.value.path()).read_bytes()
        xml = ET.fromstring(exported)
        description = xml.findtext("g:metadata/g:desc", namespaces=gpx_ns)
        record = description.split(" · record ")[1].split(" · ")[0]
        original = next(f for f in snapshot["features"] if f["properties"]["id"] == record)
        geometry = original["geometry"]
        lines = geometry["coordinates"] if geometry["type"] == "MultiLineString" else [geometry["coordinates"]]
        segments = xml.findall("g:trk/g:trkseg", gpx_ns)
        actual = [[[float(p.attrib["lon"]), float(p.attrib["lat"])] for p in seg] for seg in segments]
        assert actual == lines
        assert xml.findtext("g:trk/g:name", namespaces=gpx_ns) == original["properties"]["name"]
        assert page.locator("#tiles").is_checked()
        assert "Unavailable" in page.locator("#gpx-facts").inner_text()
        with page.expect_download() as download:
            page.locator("#export-track").click()
        geo = json.loads(Path(download.value.path()).read_bytes())
        assert [f["geometry"]["coordinates"] for f in geo["features"]] == lines
        assert all(f["properties"]["source_record"] == record for f in geo["features"])
        status = original["properties"].get("status")
        if status:
            assert status in description and status in credit
            assert geo["features"][0]["properties"]["published_status"] == status
        assert parse_qs(urlsplit(page.url).query) == parse_qs(urlsplit(shared).query)
        page.goto("about:blank")
        page.goto(shared)
        page.get_by_role("button", name="Inspect and export segment").click()
        assert "record " + record + " ·" in page.locator("#track-credit").inner_text()
        page.select_option("#region", "langley" if region != "langley" else "vancouver")
        assert page.locator("#gpx-output").is_hidden()
        assert "segment=" not in page.url
        public_address = page.url
        page.locator("#gpx-file").set_input_files({"name":"roundtrip.gpx", "mimeType":"application/gpx+xml", "buffer":exported})
        page.locator("#gpx-output").wait_for()
        assert page.locator("#track-credit").is_hidden() and page.locator("#export-gpx").is_hidden()
        assert original["properties"]["name"] in page.locator("#gpx-status").text_content()
        assert page.url == public_address
        assert page.locator("#tiles").is_disabled() and not page.locator("#map .leaflet-tile").count()
        page.locator("#gpx-file").set_input_files({"name":"bad.gpx", "mimeType":"application/gpx+xml", "buffer":b"bad"})
        page.locator("#gpx-status").filter(has_text="still refer to").wait_for()
        assert original["properties"]["name"] in page.locator("#gpx-status").text_content()
        page.locator("#clear").click()
        assert not page.locator("#gpx-facts").text_content()
        assert not page.locator("#recorded-grades").text_content()
        page.goto(shared.replace("&name=", "&name=changed-"))
        page.locator("#summary").filter(has_text="unavailable in this snapshot").wait_for()
        assert page.locator(".segment-pop").count() == 0
        assert page.locator("#tiles").is_checked()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if region == "toronto":
            # Exercise the three actions in one turn, then let the 140 ms
            # search debounce expire. A stale render used to close this popup.
            page.evaluate("""async () => {
                const query = document.querySelector('#query'), type = document.querySelector('#type');
                query.value = 'Martin Goodman';
                query.dispatchEvent(new Event('input'));
                type.value = 'Multi-Use Trail';
                type.dispatchEvent(new Event('change'));
                document.querySelector('#results .segment').click();
                await new Promise(resolve => setTimeout(resolve, 250));
            }""")
            assert page.get_by_role("button", name="Inspect and export segment").is_visible()
        if region == "halifax":
            page.locator('#area-note a[href="./areas/#can-bics"]').click()
            assert page.locator('#can-bics tbody tr').count() == 9
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator('#can-bics a[href="./halifax/#can-bics"]').click()
            assert "−14.2" in page.locator("#can-bics").inner_text()
            page.locator("#can-bics summary").click()
            assert page.locator("#can-bics code").is_visible()
        page.goto(sys.argv[1]+"areas/"+region+"/")
        assert page.locator("#can-bics dd").count() == 3
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('a[href*="segment="]').first.click()
        page.locator(".segment-pop").wait_for()
        before = page.locator("#summary").inner_text()
        page.click("#limit-map")
        assert page.locator("#clear-map").is_visible()
        assert page.locator("#summary").inner_text() != before
        page.click("#clear-map")
        assert page.locator("#summary").inner_text() == before
        assert not errors, errors
        page.close()
print("Verified municipal source geometry, attribution, GPX/GeoJSON export and local GPX round trips in all municipal layers.")
