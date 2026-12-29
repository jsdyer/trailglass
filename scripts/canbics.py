"""A fixed set of published observations, independent of weekly municipal extracts."""
from decimal import Decimal
from html import escape

DATASET = "https://summit.sfu.ca/item/39991"
WORKBOOK = "https://summit.sfu.ca/_flysystem/fedora/2025-11/canbics-supplementary_change_by_city.xlsx"
PROJECT = "https://chatrlab.ca/projects/can-bics-english/"
ATLAS = "https://www.arcgis.com/home/item.html?id=efaf04c6e3914c059bfb7298e784a89c"
REVISION = "https://www.arcgis.com/home/item.html?id=fc6b6606a7f74abb9d6f53e7573659f5"

# SFU, change_cities, 16 October 2025. Key by census subdivision, never by name.
# Trailglass ID -> (2021 CSDUID, 2022 weighted km, 2024 weighted km).
OBSERVATIONS = {
    "halifax": (1209034, "429.4", "415.2"),
    "hamilton": (3525005, "458.5", "490.4"),
    "kitchener": (3530013, "399.9", "468.2"),
    "langley": (5915001, "493.4", "590.2"),
    "saanich": (5917021, "201.3", "223.8"),
    "surrey": (5915004, "1468.7", "1553.1"),
    "toronto": (3520005, "1137.3", "1277.4"),
    "vancouver": (5915022, "514.7", "517.4"),
    "waterloo": (3530016, "419.0", "486.6"),
}


def values(key):
    uid, start, end = OBSERVATIONS[key]
    a, b = Decimal(start), Decimal(end)
    change = format(b - a, "+,.1f").replace("-", "−") if b != a else "0.0"
    return uid, format(a, ",.1f"), format(b, ",.1f"), change


def sources():
    return f"""<details><summary>How the weights work and where to check them</summary>
<p>Can-BICS groups cycling facilities by expected comfort. Each kilometre of a high-comfort facility
such as a separated cycle track counts three times, a medium-comfort shared path twice and a
low-comfort painted lane once. Facilities outside the classification are excluded.</p>
<p>For example, if a mapped kilometre changes from a painted lane to a separated cycle track,
its weight rises from 1 to 3. The route is still one kilometre long.</p>
<p>Both years use 2021 census subdivision boundaries. Find the subdivision ID in
<code>change_cities</code> in the <a href="{WORKBOOK}">SFU workbook (XLSX)</a>.
The difference is the 2024 weighted length minus the 2022 weighted length.
The authors recommend studying changes across groups of cities because individual records can contain errors.</p>
</details><p class="bics-credit"><a href="{DATASET}">Meghan Winters, Colin Ferster and Karen Laberee (2025)</a> ·
<a href="{PROJECT}">CHATR Lab, Can-BICS</a> ·
© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>.</p>
<p class="bics-map">Open <a href="{ATLAS}">Can-BICS National Data</a> and choose <strong>Layers</strong>
to switch between January 2022, 2024 and 2026. The published city comparison ends in 2024.</p>"""


def note():
    return """<p>These figures combine mapped cycling distance and comfort. Changes can reflect
construction, edits to OpenStreetMap or a change in classification. They cannot tell you how many kilometres
a city built or removed.</p>"""


def atlantic():
    return f"""<p class="bics-note"><strong>Halifax</strong> · The <a href="{REVISION}">revised 2024 network</a>
corrects an export error in parts of Atlantic Canada. The release note does not specify whether
Halifax was affected. The figures here follow the published workbook.</p>"""


def area(key, name):
    if key not in OBSERVATIONS:
        return ""
    uid, start, end, change = values(key)
    return f"""<section class="bics" id="can-bics" aria-labelledby="bics-title">
<p class="eyebrow">Can-BICS · Census subdivision {uid}</p>
<h2 id="bics-title">Cycling comfort in {escape(name)}</h2>
<p>Weighted kilometres of mapped cycling infrastructure</p>
<dl><div><dt>2022</dt><dd>{start}</dd></div><div><dt>2024</dt><dd>{end}</dd></div>
<div><dt>Change</dt><dd>{change}</dd></div></dl>
{note()}{atlantic() if key == 'halifax' else ''}
<p><a href="../#can-bics">Compare municipalities</a></p>{sources()}</section>"""


def comparison(layers):
    rows = []
    for key in sorted(layers, key=lambda k: layers[k]["source"]["name"]):
        if key not in OBSERVATIONS:
            continue
        name = escape(layers[key]["source"]["name"])
        uid, start, end, change = values(key)
        rows.append(f'<tr><th scope="row"><a href="./{key}/#can-bics">{name}</a>'
                    f'<small>{uid}</small></th><td>{start}</td><td>{end}</td><td>{change}</td></tr>')
    if not rows:
        return ""
    return f"""<section class="bics" id="can-bics" aria-labelledby="bics-title">
<p class="eyebrow">Can-BICS · 2022 to 2024</p>
<h2 id="bics-title">How did cycling infrastructure change on the map?</h2>
{note()}
<p>Read across each row. The size of each municipality and how fully it was mapped also affect the totals.</p>
<table><caption>Comfort-weighted kilometres by census subdivision</caption>
<thead><tr><th scope="col">Area</th><th scope="col">2022</th><th scope="col">2024</th>
<th scope="col">Change</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
{atlantic() if 'halifax' in layers else ''}{sources()}</section>"""
