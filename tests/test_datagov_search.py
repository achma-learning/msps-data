"""scripts/datagov_search.py: the words it finds, and the portal's former file addresses."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import datagov_search as dg


class Search(unittest.TestCase):
    def found(self, title):
        return bool(dg.matches({"title": title}, dg.pattern(dg.WORDS)))

    def test_french_and_arabic(self):
        for t in ("Indicateurs sociaux : Santé", "Liste des HÔPITAUX", "Référentiel des médicaments",
                  "المستشفيات العمومية", "وزارة الصحة", "المراكز الصحية", "للأدوية", "Assurés AMO 2024"):
            self.assertTrue(self.found(t), t)

    def test_not_health(self):
        for t in ("Amortissement de la dette", "Chutes de pluie", "Trafic portuaire", "الصحراء", "النقل الحضري"):
            self.assertFalse(self.found(t), t)

    def test_translations_and_files_are_read_but_not_addresses(self):
        rx = dg.pattern(["sante"])
        self.assertTrue(dg.matches({"title_translated": {"fr": "Santé"}}, rx))
        self.assertTrue(dg.matches({"resources": [{"name": "Santé 2020"}]}, rx))
        self.assertFalse(dg.matches({"resources": [{"name": "x", "url": "https://a/sante.xls"}]}, rx))

    def test_former_address(self):
        self.assertEqual(dg.official("http://datagovma.webhi.net/data/fr/x.xls"), "https://data.gov.ma/data/fr/x.xls")
        self.assertEqual(dg.official("https://www.data.gov.ma/data/fr/x.xls"), "https://data.gov.ma/data/fr/x.xls")
        self.assertEqual(dg.official("https://www.hcp.ma/x"), "https://www.hcp.ma/x")


if __name__ == "__main__":
    unittest.main()
