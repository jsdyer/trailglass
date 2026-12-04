"""Additional municipal ArcGIS layers and their source-specific field mappings."""
from collections import defaultdict
import json

ITEM = "https://www.arcgis.com/home/item.html?id="
LAYERS = {
    "surrey": (
        "https://services5.arcgis.com/YRpe0VKTJytZSSIB/arcgis/rest/services/Trails%20and%20Paths/FeatureServer/0",
        "FACILITYID DESCRIPTION MATERIAL STATUS TYPE_ ROUTE_TYPE2",
        "2b51845fb4a94162acd34099638c444c", "Surrey", "City of Surrey", "Surrey Trails and Paths",
        "Contains information licensed under the Open Government License – City of Surrey",
        "https://opendata-surrey.hub.arcgis.com/pages/55089a19491a4fe59a41e059fd8af708",
        "Search park descriptions such as Bear Creek Park. The parks inventory includes access paths. Identical source lines with the same facility ID appear together, with their record IDs and reported types retained.",
        (-123.0, 49.0, -122.65, 49.26)),
    "saanich": (
        "https://services7.arcgis.com/g5PyWjvBbQnqjM1q/arcgis/rest/services/Trails/FeatureServer/0",
        "FACILITYID TYPE SURFACE",
        "9f92279891a3447d9f287939e2890d80", "Saanich", "District of Saanich", "Saanich Trails",
        "Contains information licenced under the Open Government Licence – District of Saanich",
        ITEM + "9f92279891a3447d9f287939e2890d80",
        "The district supplies facility IDs and surfaces without trail names. Try Bare Earth or Asphalt, or zoom to a neighbourhood and limit results to the map area.",
        (-123.6, 48.38, -123.2, 48.62)),
    "hamilton": (
        "https://services.arcgis.com/rYz782eMbySr2srL/arcgis/rest/services/Trails/FeatureServer/14",
        "TRAIL_NAME TRAIL_NAME_02 TRAIL_NAME_03 STATUS TRAIL_TYPE SURFACE BRUCE_TRAIL TRANSCANADA_TRAIL WATERFRONT_TRAIL",
        "8299d8b7310f481784c1cf82df43ddee", "Hamilton", "City of Hamilton", "Hamilton Trails",
        "Contains public sector Data made available under the City of Hamilton’s Open Data Licence",
        "https://www.hamilton.ca/city-initiatives/strategies-actions/open-data-licence-terms-and-conditions",
        "Try Red Hill Valley or Bruce Trail. The city includes walking paths and bikeways. Search covers alternate names and the Bruce, Trans Canada and Waterfront trail flags.",
        (-80.4, 42.95, -79.5, 43.55)),
    "kitchener": (
        "https://services1.arcgis.com/qAo1OsXi67t7XgmS/arcgis/rest/services/Trails/FeatureServer/0",
        "ACTIVETRANSPORTID STATUS CATEGORY SUBCATEGORY FEATURE_TYPE SURFACE_MATERIAL ROUTE_NAME_1 ROUTE_NAME_2 STREET",
        "9c7082ba9a5b423690160de3d16f9ff4", "Kitchener", "City of Kitchener", "Kitchener Trails",
        "Contains information licensed under the Open Government Licence - The Corporation of the City of Kitchener",
        ITEM + "9c7082ba9a5b423690160de3d16f9ff4",
        "Try Iron Horse or Walter Bean. Search includes both published route names and streets. The facility filter retains city pathway codes and features such as bridges.",
        (-80.7, 43.3, -80.3, 43.6)),
    "waterloo": (
        "https://services.arcgis.com/ZpeBVw5o1kjit7LT/arcgis/rest/services/CyclingInfrastructure/FeatureServer/0",
        "ASSET_ID LIFECYCLESTATUS ASSET_TYPE STREET",
        "416741dbcb40451899b84ca7e10a80ee", "Waterloo", "City of Waterloo", "Waterloo Cycling Infrastructure",
        "Contains information provided by the City of Waterloo under licence",
        "https://data.waterloo.ca/pages/open-data-licence",
        "Try Keats Way or University Ave. This layer covers cycling infrastructure including lanes, paved shoulders and signed routes in mixed traffic.",
        (-80.7, 43.4, -80.4, 43.6)),
}


def sources():
    return {key: dict(name=name, publisher=publisher, title=title, link=ITEM + item,
                      license=licence, license_link=url, note=note)
            for key, (_, _, item, name, publisher, title, licence, url, note, _) in LAYERS.items()}


def unique(values):
    return list(dict.fromkeys(str(v).strip() for v in values if v is not None and str(v).strip()))


def grouped(region, rows):
    """Combine only Surrey rows that agree on facility and exact unrounded geometry."""
    groups = defaultdict(list)
    for row in rows:
        raw = row["properties"]
        if region == "surrey" and raw["FACILITYID"]:
            key = (raw["FACILITYID"], json.dumps(row.get("geometry"), sort_keys=True))
        else:
            key = raw["OBJECTID"]
        groups[key].append(row)
    for group in groups.values():
        yield group[0].get("geometry"), [row["properties"] for row in group]


def properties(region, records):
    raw = records[0]
    ids = ",".join(str(v) for v in sorted(r["OBJECTID"] for r in records))
    names, context, types, surfaces = [], [], [], []
    status = raw.get("STATUS")
    if region == "surrey":
        names = unique(r["DESCRIPTION"] for r in records)
        context = ["Facility " + str(raw["FACILITYID"])] if raw["FACILITYID"] else []
        types = unique(r[k] for r in records for k in ("TYPE_", "ROUTE_TYPE2"))
        surfaces = unique(r["MATERIAL"] for r in records)
    elif region == "saanich":
        names = ["Trail " + str(raw["FACILITYID"])] if raw["FACILITYID"] else []
        types = ["Mapped trail"]
        surfaces = unique([raw["SURFACE"]])
    elif region == "hamilton":
        names = unique(raw[k] for k in ("TRAIL_NAME", "TRAIL_NAME_02", "TRAIL_NAME_03"))
        context = [label for k, label in [("BRUCE_TRAIL", "Bruce Trail"), ("TRANSCANADA_TRAIL", "Trans Canada Trail"),
                                         ("WATERFRONT_TRAIL", "Waterfront Trail")] if raw[k] == "Yes"]
        types = unique([raw["TRAIL_TYPE"]])
        surfaces = unique([raw["SURFACE"]])
    elif region == "kitchener":
        names = unique([raw["ROUTE_NAME_1"], raw["ROUTE_NAME_2"], raw["STREET"]])
        context = ["Asset " + str(raw["ACTIVETRANSPORTID"])] if raw["ACTIVETRANSPORTID"] else []
        types = unique([raw["SUBCATEGORY"] or raw["CATEGORY"], raw["FEATURE_TYPE"] if raw["FEATURE_TYPE"] != "SURFACE" else None])
        surfaces = unique([raw["SURFACE_MATERIAL"]])
    elif region == "waterloo":
        names = unique([raw["STREET"]])
        context = ["Asset " + str(raw["ASSET_ID"])] if raw["ASSET_ID"] else []
        types = unique([raw["ASSET_TYPE"]])
        status = raw["LIFECYCLESTATUS"]
    else:
        raise ValueError(region)
    types = types or ["Unclassified"]
    labels = unique(names + context)
    return {"id": ids, "name": labels[0] if labels else "Unnamed segment " + ids,
            "street": " · ".join(labels[1:]), "types": types, "type": " / ".join(types),
            "surfaces": surfaces, "surface": " / ".join(surfaces), "status": status}


def check_bounds(region, geometry):
    west, south, east, north = LAYERS[region][-1]
    coords = geometry["coordinates"]
    for line in ([coords] if geometry["type"] == "LineString" else coords):
        if any(not (west <= x <= east and south <= y <= north) for x, y in line):
            raise ValueError(f"{region}: geometry outside municipal area")
