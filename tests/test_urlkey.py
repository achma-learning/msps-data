"""One key per address: in Python, and the same in the userscript. And the build sees every backup."""
import io, json, re, shutil, subprocess, sys, unittest
from concurrent.futures import Future
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import crawl_sources as cs  # noqa: E402
from urlkey import catalogue_keys, key, skipped_keys  # noqa: E402

SAME = [  # every spelling in a line is one file
    ["https://www.sante.gov.ma/Documents/2026/12/Guide%20l%27he%CC%81patite%20B%20VF.pdf",
     "http://auth-www.sante.gov.ma/Documents/2026/12/Guide%20l'h%C3%A9patite%20b%20VF.pdf#page=2",
     "https://sante.gov.ma/Documents/2026/12/Guide l'hépatite B VF.pdf?csf=1&e=abc"],
    ["https://inh.ma/?page_id=148", "https://www.inh.ma/?page_id=148#top"],
    ["https://www.capm-sante.ma/revue/1/", "https://capm-sante.ma/revue/1"],
]


class TestKey(unittest.TestCase):
    def test_same_file_same_key(self):
        for urls in SAME:
            self.assertEqual(len({key(u) for u in urls}), 1, urls)
        self.assertEqual(len({key(u[0]) for u in SAME}), len(SAME))
        self.assertNotEqual(key("https://inh.ma/?page_id=148"), key("https://inh.ma/?page_id=103"))

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_userscript_has_the_same_rule(self):
        js = (ROOT / "docs/assets/msps-helper.user.js").read_text(encoding="utf-8")
        fn = re.search(r"  function key\(url\) \{.*?\n  \}\n", js, re.S).group(0)
        docs = yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
        urls = [u for group in SAME for u in group] + [d["url"] for d in docs if d.get("url")]
        out = subprocess.run(["node", "-e", fn + "console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(key)))"],
                             input=json.dumps(urls), capture_output=True, text=True, check=True).stdout
        self.assertEqual([(u, k) for u, k in zip(urls, json.loads(out)) if k != key(u)], [])

    def run_js(self, name, arg, *helpers):
        js = (ROOT / "docs/assets/msps-helper.user.js").read_text(encoding="utf-8")
        fn = "".join(re.search(rf"  function {n}\(.*?\n  \}}\n", js, re.S).group(0) for n in (name, *helpers))
        return json.loads(subprocess.run(["node", "-e", fn + f"console.log(JSON.stringify({name}(JSON.parse(require('fs').readFileSync(0,'utf8')))))"],
                                         input=json.dumps(arg), capture_output=True, text=True, check=True).stdout)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_userscript_reads_the_weekly_issue(self):
        import new_documents as nd
        recs = [{"title": "Guide [B] (2026)", "url": "https://www.sante.gov.ma/a (1).pdf", "source": "x"},
                {"title": "Bulletin", "url": "https://www.sante.gov.ma/BEH-G&IRA.pdf", "source": "x", "tick": True}]
        got = self.run_js("waitingIn", nd.render(recs, []))
        self.assertEqual([key(u) for u in got], [key(r["url"]) for r in recs])

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_userscript_follows_only_lists_of_the_drh_site(self):
        js = (ROOT / "docs/assets/msps-helper.user.js").read_text(encoding="utf-8")
        code = re.search(r"  const PAGE = .*\n", js).group(0) + re.search(r"  function pageIn\(.*?\n  \}\n", js, re.S).group(0)
        links = {"/Pages/EAP_D.aspx": "EAP_D", "https://drh.h.ma/pages/ConcoursRegion/F%C3%A9s-Mekn%C3%A8s.aspx?x=1": "ConcoursRegion/Fés-Meknès",
                 "/Pages/AC_D_Admin.aspx": "AC_D_Admin", "/Pages/EAP_D_Medical_Ts.aspx": None, "/Pages/Accueil.aspx": None,
                 "https://other.ma/Pages/EAP_D.aspx": None, "/Docs/EAP_D.pdf": None, "javascript:void(0)": None, "/Pages/%E9.aspx": None}
        out = subprocess.run(["node", "-e", code + "console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(h => pageIn(h, 'https://drh.h.ma/Pages/a.aspx'))))"],
                             input=json.dumps(list(links)), capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), list(links.values()))

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_userscript_reads_the_drh_list(self):
        csv = ("\ufefffichier,etat,octets,sha256,date,adresse\r\na.pdf,ok,1,f,2026-12-26,https://h.ma/a.pdf\r\n"
               'b.pdf,erreur 404,,,2026-12-26,https://h.ma/b.pdf\r\n"c,1.pdf",ok,1,f,2026-12-26,"https://h.ma/c,1.pdf"\r\n')
        self.assertEqual(self.run_js("savedIn", csv, "rowsOf"), ["https://h.ma/a.pdf", "https://h.ma/c,1.pdf"])
        self.assertEqual(self.run_js("deadIn", csv, "rowsOf"), ["https://h.ma/b.pdf"])
        self.assertEqual(self.run_js("savedIn", "autre,fichier\n1,2\n", "rowsOf"), [])

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_userscript_reads_the_waiting_room(self):
        csv = ('title,url,year,source,status,file,sha256,size,saved,last_error\n"Guide, ""A""",https://h.ma/a.pdf,,x,waiting,files/a.pdf,f,1,2027-01-01,\n'
               "B,https://h.ma/b.pdf,,x,in the wiki,files/b.pdf,f,1,2027-01-01,\nC,https://h.ma/c.pdf,,x,waiting,,,,,2027-01-01: no answer\n")
        self.assertEqual(self.run_js("roomIn", csv, "rowsOf"), [{"url": "https://h.ma/a.pdf", "title": 'Guide, "A"', "file": "files/a.pdf"},
                                                                {"url": "https://h.ma/c.pdf", "title": "C", "file": ""}])

    def test_mirrors_and_duplicates_are_known(self):
        k = catalogue_keys([{"id": "a", "url": "https://x.ma/1.pdf", "mirrors": [{"url": "https://x.ma/2.pdf"}]},
                            {"id": "b", "url": "https://x.ma/3.pdf", "duplicate_of": "a"}])
        self.assertEqual(k, {"x.ma/1.pdf": "a", "x.ma/2.pdf": "a", "x.ma/3.pdf": "a"})
        self.assertGreater(len(skipped_keys()), 1000)


class TestCrawl(unittest.TestCase):
    def pages(self, answers, **site):
        first = Future()
        with mock.patch.object(cs, "fetch", lambda u: answers[u]), redirect_stderr(io.StringIO()), cs.cf.ThreadPoolExecutor(2) as pool:
            first.set_result(cs.try_fetch("https://s.ma/a"))
            return cs.pages_of({"url": "https://s.ma/a", **site}, pool, first)

    def test_follows_sub_pages_once(self):
        got, missed = self.pages({"https://s.ma/a": '<a href="/r/1"><a href="/r/2">', "https://s.ma/r/1": '<a href="/r/2"><a href="/r/3">',
                                  "https://s.ma/r/2": "", "https://s.ma/r/3": ""}, follow=r"/r/\d")
        self.assertEqual([u.removeprefix("https://s.ma") for u, _ in got], ["/a", "/r/1", "/r/2", "/r/3"])
        self.assertEqual(missed, 0)

    def test_a_robot_check_is_not_an_answer(self):
        got, missed = self.pages({"https://s.ma/a": "<html><title>One moment, please...</title>"})
        self.assertEqual((got, missed), ([], 1))


class TestBackups(unittest.TestCase):
    def test_every_document_has_its_backup(self):
        tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "archive"], capture_output=True, text=True)
        if tracked.returncode:
            self.skipTest("not a git clone")
        files = set(tracked.stdout.split("\0"))
        docs = yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
        self.assertEqual([d["id"] for d in docs if not d.get("duplicate_of") and d.get("file") not in files], [])


if __name__ == "__main__":
    unittest.main()
