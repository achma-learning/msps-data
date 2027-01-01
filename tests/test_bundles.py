"""Bundles index and zip-button visibility: hide zip buttons and URLs for unbundled documents."""
import json, sys, tempfile, unittest
from pathlib import Path
import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import PluginCollection

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))
sys.path.insert(0, str(ROOT / "scripts"))
import generate_pages as g  # noqa: E402
import bundles_index as bi  # noqa: E402


class BundlesIndex(unittest.TestCase):
    def test_collect_and_write_ignores_failed_interactive(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "compact-report-urgences.tsv").write_text(
                "id\tmethod\toriginal_bytes\tcompact_bytes\n"
                "doc-pdf\tlossless\t1000\t900\n"
                "doc-xlsx\toriginal\t500\t500\n"
                "doc-bad\toriginal\t800\t800\n",
                encoding="utf-8",
            )
            (d / "interactive-report-urgences.tsv").write_text(
                "id\toutline\tbookmarks\tocr\thome_page\n"
                "doc-pdf\tprinted table of contents\t5\tno\t1\n"
                "doc-bad\tfailed: RuntimeError\t0\tno\t\n",
                encoding="utf-8",
            )
            out = d / "bundles.tsv"
            rc = bi.main([str(d), "--release", "bundles-2027-01-01-1", "--out", str(out)])
            self.assertEqual(rc, 0)
            lines = out.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines, [
                "id\ttheme\tcompact\tinteractive\trelease",
                "doc-bad\turgences\t1\t0\tbundles-2027-01-01-1",
                "doc-pdf\turgences\t1\t1\tbundles-2027-01-01-1",
                "doc-xlsx\turgences\t1\t0\tbundles-2027-01-01-1",
            ])

    def test_empty_reports_refused(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "bundles.tsv"
            rc = bi.main([td, "--release", "bundles-empty", "--out", str(out)])
            self.assertNotEqual(rc, 0)
            self.assertFalse(out.exists())


class BundleButtons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = MkDocsConfig(config_file_path=str(ROOT / "mkdocs.yml"))
        config.load_dict({"site_name": "test", "site_url": "https://example.org/"})
        config.plugins = PluginCollection()
        config.plugins._current_plugin = None
        cls.files = g.on_files([], config)
        cls.pages = {f.src_uri: f.content_string for f in cls.files if f.src_uri.endswith(".md")}
        docs_json = next(f.content_string for f in cls.files if f.src_uri == "documents.json")
        cls.records = {r["id"]: r for r in json.loads(docs_json)["documents"]}

    def test_unbundled_documents_have_no_zip_button_or_urls(self):
        unbundled = [doc_id for doc_id in self.records if doc_id not in g.BUNDLED]
        for doc_id in unbundled:
            self.assertNotIn("zip du thème", self.pages[f"documents/{doc_id}.md"], doc_id)
            self.assertIsNone(self.records[doc_id]["compact_url"], doc_id)
            self.assertIsNone(self.records[doc_id]["interactive_url"], doc_id)

    def test_bundled_documents_have_zip_button_and_matching_urls(self):
        bundled = [
            doc_id for doc_id in self.records
            if doc_id in g.BUNDLED and g.BUNDLED[doc_id]["theme"] == self.records[doc_id]["theme"]
        ]
        self.assertTrue(bundled)
        for doc_id in bundled:
            row = g.BUNDLED[doc_id]
            page = self.pages[f"documents/{doc_id}.md"]
            rec = self.records[doc_id]
            self.assertIn("zip du thème", page, doc_id)
            if row["compact"] == "1":
                self.assertIsNotNone(rec["compact_url"], doc_id)
            if row["interactive"] == "1":
                self.assertIn("compressée et interactive", page, doc_id)
                self.assertIsNotNone(rec["interactive_url"], doc_id)
            else:
                self.assertNotIn("compressée et interactive", page, doc_id)
                self.assertIsNone(rec["interactive_url"], doc_id)

    def test_missing_id_and_moved_theme_hide_bundle_url(self):
        sample_id = next(iter(g.BUNDLED))
        row = g.BUNDLED[sample_id]
        other_theme = next(t for t in g.THEMES if t != row["theme"])
        moved_doc = {"id": sample_id, "theme": other_theme, "file": f"archive/{other_theme}/{sample_id}.pdf"}
        self.assertIsNone(g._bundle_url(moved_doc, "compact"))
        self.assertIsNone(g._bundle_url(moved_doc, "interactive"))
        missing_doc = {"id": "__not-in-bundles__", "theme": row["theme"], "file": f"archive/{row['theme']}/x.pdf"}
        self.assertIsNone(g._bundle_url(missing_doc, "compact"))
        self.assertIsNone(g._bundle_url(missing_doc, "interactive"))

    def test_workflow_matrix_covers_every_theme(self):
        wf = yaml.safe_load((ROOT / ".github/workflows/bundles.yml").read_text(encoding="utf-8"))
        matrix_themes = set(wf["jobs"]["build"]["strategy"]["matrix"]["theme"])
        self.assertEqual(matrix_themes, set(g.THEMES))


if __name__ == "__main__":
    unittest.main()
