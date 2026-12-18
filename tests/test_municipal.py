import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from municipal import grouped, properties, check_bounds


class MunicipalTests(unittest.TestCase):
    def test_surrey_requires_both_facility_and_exact_geometry(self):
        def row(n, facility, end, kind):
            return {"properties": dict(OBJECTID=n, FACILITYID=facility, DESCRIPTION="Park",
                                       TYPE_=kind, ROUTE_TYPE2=None, MATERIAL="Gravel", STATUS="In Service"),
                    "geometry": dict(type="LineString", coordinates=[[-122.8,49.1],[end,49.11]])}
        groups = list(grouped("surrey", [row(3,"a",-122.81,"Walkway"), row(1,"a",-122.81,"Access"),
                                         row(4,"b",-122.81,"Walkway"), row(5,"a",-122.8100001,"Walkway")]))
        self.assertEqual(len(groups),3)
        p = properties("surrey",groups[0][1])
        self.assertEqual(p["id"],"1,3")
        self.assertEqual(p["types"],["Walkway","Access"])
        self.assertEqual(p["surfaces"],["Gravel"])

    def test_bounds_check_every_part(self):
        with self.assertRaises(ValueError):
            check_bounds("saanich",dict(type="MultiLineString",coordinates=[
                [[-123.4,48.5],[-123.41,48.51]], [[0,0],[1,1]]]))

    def test_hamilton_alias_and_route_flag(self):
        p = properties("hamilton",[dict(OBJECTID=8,TRAIL_NAME="Park",TRAIL_NAME_02="Hill",
            TRAIL_NAME_03=None,BRUCE_TRAIL="Yes",TRANSCANADA_TRAIL=None,WATERFRONT_TRAIL="No",
            SURFACE=None,TRAIL_TYPE=None)])
        self.assertEqual(p["street"],"Hill · Bruce Trail")
        self.assertEqual(p["type"],"Unclassified")

    def test_langley_offline_attribution_preserves_dates(self):
        import json
        from tempfile import TemporaryDirectory
        from build import get_region
        with TemporaryDirectory() as temp:
            source = dict(license="Before", license_link="Old address", retrieved="2026-12-16")
            (Path(temp) / "langley.json").write_text(json.dumps(dict(source=source)))
            current = get_region("langley", Path(temp), True)["source"]
            self.assertEqual(current["retrieved"], source["retrieved"])
            self.assertEqual(current["license_link"], "https://www.tol.ca/connect/freedom-of-information-and-data-use/open-data-licence")
            self.assertEqual(current["license"], "Contains information licensed under the Open Government License – Township of Langley")
