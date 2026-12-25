"""Tests for scripts/wayback_harvest.py (no network).

Run from the repo root:  python3 -m unittest discover -s tests -v
"""
import io, json, sys, unittest, urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import wayback_harvest as wh  # noqa: E402


class Verdict(unittest.TestCase):
    def test_host_name_does_not_decide(self):
        # "sante" is a KEEP word: it used to match the host of every *.sante.gov.ma file
        self.assertEqual(wh.verdict_of("https://www.sante.gov.ma/Documents/2019/04/x12.pdf"), ("maybe", ""))
        self.assertEqual(wh.verdict_of("https://drh.sante.gov.ma/Documents/abc.pdf"), ("maybe", ""))

    def test_path_words_still_count(self):
        self.assertEqual(wh.verdict_of("https://www.sante.gov.ma/Documents/Guide%20PFA.pdf")[0], "keep")
        self.assertEqual(wh.verdict_of("https://sehati.gov.ma/uploads/CALENDRIER_VACCINATION_2023.pdf")[0], "keep")
        self.assertEqual(wh.verdict_of("https://www.sante.gov.ma/Documents/resultats%20concours%202019.pdf")[0], "junk")

    def test_junk_word_in_host_is_ignored(self):
        self.assertEqual(wh.verdict_of("https://concours.sante.gov.ma/docs/abc.pdf"), ("maybe", ""))


class Paging(unittest.TestCase):
    def test_big_page_and_resume_key(self):
        pages = [
            [["original", "mimetype", "timestamp", "length"], ["https://a/1.pdf", "application/pdf", "2019", "10"], [], ["KEY1"]],
            [["original", "mimetype", "timestamp", "length"], ["https://a/2.pdf", "application/pdf", "2020", "20"]],
        ]
        asked = []

        def fake_urlopen(url, timeout=0):
            asked.append(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query))
            return io.BytesIO(json.dumps(pages[len(asked) - 1]).encode())

        with mock.patch.object(wh.urllib.request, "urlopen", fake_urlopen), mock.patch("sys.stderr", io.StringIO()):
            rows = wh.cdx("sante.gov.ma", "domain")
        self.assertEqual([r["original"] for r in rows], ["https://a/1.pdf", "https://a/2.pdf"])
        self.assertEqual(asked[0]["limit"], [str(wh.PAGE)])
        self.assertGreaterEqual(wh.PAGE, 20_000)          # one page holds the whole sante.gov.ma list
        self.assertNotIn("resumeKey", asked[0])
        self.assertEqual(asked[1]["resumeKey"], ["KEY1"])


if __name__ == "__main__":
    unittest.main()
