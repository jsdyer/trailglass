# Trailglass

A static map and private GPX inspector for municipal routes across nine municipalities in British Columbia, Ontario and Nova Scotia. Search by route, street, type, surface or record ID. Halifax suggested routes use an orange dashed line and have a toggle. Select a result to fit the map to that segment.

## Inspect and download mapped segments

<!-- coolcode:guide -->
Browse nine municipal guides for example segments. Try Bear Creek Park in Surrey, Red Hill Valley in Hamilton or Iron Horse in Kitchener. In Saanich, choose a surface, zoom to a neighbourhood and select **Search this map area**. Waterloo adds cycling streets such as Keats Way.
Compare mapped cycling comfort in the nine area guides. Halifax went from 429.4 to 415.2 weighted km in the Can-BICS study. Mapping and classification can change the figure even when a route stays in place.

Try Martin Goodman in Toronto and filter to multi-use trails. Select a municipal segment or open a local GPX to inspect distance, recorded elevations and steep sections. You can explicitly send up to 100 sampled coordinates for a separate Open-Meteo terrain profile. The roughly 90 m terrain model does not replace recorded elevations and can miss bridges, tunnels and small climbs.
For BC riding regions, **Before you ride** loads recent ECCC station precipitation, dated regional forecasts and DriveBC road events. Trailforks status and report widgets load separately when requested.

Make a Route Fold pocket booklet for the 300 m Fort to Fort tree hunt in Langley. Trim 30 m from each end to move the third stop from 150 m to 120 m. Compare the six prompts with Canopy Census. Look from the signed public trail and check current closures. The inventory does not grant access to adjacent land.
<!-- /coolcode:guide -->

[Fort to Fort Trail · December 18 link](https://coolcode.ca/trailglass/?region=langley&segment=362&name=Fort+to+Fort+Trail#map-title) pairs with a [Canopy Census tree hunt](https://coolcode.ca/canopycensus/langley/). The [Township’s self-guided nature tour](https://web-docs.tol.ca/docs/neighbourhood-nature-tour.pdf) lists this public trail at stop 3. The activity uses one mapped section of the longer trail. Check signs and closures on site. The Township reassigned record 362 to Telegraph Trail in the December 22 snapshot. The original named link still selects the Fort to Fort geometry using its reviewed endpoints and interior bends when its ID changes. Recheck the official tour and the Canopy Census snapshot before changing those checks.

Try [Derby Hills Trail in Langley](https://coolcode.ca/trailglass/?region=langley&segment=1&name=Derby+Hills+Trail#map-title). Use **Link to this municipal segment** in a popup or the inspector to share the municipal layer, record ID and name. The link opens the current snapshot and excludes local tracks. Published status travels with municipal exports where available. Check current access with the municipality.

For example, search Vancouver for Central Valley and open a segment. Choose **Inspect and export segment** in its map popup to see its mapped length and point count. **Download mapped segment GPX** saves its lines to a GPX 1.1 track. Disconnected parts remain separate. The GPX also records the dataset, municipal record ID, snapshot date, licence and whether Halifax marks a line as suggested. Its coordinates describe one published feature. Time and elevation only appear for imported files that supply those measurements. Downloading the GeoJSON also preserves municipal provenance.

## Route Fold

[Make a pocket book](https://coolcode.ca/trailglass/route-fold/) from a local GPX track, a segment in the municipal map popup or the saved Fort to Fort tree hunt. Select a stop, drag its position between its neighbours and write an instruction or memory. Use **Stop only** for a larger preview. Switch to **Print layout** to check folding order. Try a **Numbered test sheet**, then turn that option off for the actual booklet.

- Export one US Letter or A4 landscape sheet as PDF (240 dpi) or SVG (editable text and paths). The SVG can be opened in a vector editor and the text converted to paths using the installed font for a plotter. Ink saver removes the coloured backgrounds. The folded model puts pages 5, 4, 3 and 2 upside down above 6, 7, 8 and 1.
- Print one side at actual size. Crease into quarters across the width and halves across the height. Slit the middle horizontal line between the dots, fold along the long crease with the print out and push the ends toward the centre. Wrap the pages so 1 faces front and 8 faces back.
- Dropping or opening a GPX uses the existing Trailglass parser locally, with a 16 MiB file limit. Pick one connected part of at least a metre. Switching parts resets stops and trims. Track names, coordinates and times are omitted from the output text. The shape, notes and any elevations can still identify places. Check them before sharing. Editing the route never fetches tiles or terrain.
- Trims interpolate along the original line from each end, after any reversal. Stops use fractions of the remaining distance. Elevations appear where both points supply them. Check the shape again after trimming or changing direction. The sketch uses north-up local scaling and simplifies long lines for print. Distances use the whole selected path. The result is intended as a souvenir. Check conditions and follow signs for navigation.
- [The preserved sample](web/route-fold/sample.json) uses the December 22, 2026 Township Trails record 305 at the same Fort to Fort section as the [December 18 Canopy Census tree hunt](https://coolcode.ca/canopycensus/langley/). Forty-seven inventory records were within 30 m. The six prompts are distributed evenly along 300.4 mapped metres. Their positions are editorial choices. They do not pinpoint trees or give permission to leave the trail. Contains information licensed under the [Open Government License – Township of Langley](https://www.tol.ca/connect/freedom-of-information-and-data-use/open-data-licence).
- To revise this saved edition, retain the previous JSON with its date. Select the Fort to Fort record in the current dated langley.json by name and geometry, copy its full feature and source, and review the canopy counts, wording, edition dates, credits and tests before publishing. Edit the title, dedication or six prompts in sample.json. Tune drawing and file limits in [model.mjs](web/route-fold/model.mjs). The existing weekly build supplies the other mapped lines. The saved edition has no separate collector.

## Cycling comfort in the municipal guides

[Compare the nine areas](https://coolcode.ca/trailglass/areas/#can-bics) or [check Halifax](https://coolcode.ca/trailglass/areas/halifax/#can-bics). These are published observations from [Winters, Ferster and Laberee, 2025](https://summit.sfu.ca/item/39991), [CHATR Lab](https://chatrlab.ca/projects/can-bics-english/), based on © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). They use 2021 census subdivision boundaries. The municipal route counts, GPX tracks and weekly retrieval dates remain independent.

- The October 16, 2025 workbook weights high, medium and low comfort by 3, 2 and 1 respectively. Compare weighted kilometres within an area. Totals depend on area size and mapping coverage. Avoid ranking cities or inferring construction or removal.
- The [national map](https://www.arcgis.com/apps/mapviewer/index.html?webmap=efaf04c6e3914c059bfb7298e784a89c) has separate 2024 and 2026 layers. The [revised 2024 layer](https://www.arcgis.com/home/item.html?id=fc6b6606a7f74abb9d6f53e7573659f5) identifies an Atlantic export correction without naming Halifax. The workbook confirms 415.2 weighted km for Halifax (1209034). Before using that value as a baseline for 2026, verify whether the correction affected Halifax and, if so, whether the workbook includes it.
- To check the nine observations, download [the workbook](https://summit.sfu.ca/_flysystem/fedora/2025-11/canbics-supplementary_change_by_city.xlsx) and run `python3 scripts/check_canbics.py path/to/file.xlsx` with openpyxl installed locally. The build needs no new dependencies or remote calls. For a revised edition, preserve the old data and links, review boundaries and weights, match `change_cities` by `csduid`, check the two weighted length fields and published difference, and update the edition, data and tests together. Avoid summing overlapping neighbourhood metrics for 2026.

## Municipal guides

[Browse all nine areas](https://coolcode.ca/trailglass/areas/). The weekly build creates a guide for each layer, with example links, facility and surface counts, the municipal edit date when available, and the retrieval date. The child sitemap is at [sitemap.xml](https://coolcode.ca/trailglass/sitemap.xml). A map-area search keeps segments whose bounding boxes overlap the selected view. It stays fixed until you repeat or clear it. The bounds stay in the browser.

The new municipal layers use the same weekly job, dated cache and aggregate status probe. The importer checks ArcGIS record counts and unique object IDs before mapping, then checks coordinates against a broad local extent. The source edit date can be years earlier than retrieval. Municipal object IDs can change across editions. Use each guide for current examples.

- [Surrey](https://coolcode.ca/trailglass/areas/surrey/) includes park paths and access features. The city repeats some facilities. Rows with the same facility ID and identical source geometry share one displayed line and a comma-separated list of source IDs. Multiple reported types and surfaces remain filterable. Other overlaps can remain.
- [Saanich](https://coolcode.ca/trailglass/areas/saanich/) supplies facility IDs and surfaces without trail names. Search the map area or use the surface filter.
- [Hamilton](https://coolcode.ca/trailglass/areas/hamilton/) includes alternate names, regional trail flags and published status.
- [Kitchener](https://coolcode.ca/trailglass/areas/kitchener/) includes streets, both published route names, pathway classifications and features such as bridges.
- [Waterloo](https://coolcode.ca/trailglass/areas/waterloo/) covers cycling infrastructure, including mixed-traffic streets.

Counts describe displayed features. A named trail may span many features. Local access rules and closures can change independently of a published status.

## Build and test

1. Run `python3 scripts/build.py` to download and validate municipal snapshots, trim their geometry fields and bundle Leaflet locally in `dist/`.
2. Run `python3 -m unittest discover -s tests` for municipal transformations and `node --test tests/*.test.mjs` to test distance and activity statistics.
3. Serve with `python3 -m http.server 8000 --directory dist` for a local preview. With Playwright and Chromium installed, run `python3 tests/browser_smoke.py http://127.0.0.1:8000/` against it. Set `CHROMIUM_PATH` for an installed executable.

The build keeps dated extracts under `.cache/` and reuses them if a subsequent download fails. Use `--offline` with existing extracts. Attribution and both source and retrieval dates are displayed when available.

Push tested changes to main. The existing Pages workflow rebuilds and publishes the site. Check the [live booklet](https://coolcode.ca/trailglass/route-fold/), its PDF and SVG and the [sitemap](https://coolcode.ca/trailglass/sitemap.xml). Reconcile the [CoolCode catalogue and watchdog](https://github.com/jsdyer/jsdyer.github.io/blob/main/docs/tool-lifecycle.md) when publishing.

## Sources

- [City of Vancouver Bikeways](https://opendata.vancouver.ca/explore/dataset/bikeways/), [Open Government Licence – Vancouver](https://opendata.vancouver.ca/pages/licence/).
- [Township of Langley Trails](https://data-tol.opendata.arcgis.com/datasets/db1c6b25041447f19b0bc7a0fa4e4f82_0), Contains information licensed under the [Open Government License – Township of Langley](https://www.tol.ca/connect/freedom-of-information-and-data-use/open-data-licence).
- [Halifax Regional Municipality Bike Infrastructure and Suggested Routes](https://data-hrm.hub.arcgis.com/datasets/HRM::bike-infrastructure-and-suggested-routes), [HRM Open Data Licence](https://data-hrm.hub.arcgis.com/pages/open-data-licence).
- [City of Toronto Cycling Network](https://open.toronto.ca/dataset/cycling-network/). Contains information licensed under the [Open Government Licence – Toronto](https://open.toronto.ca/open-data-licence/). The build selects the geographic GeoJSON export and uses municipal segment IDs. Search includes the two endpoints. Where Toronto lists different facility types, either type matches the filter. The order does not identify which side has which facility.
- [Surrey Trails and Paths](https://www.arcgis.com/home/item.html?id=2b51845fb4a94162acd34099638c444c). [Contains information licensed under the Open Government License – City of Surrey](https://opendata-surrey.hub.arcgis.com/pages/55089a19491a4fe59a41e059fd8af708).
- [Saanich Trails](https://www.arcgis.com/home/item.html?id=9f92279891a3447d9f287939e2890d80). [Contains information licenced under the Open Government Licence – District of Saanich](https://www.arcgis.com/home/item.html?id=9f92279891a3447d9f287939e2890d80).
- [Hamilton Trails](https://www.arcgis.com/home/item.html?id=8299d8b7310f481784c1cf82df43ddee). [Contains public sector Data made available under the City of Hamilton’s Open Data Licence](https://www.hamilton.ca/city-initiatives/strategies-actions/open-data-licence-terms-and-conditions).
- [Kitchener Trails](https://www.arcgis.com/home/item.html?id=9c7082ba9a5b423690160de3d16f9ff4). [Contains information licensed under the Open Government Licence - The Corporation of the City of Kitchener](https://www.arcgis.com/home/item.html?id=9c7082ba9a5b423690160de3d16f9ff4).
- [Waterloo Cycling Infrastructure](https://www.arcgis.com/home/item.html?id=416741dbcb40451899b84ca7e10a80ee). [Contains information provided by the City of Waterloo under licence](https://data.waterloo.ca/pages/open-data-licence).
- [Leaflet](https://leafletjs.com/) is pinned and bundled under the BSD 2-Clause licence. The default street background uses [OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/) with on-map attribution.

Trail line geometry shows source-mapped segments with approximate positions. Township of Langley trails vary in allowed use. The map provides exploration and links to source records. Cycling access, temporary closures and turn-by-turn navigation need separate information.

## GPX privacy

Your browser reads GPX route and track points. Files and calculated statistics stay in the tab. Coordinates stay local unless you request the optional terrain estimate, which sends up to 100 sampled coordinates to Open-Meteo. The address bar follows the public municipal layer and selected segment. It excludes local tracks, map bounds and typed searches. OpenStreetMap receives the public map viewport. Street tiles stay visible for public municipal segments. The app turns them off before fitting an imported GPX and restores your previous choice after returning to a public extent. CoolCode counts page opens by tool ID. Counts exclude GPX details and map locations. Distances use haversine segment lengths. Elevation gain sums positive changes in recorded elevation and is sensitive to sample noise. Elapsed time sums intervals within timed segments, excluding gaps between segments. GPX GeoJSON export includes the local track coordinates.


## Added browser workflow

Try Martin Goodman in Toronto and filter to multi-use trails. Select a municipal segment or open a local GPX to inspect distance, recorded elevations and steep sections. You can explicitly send up to 100 sampled coordinates for a separate Open-Meteo terrain profile. The roughly 90 m terrain model does not replace recorded elevations and can miss bridges, tunnels and small climbs.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/trailglass/actions) with the [published freshness data](https://coolcode.ca/trailglass/data/status.json).
<!-- /schedule-reliability -->

## BC conditions and official Trailforks embeds

The five presets are North Shore (Trailforks 3009), Squamish (3012), Whistler (3010), Southern Sunshine Coast (3013) and Abbotsford (3259). IDs were checked on the corresponding official region pages on 2026-11-26. `web/ride-regions.mjs` holds the public region IDs, ECCC forecast cities, climate identifiers and road bounding boxes. Abbotsford does not claim to cover the entire Fraser Valley.

The browser requests ECCC city forecasts, ECCC climate-daily station observations and DriveBC Open511 events only after **Load weather & roads**. It displays source observation dates separately from retrieval time. Daily precipitation includes water-equivalent snow; rain is displayed separately when provided. Null is never converted to zero. A three-day total requires three consecutive unflagged daily totals. Old or incomplete measurements remain explicit. Lowland stations cannot establish conditions on a mountain trail.

Trailforks is embedded through its official [region status](https://www.trailforks.com/widgets/config/region_status/) and [trail reports](https://www.trailforks.com/widgets/config/trailreports/) widgets. These load only on request; branding and source links stay visible. No Trailforks API, scraping, copied catalogue or API key is used. Blocked widgets retain an ordinary region link. Weather and road requests are independent of GPX inspection and do not send a GPX location.

Source schemas: [ECCC OGC API](https://eccc-msc.github.io/open-data/msc-geomet/ogc_api_en/) and [DriveBC Open511](https://api.open511.gov.bc.ca/help). No Worker change, secret or additional refresh schedule is needed. Run `node --test tests/*.test.mjs` for the precipitation completeness, widget boundaries and existing track calculations.
