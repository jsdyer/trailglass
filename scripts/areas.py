"""Build crawlable, dated area guides and direct links to real municipal segments."""
from collections import Counter
import canbics
from html import escape
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

BASE = "https://coolcode.ca/trailglass/"
EXAMPLES = {
    "vancouver": ["Central Valley", "Seaside", "Adanac"],
    "langley": ["Derby Hills", "Fort", "Yorkson"],
    "toronto": ["Martin Goodman", "Bloor", "Don"],
    "halifax": ["Chain of Lakes", "Mainland", "Dartmouth"],
    "surrey": ["Bear Creek Park", "Clayton Park", "Hazelgrove Park"],
    "hamilton": ["Red Hill Valley", "Gage Park", "Lake Ontario Waterfront"],
    "kitchener": ["Iron Horse", "Walter Bean", "Dominic Cardillo"],
    "waterloo": ["Keats Way", "University Ave", "Laurelwood"],
    "saanich": ["Bare Earth", "Asphalt", "Crushed Gravel"],
}
NOTES = {
    "vancouver": "Explore city bikeways by route, street, facility type and reported surface.",
    "langley": "Search named Township trails. Permitted activities vary along the network.",
    "toronto": "Search streets and endpoints. A segment can match either of two reported facility types.",
    "halifax": "Suggested routes appear as dashed lines. Turn them off to focus on other published infrastructure.",
}


def link(url, text):
    return f'<a href="{escape(url, quote=True)}">{escape(text)}</a>'


def page(dist, path, title, description, body):
    prefix = "../../" if path.count("/") > 1 else "../"
    target = dist / path
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_text(f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Trailglass</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{BASE}{path}"><link rel="stylesheet" href="{prefix}style.css?v=canbics1"><script defer src="/assets/tool-finder.js" referrerpolicy="no-referrer"></script>
</head>
<body><main class="wrap area-guide"><nav>{link(prefix, "Trailglass map")} · {link(prefix+"areas/", "All areas")} · {link("/", "CoolCode")}</nav>
<h1>{escape(title)}</h1><p>{escape(description)}</p>{body}
<p>Each line represents a mapped segment. A route may contain many segments, and lines may overlap. Check local signs, permissions and closures before travelling.</p>
</main></body></html>''', encoding="utf-8")


def examples(key, features):
    selected = {}
    for term in EXAMPLES[key]:
        for feature in features:
            p = feature["properties"]
            if term.lower() in " ".join(p.get(k, "") for k in ("name", "street", "surface")).lower():
                selected[p["id"]] = p
                break
    for feature in features:
        if len(selected) >= 3:
            break
        p = feature["properties"]
        selected.setdefault(p["id"], p)
    return selected.values()


def publish(dist, layers):
    cards = []
    urls = ["areas/", "route-fold/"]
    for key, data in sorted(layers.items(), key=lambda pair: pair[1]["source"]["name"]):
        source = data["source"]
        features = data["features"]
        name = source["name"]
        path = f"areas/{key}/"
        urls.append(path)
        note = source.get("note") or NOTES[key]
        count = f"{len(features):,} mapped segments"
        cards.append(f'<li><h2>{link("./"+key+"/", name)}</h2><p>{count}</p><p>{escape(note)}</p>'
                     + link("../?region="+key+"#map-title", "Open "+name+" map") + '</li>')
        body = '<p>' + link("../../?region="+key+"#map-title", "Explore the full "+name+" map") + '</p>'
        if key in canbics.OBSERVATIONS:
            body += '<p>' + link("#can-bics", "Cycling comfort in 2022 and 2024 · Can-BICS") + '</p>'
        body += '<h2>Try a mapped segment</h2><ul>'
        for p in examples(key, features):
            url = "../../?" + urlencode(dict(region=key, segment=p["id"], name=p["name"])) + "#map-title"
            detail = " · ".join(filter(None, (p.get("street"), p["type"], p.get("surface"), p.get("status"))))
            body += f'<li>{link(url,p["name"])} · {escape(detail)}</li>'
        body += '</ul><p>Choose <strong>Inspect and export segment</strong> on the map to check its length and download a GPX.</p>'
        for field, heading in (("type", "Facility types"), ("surface", "Reported surfaces")):
            counts = Counter(label for f in features for label in (f["properties"].get(field+"s") or [f["properties"].get(field)]) if label)
            if counts:
                body += f'<h2>{heading}</h2><ul>' + ''.join(f'<li>{escape(k)} · {n:,} segments</li>' for k,n in counts.most_common(8)) + '</ul>'
        body += '<p>Each list shows up to eight common labels. A segment can have several labels or none.</p>'
        updated = 'Source updated '+source["updated"]+'. ' if source.get("updated") else ''
        body += '<h2>Municipal source</h2><p>' + link(source["link"], source["title"]) + ' · ' + updated
        body += 'Snapshot retrieved '+source["retrieved"][:10]+'. '+link(source["license_link"], source["license"])+'.</p>'
        body += canbics.area(key, name)
        page(dist, path, name+" municipal routes and GPX downloads", f"{count}. {note}", body)
    comparison = canbics.comparison(layers)
    jump = '<p>' + link("#can-bics", "Compare cycling comfort in 2022 and 2024 · Can-BICS") + '</p>' if comparison else ''
    page(dist, "areas/", "Municipal trail and cycling maps", "Choose an area to see its source date, common facilities and example segments. Each example opens directly on the map.",
         jump+'<ul class="area-cards">'+''.join(cards)+'</ul>'+comparison)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in urls:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = BASE + path
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(dist / "sitemap.xml", encoding="utf-8", xml_declaration=True)
