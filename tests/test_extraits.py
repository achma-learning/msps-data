"""data/extraits.yml stays consistent with the catalogue and with the files in extraits/."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


class TestExtraits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = yaml.safe_load((ROOT / "data" / "extraits.yml").read_text(encoding="utf-8"))
        docs = yaml.safe_load((ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]
        cls.docs = {d["id"]: d for d in docs}

    def items(self):
        for e in self.spec["extraits"]:
            yield {**self.spec["defaults"].get(e["doc"], {}), **e}

    def test_fields_and_documents(self):
        slugs = set()
        for e in self.items():
            with self.subTest(e.get("slug")):
                for k in ("doc", "slug", "kind", "title", "pages", "source", "version", "gp"):
                    self.assertTrue(e.get(k), f"missing {k}")
                self.assertIn(e["kind"], ("logigramme", "formulaire", "tableau"))
                self.assertIn(e["doc"], self.docs)
                self.assertFalse(self.docs[e["doc"]].get("duplicate_of"))
                self.assertNotIn((e["doc"], e["slug"]), slugs)
                slugs.add((e["doc"], e["slug"]))
                self.assertIn(e.get("rotate", 0), (0, 90, 180, 270))
                if e.get("newer"):
                    self.assertIn(e["newer"], self.docs)

    def test_pages_exist_and_files_are_built(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest("pymupdf not installed")
        for e in self.items():
            with self.subTest(e["slug"]):
                src = pymupdf.open(ROOT / self.docs[e["doc"]]["file"])
                self.assertTrue(all(1 <= p <= src.page_count for p in e["pages"]))
                out = ROOT / "extraits" / e["doc"] / f"{e['slug']}.pdf"
                self.assertTrue(out.exists(), "run scripts/make_extraits.py")
                built = pymupdf.open(out)
                self.assertEqual(built.page_count, len(e["pages"]))
                for page in built:
                    self.assertIn("Source : ", page.get_text())


if __name__ == "__main__":
    unittest.main()
