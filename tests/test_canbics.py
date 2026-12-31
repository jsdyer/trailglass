import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import canbics
from check_canbics import check


class CanBICSTests(unittest.TestCase):
    def test_weights_are_separate_from_weekly_routes(self):
        self.assertEqual(canbics.values("halifax"), (1209034, "429.4", "415.2", "−14.2"))
        self.assertEqual(canbics.values("langley")[0], 5915001)
        self.assertEqual(canbics.values("hamilton")[0], 3525005)
        self.assertEqual(canbics.values("toronto")[3], "+140.1")
        html = canbics.area("halifax", "Halifax")
        for term in ("Weighted kilometres", "export error", "change_cities", "classification",
                     canbics.REVISION, canbics.DATASET, canbics.WORKBOOK, "2026", "ends in 2024"):
            self.assertIn(term, html)
        self.assertNotIn("export error", canbics.area("langley", "Langley"))
        self.assertEqual(canbics.area("unmatched", "Another city"), "")

    def test_comparison_matches_only_published_areas(self):
        layers = {key: {"source": {"name": key}} for key in (*canbics.OBSERVATIONS, "extra")}
        html = canbics.comparison(layers)
        self.assertEqual(html.count('scope="row"'), len(canbics.OBSERVATIONS))
        self.assertIn('./halifax/#can-bics', html)
        self.assertNotIn("extra/", html)

    def test_2026_map_is_separate_from_the_workbook(self):
        halifax = {"halifax": {"source": {"name": "Halifax"}}}
        for html in (canbics.area("halifax", "Halifax"), canbics.comparison(halifax)):
            self.assertIn("415.2 weighted km for 2024", html)
            self.assertIn("provisional for comparisons with 2026", html)
            self.assertIn(f'href="{canbics.VIEWER}"', html)
            self.assertIn(f'href="{canbics.ATLAS}"', html)
            self.assertIn("Layers → Version 2026", html)
            self.assertNotIn("<dt>2026</dt>", html)
            self.assertNotIn('<th scope="col">2026</th>', html)
        self.assertNotIn("provisional", canbics.area("toronto", "Toronto"))

    def test_reordered_partial_and_changed_workbooks(self):
        headers = ("difference", "length_km_2024_weighted", "csduid", "length_km_2022_weighted")
        rows = [(Decimal(b) - Decimal(a), b, uid, a) for uid, a, b in canbics.OBSERVATIONS.values()]
        check(iter([headers, *reversed(rows)]))
        for invalid in (rows[:-1], rows + rows[:1], [(0, *rows[0][1:]), *rows[1:]]):
            with self.assertRaises(ValueError):
                check(iter([headers, *invalid]))
