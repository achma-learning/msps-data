"""Site search: older editions named and ranked lower, list pages left out, words cut at apostrophes."""
import re, sys, unittest
from pathlib import Path
import yaml
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import PluginCollection

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))
import generate_pages as g  # noqa: E402

MKDOCS = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


def front(md):
    return yaml.safe_load(md.split("---\n")[1])


class SiteSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = MkDocsConfig(config_file_path=str(ROOT / "mkdocs.yml"))
        config.load_dict({"site_name": "test", "site_url": "https://example.org/"})
        config.plugins = PluginCollection()
        config.plugins._current_plugin = None  # File.generated() reads it; MkDocs sets it during a build
        cls.files = g.on_files([], config)
        cls.pages = {f.src_uri: f.content_string for f in cls.files if f.src_uri.endswith(".md")}

    def test_old_editions(self):
        old = [i for i, v in g.VERSIONS.items() if v["latest"] != i]
        self.assertTrue(old)
        for i in old:
            page = self.pages[f"documents/{i}.md"]
            self.assertEqual(front(page)["search"], {"boost": g.OLD_BOOST}, i)
            self.assertRegex(page, r"(?m)^# .*\(ancienne version\)$", i)

    def test_latest_editions_are_untouched(self):
        for i in {v["latest"] for v in g.VERSIONS.values()}:
            page = self.pages[f"documents/{i}.md"]
            self.assertNotIn("search", front(page), i)
            self.assertNotRegex(page, r"(?m)^# .*\(ancienne version\)$", i)

    def test_list_pages_are_not_indexed(self):
        for name in ["tous.md", "annees.md"] + [f"themes/{t}.md" for t in g.THEMES]:
            self.assertTrue(front(self.pages[name])["search"]["exclude"], name)
        self.assertTrue(front((ROOT / "docs/tags.md").read_text(encoding="utf-8"))["search"]["exclude"])

    def test_apostrophes(self):
        sep = re.search(r"^\s+separator: ('.*')", MKDOCS, re.M).group(1)
        cut = re.compile(yaml.safe_load(sep))
        self.assertEqual(cut.split("don d'organes et l’hépatite mère-enfant, aujourd'hui"),
                         ["don", "organes", "et", "hépatite", "mère", "enfant,", "aujourd", "hui"])

    def test_tags_do_not_outweigh_titles(self):
        fields = yaml.safe_load(re.search(r"^\s+fields: (\{.*\})$", MKDOCS, re.M).group(1))
        self.assertLessEqual(fields["tags"]["boost"], fields["title"]["boost"])


if __name__ == "__main__":
    unittest.main()
