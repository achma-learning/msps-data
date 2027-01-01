"""Tests for the Internet Archive scripts, against a fake archive.org and a fake clock (no network).

Run from the repo root:  python3 -m unittest discover -s tests -v
Needs: pyyaml, requests (pymupdf only for modified backups, which these tests do not use).
"""
import csv, datetime, hashlib, io, os, sys, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ia_upload as up  # noqa: E402
import wayback_save as wb  # noqa: E402

TODAY = datetime.date.today().isoformat()
YESTERDAY = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()


class Pure(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(up.classify("HTTPError: error uploading x.pdf, Please reduce your request rate. - "
                                     "Your upload of y from username z appears to be spam."), "throttle")
        self.assertEqual(up.classify("Please reduce your request rate. - total_tasks_queued exceeds global_limit"), "throttle")
        self.assertEqual(up.classify("RuntimeError: s3 is overloaded (check_limit)"), "throttle")
        self.assertEqual(up.classify("Uploaded content is unacceptable - Syntax error detected in pdf data"), "bad-content")
        self.assertEqual(up.classify("ReadTimeout: HTTPSConnectionPool(host='s3.us.archive.org'): Read timed out."), "timeout")
        self.assertEqual(up.classify("HTTP 500"), "other")

    def test_safe_hides_email_and_keys(self):
        with mock.patch.dict(os.environ, {"IA_ACCESS_KEY": "AKEY123", "IA_SECRET_KEY": "SKEY456"}):
            out = up.safe("upload from username someone@example.org failed AKEY123:SKEY456\nnext line")
        for secret in ("someone@example.org", "AKEY123", "SKEY456", "\n"):
            self.assertNotIn(secret, out)

    def test_error_due(self):
        self.assertTrue(up.error_due(None))
        self.assertFalse(up.error_due({"status": "permanent", "last_try": "2000-01-01"}))
        self.assertFalse(up.error_due({"status": "retry", "last_try": TODAY}))
        self.assertTrue(up.error_due({"status": "retry", "last_try": YESTERDAY}))

    def test_priority_modified_first(self):
        docs = [{"id": "c"}, {"id": "b", "guides2print": True}, {"id": "a", "compressed": True}]
        self.assertEqual([d["id"] for d in sorted(docs, key=up.priority)], ["a", "b", "c"])

    def test_wayback_blocked_rows_do_not_run_out_of_tries(self):
        old = (datetime.date.today() - datetime.timedelta(days=8)).isoformat()
        d = {"url": "https://x/a.pdf"}
        row = {"url": d["url"], "status": "error:error:blocked-user", "tries": "9", "last_try": old}
        self.assertTrue(wb.needs_work(d, row))
        self.assertFalse(wb.needs_work(d, dict(row, last_try=TODAY)))
        self.assertFalse(wb.needs_work(d, dict(row, status="error:HTTP 503", tries="3")))
        self.assertTrue(wb.needs_work(d, dict(row, status="error:HTTP 503", tries="1")))


class Clock:
    def __init__(self):
        self.t = 1000.0

    def monotonic(self):
        return self.t

    def sleep(self, s):
        self.t += max(0, s)


class FakeItem:
    def __init__(self, store, ident, script):
        self.store, self.ident, self.script = store, ident, script
        rec = store.get(ident)
        self.exists = rec is not None
        self.metadata = dict(rec["metadata"]) if rec else {}
        self.files = [{"name": n, "md5": m} for n, m in rec["files"].items()] if rec else []

    def modify_metadata(self, md):
        self.store[self.ident]["metadata"].update(md)

    def upload(self, files, metadata=None, **kw):
        (name, path), = files.items()
        outcome = self.script.pop(0) if self.script else "ok"
        stored = outcome in ("ok", "timeout-stored")
        if outcome == "bad" and name.endswith(".pdf"):
            raise RuntimeError("HTTPError: Uploaded content is unacceptable - Syntax error detected in pdf data")
        if stored or outcome == "bad":
            rec = self.store.setdefault(self.ident, {"metadata": dict(metadata), "files": {}})
            rec["files"][name] = hashlib.md5(Path(path).read_bytes()).hexdigest()
        if outcome == "spam":
            raise RuntimeError("HTTPError: error uploading x, Please reduce your request rate. - Your upload of "
                               "y from username owner@example.org appears to be spam.")
        if outcome.startswith("timeout"):
            raise RuntimeError("ReadTimeout: HTTPSConnectionPool(host='s3.us.archive.org'): Read timed out.")
        return []


class FakeSession:
    def __init__(self, scripts):
        self.store, self.scripts, self.uploads = {}, scripts, 0

    def s3_is_overloaded(self, identifier=None, access_key=None):
        return False

    def get_item(self, ident):
        item = FakeItem(self.store, ident, self.scripts.setdefault(ident, []))
        real = item.upload

        def counted(*a, **k):
            self.uploads += 1
            return real(*a, **k)
        item.upload = counted
        return item


class MainLoop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "data").mkdir(); (root / "hooks").mkdir(); (root / "archive" / "t").mkdir(parents=True)
        (root / "mkdocs.yml").write_text("site_url: https://example.org/site/\n")
        (root / "hooks" / "generate_pages.py").write_text('THEMES = {"t": ("Thème", ":x:")}\n')
        docs = []
        for i in range(6):
            f = root / "archive" / "t" / f"doc{i}.pdf"
            f.write_bytes(b"%PDF-1.4 fake " + bytes([i]) * 50)
            docs.append(f"  - {{id: doc{i}, title: Doc {i}, year: 2020, theme: t, type: Guide, "
                        f"url: 'https://example.org/doc{i}.pdf', file: archive/t/doc{i}.pdf}}")
        (root / "data" / "documents.yml").write_text("documents:\n" + "\n".join(docs) + "\n")
        self.root = root
        self.patches = [mock.patch.object(up, "ROOT", root), mock.patch.object(up, "STATE", root / "data/ia_items.tsv"),
                        mock.patch.object(up, "ERRORS", root / "data/ia_errors.tsv")]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def run_main(self, session, *args):
        clock = Clock()
        fake_ia = mock.MagicMock(); fake_ia.get_session.return_value = session
        argv = ["ia_upload.py", *args]
        with mock.patch.dict(sys.modules, {"internetarchive": fake_ia}), mock.patch.object(sys, "argv", argv), \
                mock.patch.object(up.time, "monotonic", clock.monotonic), mock.patch.object(up.time, "sleep", clock.sleep), \
                mock.patch.object(up.signal, "signal"), \
                mock.patch.dict(os.environ, {"IA_ACCESS_KEY": "AK", "IA_SECRET_KEY": "SK", "GITHUB_STEP_SUMMARY": ""}), \
                redirect_stdout(io.StringIO()) as out:
            self.code = up.main()
        def rows(p):
            if not p.exists():
                return {}
            with p.open(encoding="utf-8", newline="") as f:
                return {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}
        return out.getvalue(), rows(self.root / "data/ia_items.tsv"), rows(self.root / "data/ia_errors.tsv"), clock

    def test_short_blip_retried_after_3_min(self):
        s = FakeSession({"msps-maroc-doc1": ["spam", "ok"]})
        out, items, errors, clock = self.run_main(s)
        self.assertEqual(len(items), 6)                      # all six uploaded, doc1 on its second try
        self.assertEqual(errors, {})
        self.assertIn("retrying in 3 min", out)
        self.assertIn("open again after", out)
        self.assertNotIn("owner@example.org", out)           # the account e-mail never reaches the log
        self.assertLess(clock.t - 1000, 30 * 60)             # no 45-min wait for a blip

    def test_penalty_waits_it_out_and_halves_the_speed(self):
        s = FakeSession({"msps-maroc-doc0": ["spam", "spam", "ok"]})
        out, items, errors, clock = self.run_main(s, "--spacing", "90")
        self.assertEqual(len(items), 6)
        self.assertIn("retrying in 44 min", out)
        self.assertIn("one upload every 180 s", out)         # doubled once for the block, not per refusal
        self.assertNotIn("one upload every 360 s", out)
        self.assertGreaterEqual(clock.t - 1000, (3 + 44) * 60)

    def test_pace_speeds_up_after_successes(self):
        s = FakeSession({})
        out, items, errors, clock = self.run_main(s, "--spacing", "90", "--step", "3", "--min-spacing", "80")
        self.assertIn("gap  87 s", out)                      # first success: 90 - 3
        self.assertIn("gap  80 s", out)                      # never below the floor
        self.assertIn("pace at the end one upload every 80 s", out)

    def test_remembers_the_pace_that_caused_a_block(self):
        s = FakeSession({"msps-maroc-doc0": ["spam", "spam", "ok"]})
        out, items, errors, _ = self.run_main(s, "--spacing", "90", "--step", "30", "--min-spacing", "30")
        self.assertIn("gap 150 s", out)                      # 180 after the block, then faster ...
        self.assertIn("gap 112 s", out)                      # ... but not below 1.25 x 90
        self.assertNotIn("gap  90 s", out)

    def test_long_block_stops_the_day(self):
        s = FakeSession({f"msps-maroc-doc{i}": ["spam"] * 10 for i in range(6)})
        out, items, errors, _ = self.run_main(s, "--max-blocked", "60")
        self.assertIn("refused for more than 60 min in a row", out)   # 3 + 44 = 47, then +15 > 60
        self.assertEqual(items, {})
        self.assertEqual(up.load_status()["result"], "refused")
        self.assertEqual(self.code, 1)                       # a run that sent nothing turns the job red
        with redirect_stdout(io.StringIO()) as n, redirect_stderr(io.StringIO()), mock.patch.object(sys, "argv", ["x", "--count"]):
            up.main()
        self.assertEqual(n.getvalue().strip(), "0")          # then a week of rest ...
        with redirect_stdout(io.StringIO()) as n, mock.patch.object(sys, "argv", ["x", "--count", "--force"]):
            up.main()
        self.assertEqual(n.getvalue().strip(), "6")          # ... unless the owner asks
        old = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        self.assertFalse(up.resting({"result": "refused", "last_try": old}))

    def test_one_file_taken_reopens(self):
        (self.root / "data/ia_status.tsv").write_text("result\tsince\tlast_try\nrefused\t2026-12-24\t2026-12-24\n")
        self.run_main(FakeSession({}), "--limit", "1")
        self.assertEqual((up.load_status()["result"], self.code), ("open", 0))

    def test_timeout_but_stored_counts_as_uploaded(self):
        s = FakeSession({"msps-maroc-doc0": ["timeout-stored"]})
        out, items, errors, _ = self.run_main(s, "--only", "doc0")
        self.assertEqual(items["doc0"]["file"], "doc0.pdf")
        self.assertEqual(s.uploads, 1)                       # checked, not uploaded twice
        self.assertEqual(errors, {})

    def test_timeout_lost_twice_is_a_retry_error(self):
        s = FakeSession({"msps-maroc-doc0": ["timeout-lost", "timeout-lost"]})
        out, items, errors, _ = self.run_main(s, "--only", "doc0")
        self.assertNotIn("doc0", items)
        self.assertEqual(errors["doc0"]["status"], "retry")

    def test_malformed_pdf_goes_up_zipped(self):
        s = FakeSession({"msps-maroc-doc2": ["bad", "ok"]})
        out, items, errors, _ = self.run_main(s, "--only", "doc2")
        self.assertEqual(items["doc2"]["file"], "doc2.pdf.zip")
        self.assertIn("doc2.pdf.zip", s.store["msps-maroc-doc2"]["files"])

    def test_already_there_is_recorded_without_upload(self):
        s = FakeSession({})
        digest = hashlib.md5((self.root / "archive/t/doc3.pdf").read_bytes()).hexdigest()
        s.store["msps-maroc-doc3"] = {"metadata": {"msps_data_id": "doc3"}, "files": {"doc3.pdf": digest}}
        out, items, errors, _ = self.run_main(s, "--only", "doc3")
        self.assertEqual(s.uploads, 0)
        self.assertEqual(items["doc3"]["file"], "doc3.pdf")

    def test_someone_elses_identifier_is_permanent(self):
        s = FakeSession({})
        s.store["msps-maroc-doc4"] = {"metadata": {"msps_data_id": "other"}, "files": {}}
        out, items, errors, _ = self.run_main(s, "--only", "doc4")
        self.assertEqual(errors["doc4"]["status"], "permanent")

    def test_stops_for_the_day_after_max_refusals_and_resumes_next_run(self):
        s = FakeSession({f"msps-maroc-doc{i}": ["spam"] * 10 for i in range(6)})
        out, items, errors, _ = self.run_main(s, "--max-refusals", "2")
        self.assertEqual(items, {})
        self.assertEqual(errors, {})                         # a refusal is not the document's fault
        self.assertIn("refused 3 times", out)
        s.scripts = {}                                       # next day archive.org accepts again
        out, items, errors, _ = self.run_main(s)
        self.assertEqual(len(items), 6)


if __name__ == "__main__":
    unittest.main()


class ArchiveExt(unittest.TestCase):
    """archive_files.ext_for: the backup's extension must match its content."""
    def test_ext_for(self):
        import archive_files as af
        self.assertEqual(af.ext_for("https://x.org/a/guide.pdf", "application/pdf"), "pdf")
        # WHO microdata links have no extension and come as application/octet-stream: sniff the bytes
        self.assertEqual(af.ext_for("https://x.org/catalog/544/download/4062", "application/octet-stream", b"%PDF-1.6"), "pdf")
        self.assertEqual(af.ext_for("https://x.org/catalog/544/download/4062", "application/octet-stream", b"\x89PNG\r\n"), "png")
        self.assertEqual(af.ext_for("https://x.org/catalog/544/download/4062", "application/octet-stream", b"????"), "bin")
        # a query string is not part of the extension
        self.assertEqual(af.ext_for("https://cdn.x.org/docs/report-final.pdf?sfvrsn=d0_3&download=true", "binary/octet-stream"), "pdf")
        self.assertEqual(af.ext_for("https://x.org/f/Loi.DOC", ""), "doc")
        # hcp.ma /file/NNN/ links: RTF by its first bytes, Office files by the folder inside the zip
        self.assertEqual(af.ext_for("https://www.hcp.ma/attachment/2234078/", "application/octet-stream", b"{\\rtf1\\an"), "rtf")
        import tempfile, zipfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            for inner, want in (("xl/workbook.xml", "xlsx"), ("word/document.xml", "docx"), ("data.csv", "zip")):
                z = Path(td) / want
                with zipfile.ZipFile(z, "w") as f:
                    f.writestr("[Content_Types].xml", "<x/>")
                    f.writestr(inner, "<x/>")
                self.assertEqual(af.ext_for("https://www.hcp.ma/file/245768/", "application/octet-stream", z.read_bytes()[:8], z), want)
