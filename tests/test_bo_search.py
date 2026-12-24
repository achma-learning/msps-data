"""scripts/bo_search.py builds the same links as the Bulletin Officiel Search app (examples from the owner, 2026-12-24)."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("bo_search", ROOT / "scripts" / "bo_search.py")
bo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bo)

TERMS = ["delta", "zeta", "beta", "alpha"]
BASE = "https://bo.ai.mmsp.gov.ma/?q=delta&q=zeta&q=beta&q=alpha"


class TestBoSearch(unittest.TestCase):
    def test_owner_examples(self):
        self.assertEqual(bo.build_url(["medecin"]), "https://bo.ai.mmsp.gov.ma/?q=medecin&searched=1")
        self.assertEqual(bo.build_url(["medecin"], page=2), "https://bo.ai.mmsp.gov.ma/?q=medecin&page=2&searched=1")
        self.assertEqual(bo.build_url(["medecin", "sante"]), "https://bo.ai.mmsp.gov.ma/?q=medecin&q=sante&searched=1")
        self.assertEqual(bo.build_url(TERMS), BASE + "&searched=1")
        self.assertEqual(bo.build_url(TERMS, recent=True), BASE + "&sort=recent&searched=1")
        self.assertEqual(
            bo.build_url(TERMS, date_from="2000-01-01", date_to="2002-02-02"),
            BASE + "&filters=%7B%22date%22%3A%7B%22mode%22%3A%22custom%22%2C%22from%22%3A%222000-01-01%22"
                   "%2C%22to%22%3A%222002-02-02%22%7D%7D&searched=1")
        self.assertEqual(
            bo.build_url(TERMS, preset="allDates", must=["inter"]),
            BASE + "&filters=%7B%22date%22%3A%7B%22preset%22%3A%22allDates%22%7D%2C%22text%22%3A%5B%22inter%22%5D%7D"
                   "&searched=1")

    def test_browse_issues(self):
        """No q= and a source filter: every page of those issues (owner's links, 2026-12-24)."""
        owner = [
            "https://bo.ai.mmsp.gov.ma/?filters=%7B%22date%22%3A%7B%22preset%22%3A%22allDates%22%7D%2C%22text%22%3A%5B%5D"
            "%2C%22source%22%3A%5B%22BO_1_Ar.pdf%22%5D%7D&searched=1",
            "https://bo.ai.mmsp.gov.ma/?filters=%7B%22date%22%3A%7B%22preset%22%3A%22allDates%22%7D%2C%22text%22%3A%5B%5D"
            "%2C%22source%22%3A%5B%22BO_1000_Ar.pdf%22%2C%22BO_1004_Ar.pdf%22%2C%22BO_1006_Ar.pdf%22%5D%7D&searched=1",
        ]
        issues = [[1], [1000, 1004, 1006]]
        for link, numbers in zip(owner, issues):
            files = [bo.issue_file(n) for n in numbers]
            mine = bo.build_url([], preset="allDates", sources=files)
            self.assertTrue(mine.startswith("https://bo.ai.mmsp.gov.ma/?filters="))
            a, b = bo.decode_url(link), bo.decode_url(mine)
            self.assertEqual(a["terms"], [])
            self.assertEqual(a["filters"]["source"], files)
            self.assertEqual({k: v for k, v in a["filters"].items() if v != []}, b["filters"])
        self.assertEqual(bo.issue_file(7002, bis=True), "BO_7002-bis_Ar.pdf")

    def test_decode(self):
        d = bo.decode_url(BASE + "&filters=%7B%22text%22%3A%5B%22inter%22%5D%7D&sort=recent&page=3&searched=1")
        self.assertEqual(d, {"terms": TERMS, "filters": {"text": ["inter"]}, "sort": "recent", "page": 3})

    def test_limits(self):
        bo.build_url(["x"] * 12)
        with self.assertRaises(ValueError):
            bo.build_url(["x"] * 13)
        with self.assertRaises(ValueError):
            bo.build_url(["x" * 257])

    def test_api_body(self):
        b = bo.api_body(["medecin"], must=["sante"], date_from="2000-01-01", date_to="2002-02-02", recent=True, page=3)
        self.assertEqual(b["usecase"], "bulletinOfficiel")
        self.assertEqual(b["mandatories"], ["sante"])
        self.assertEqual(b["filters"], {"date": {"from": "2000-01-01", "to": "2002-02-02"}})
        self.assertEqual((b["limit"], b["offset"], b["sort_by"]), (20, 40, "recent"))


if __name__ == "__main__":
    unittest.main()
