"""The weekly issue: reading ticks, keeping what waits, checks before a file is added. No network."""
import argparse, io, json, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import archive_files as af  # noqa: E402
import make_catalogue as mc  # noqa: E402
import new_documents as nd  # noqa: E402
import urlkey  # noqa: E402

A = {"title": "Guide [v2] <b> --> @someone", "url": "https://www.sante.gov.ma/a b.pdf", "year": 2026, "source": "S", "legal": True}
B = {"title": "Circulaire n° 4", "url": "https://www.sante.gov.ma/b.pdf", "year": None, "source": "S"}


def pdf(text):
    import pymupdf
    with pymupdf.open() as doc:
        for i in range(3):
            doc.new_page().insert_text((50, 50), f"{text} page {i} " + "le guide de la santé pour les " * 3)
        return doc.tobytes()


class Issue(unittest.TestCase):
    def test_round_trip_and_no_notification(self):
        body = nd.render([dict(A, tick=True), B], [])
        got = nd.parse(body.replace("\n", "\r\n"))  # GitHub's editor writes \r\n
        self.assertEqual([(r["title"], r["url"], r["tick"], r["refuse"]) for r in got],
                         [(A["title"], A["url"], True, False), (B["title"], B["url"], False, False)])
        self.assertTrue(got[0]["legal"])
        self.assertNotIn("@someone", body)

    def test_waiting_document_survives_a_silent_week(self):
        old = nd.parse(nd.render([dict(A, tick=True)], []))
        out = nd.merge(old, [A, B], set())
        self.assertEqual([(r["url"], bool(r.get("tick"))) for r in out], [(A["url"], True), (B["url"], False)])
        self.assertEqual(nd.merge(old, [], {urlkey.key(A["url"])}), [])  # now in the wiki, or left out

    def test_ticks_made_during_the_run(self):
        new = nd.render([A, B], [])
        fresh = nd.render([dict(A, tick=True), dict(B, refuse=True)], [])
        got = nd.parse(nd.carry_ticks(new, fresh))
        self.assertEqual([(r["tick"], r["refuse"]) for r in got], [(True, False), (False, True)])

    def test_issue_text_stays_under_the_limit(self):
        many = [dict(B, title="Arrêté " + "x" * 150, url=f"https://www.sante.gov.ma/Documents/{'d' * 80}{i}.pdf") for i in range(300)]
        self.assertLess(len(nd.render(many, [])), 65536)

    def test_months_without_a_tick_lose_nothing(self):
        """300 documents found one week, then silent sites and no tick: all still wait, and the issue stays small."""
        many = [dict(B, title=f"Arrêté {i}", url=f"https://www.sante.gov.ma/{'%D8%A7' * 60}{i}.pdf") for i in range(300)]
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "old.md").write_text("")
            (t / "res.json").write_text(json.dumps({"added": [], "refused": [], "failed": [], "notes": []}))
            a = argparse.Namespace(crawl=t / "crawl.json", result=t / "res.json", body=t / "old.md", out=str(t / "old.md"),
                                   comment=t / "c.md", library=None, repo_gb=1.0)
            with mock.patch.object(nd, "WAITING", t / "w.jsonl"), mock.patch.object(nd, "LOG", t / "log.tsv"), \
                 mock.patch.object(nd, "load", lambda: []), redirect_stdout(io.StringIO()):
                for found in (many, [], []):
                    (t / "crawl.json").write_text(json.dumps({"new": found, "pages": 5, "failed": []}))
                    nd.cmd_list(a)
                    body = (t / "old.md").read_text()
                    self.assertLess(len(body.encode()), 65536)
                    self.assertEqual([r["url"] for r in nd.parse(body) + nd.read_waiting()], [r["url"] for r in many])
                self.assertEqual((t / "c.md").read_text(), "")  # nothing new: no notification
                self.assertEqual([r["waiting"] for r in nd.read_log()], ["300"] * 3)

    def test_alerts(self):
        rows = [{"no_answer": "CAPM"}] * 3
        self.assertEqual(nd.alerts_for(9, ["CAPM"], 1, rows[:2], {}), ([], False))
        self.assertIn("CAPM", nd.alerts_for(9, ["CAPM"], 1, rows, {})[0][0])
        self.assertTrue(nd.alerts_for(0, [], 1, [], {})[1])
        self.assertFalse(nd.alerts_for(9, [], 4.3, [], {})[1])
        self.assertTrue(nd.alerts_for(9, [], 4.5, [], {})[1])

    def test_library_file_takes_its_typed_title_or_its_name(self):
        rows = [{"library": "/Documents", "ref": "/Documents/2026/12/Arrêté 12.pdf", "url": "https://www.sante.gov.ma/Documents/2026/12/a.pdf", "sp_title": t}
                for t in ("Arrêté n° 12", None)]
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "c.jsonl"
            f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            got = nd.library_records(f)
        self.assertEqual([(r["title"], r["year"]) for r in got], [("Arrêté n° 12", 2026), ("Arrêté 12", 2026)])

    def test_host_of_an_entry_without_address(self):
        self.assertEqual(nd.host(None), "")
        self.assertEqual(nd.host("https://auth-www.sante.gov.ma/a.pdf"), "sante.gov.ma")


class Adding(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = root = Path(self.tmp.name)
        (root / "data").mkdir()
        self.cat = root / "data/documents.yml"
        self.cat.write_text("documents:\n- {id: circulaire-n-4, title: Ancien, url: 'https://www.sante.gov.ma/old.pdf'}\n")
        self.files = {}

        def download(url, dest):
            kind, data = self.files[url]
            Path(dest).write_bytes(data)
            return kind
        self.patches = [mock.patch.object(nd, "ROOT", root), mock.patch.object(af, "ROOT", root), mock.patch.object(mc, "CAT", self.cat),
                        mock.patch.object(urlkey, "SKIPPED", root / "data/skip.txt"), mock.patch.object(af, "download", download),
                        mock.patch.object(nd, "crawled_hosts", lambda: {"sante.gov.ma"}),
                        mock.patch("detect_lang.detect", lambda d: (d["id"], "fr")), mock.patch.object(nd.subprocess, "run")]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def add(self, *items, gb=1.0):
        (self.root / "old.md").write_text(nd.render(list(items), []), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            nd.cmd_add(argparse.Namespace(body=self.root / "old.md", out=self.root / "r.json", repo_gb=gb))
        return json.loads((self.root / "r.json").read_text()), yaml.safe_load(self.cat.read_text())["documents"]

    def test_only_the_ticked_one_is_added(self):
        self.files[B["url"]] = ("application/pdf", pdf("b"))
        res, docs = self.add(A, dict(B, tick=True))
        self.assertEqual(res["added"], [B["title"]])
        self.assertEqual((docs[1]["id"], docs[1]["pages"], docs[1]["lang"]), ("circulaire-n-4-2", 3, "fr"))
        self.assertEqual((self.root / docs[1]["file"]).read_bytes(), self.files[B["url"]][1])  # byte for byte
        self.assertEqual(len(docs), 2)

    def test_same_file_becomes_a_mirror(self):
        self.files[A["url"]] = self.files[B["url"]] = ("application/pdf", pdf("same"))
        res, docs = self.add(dict(A, tick=True), dict(B, tick=True))
        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[1]["mirrors"][0]["url"], B["url"])
        self.assertEqual(len(list((self.root / "archive").rglob("*.pdf"))), 1)

    def test_bad_files_leave_nothing(self):
        cases = [("text/html", b"<!DOCTYPE html>" + b"x" * 2000), ("application/pdf", b"%PDF-1.4 broken" * 200), ("application/pdf", b"%PDF-")]
        for case in cases:
            self.files[B["url"]] = case
            res, docs = self.add(dict(B, tick=True))
            self.assertEqual((res["failed"], len(docs)), ([B["title"]], 1), case[1][:20])
            self.assertEqual([p for p in (self.root / "archive").rglob("*") if p.is_file()], [])

    def test_other_site_full_repository_and_refusal(self):
        res, docs = self.add(dict(B, tick=True, url="https://evil.example/b.pdf"))
        self.assertIn("hors des sites suivis", res["notes"][0])
        res, docs = self.add(dict(B, tick=True), gb=4.6)
        self.assertEqual((res["added"], res["failed"]), ([], [B["title"]]))
        res, docs = self.add(dict(B, refuse=True), dict(A, tick=True, refuse=True))
        self.assertEqual(res["refused"], [B["title"]])
        self.assertEqual(urlkey.skipped_keys(urlkey.SKIPPED), {urlkey.key(B["url"])})
        self.assertEqual(len(docs), 1)


if __name__ == "__main__":
    unittest.main()
