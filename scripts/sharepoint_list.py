#!/usr/bin/env python3
"""List every file in the sante.gov.ma document libraries that the catalogue lacks (SharePoint REST API).

Why: sante.gov.ma is a SharePoint 2013 site. Its pages link only part of the files, but its anonymous
REST API lists every library and every file in it (6,809 files on 2026-12-19). This is how the 2026-12-19
batch (572 documents) was found. See search.md, method 3.

Usage:
  python3 scripts/sharepoint_list.py                  # -> data/sharepoint_candidates.jsonl
  python3 scripts/sharepoint_list.py --webs "" Reglementation   # only these sub-sites

What it does:
  1. For each sub-site ("web"), GET /<web>/_api/web/lists → document libraries (BaseTemplate 101/109).
  2. For each library, GET .../GetList('<root>')/items?$select=FileRef,Title,Created&$top=500, following odata.nextLink.
     `Title` is the description typed by the site's editors: often a far better title than the file name
     (legal texts: "Arrêté du ministre de la santé n° 2518-05 du 5 septembre 2005 fixant …").
  3. Keeps document files (pdf, doc(x), xls(x), ppt(x)) whose path is neither a `url` nor a `mirrors` URL of
     data/documents.yml, nor in data/sharepoint_skipped.txt (files reviewed and left out on purpose).
Then review the candidates by hand (scope: MSPS documents for readers, not tenders/CVs/speeches/press
releases), download, de-duplicate (sha256, then page count + text), and add them to the catalogue.

Known limits (2026-12-19): /_api/web/webs → 401 (sub-sites must be listed by hand, see WEBS),
/sites/Ar/_api → 401 (Arabic site), /_api/search/query → 500, robots.txt and sitemap.xml → 404.
"""
import argparse, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
H = "https://www.sante.gov.ma"
# sub-sites that answered on 2026-12-19 ("" = root site)
WEBS = ["", "Reglementation", "Publications", "Publications/Guides-Manuels", "Publications/Etudes_enquete",
        "Publications/Bulletins", "Medicaments", "Programmes", "revuepresse/dossiersante", "Docs", "Ministere"]
SKIP_LIBS = ("Style Library", "FormServerTemplates", "SiteCollectionImages", "_catalogs", "Translation Packages")
DOC_EXT = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx"}

def get(url, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={"Accept": "application/json;odata=nometadata", "User-Agent": "Mozilla/5.0"})
            return json.load(urllib.request.urlopen(r, timeout=120))
        except Exception as e:  # the server is slow and sometimes drops connections
            err = e; time.sleep(3 * (i + 1))
    raise err

def key(u):
    p = urllib.parse.urlparse(u.replace("auth-www", "www"))
    return urllib.parse.unquote(p.path).lower()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--webs", nargs="*", default=WEBS)
    ap.add_argument("--out", default=str(ROOT / "data" / "sharepoint_candidates.jsonl"))
    a = ap.parse_args()
    docs = yaml.safe_load((ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]
    known = {key(u) for d in docs for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []] if u and "sante.gov.ma" in u}
    skipped_file = ROOT / "data" / "sharepoint_skipped.txt"
    if skipped_file.exists():
        known |= {key(l.split(" | ")[0]) for l in skipped_file.read_text(encoding="utf-8").splitlines() if l.startswith("http")}
    total = new = 0
    with open(a.out, "w", encoding="utf-8") as out:
        for web in a.webs:
            base = f"{H}/{web}".rstrip("/")
            try:
                lists = get(base + "/_api/web/lists?$select=Title,ItemCount,BaseTemplate,RootFolder/ServerRelativeUrl&$expand=RootFolder")["value"]
            except Exception as e:
                print(f"web {web!r}: {e}", file=sys.stderr); continue
            for l in lists:
                root = l["RootFolder"]["ServerRelativeUrl"]
                if l["BaseTemplate"] not in (101, 109) or not l["ItemCount"] or any(s in root for s in SKIP_LIBS):
                    continue
                url = f"{base}/_api/web/GetList('{urllib.parse.quote(root)}')/items?$select=FileRef,FSObjType,Title,Created&$top=500"
                n = 0
                while url:
                    try:
                        j = get(url)
                    except Exception as e:
                        print(f"library {root}: {e}", file=sys.stderr); break
                    for it in j["value"]:
                        ref = it.get("FileRef") or ""
                        if it.get("FSObjType") == 1 or ref.rsplit(".", 1)[-1].lower() not in DOC_EXT:
                            continue
                        total += 1
                        if ref.lower() in known:
                            continue
                        n += 1; new += 1
                        out.write(json.dumps({"library": root, "ref": ref, "url": H + urllib.parse.quote(ref),
                                              "sp_title": it.get("Title"), "created": it.get("Created")}, ensure_ascii=False) + "\n")
                    url = j.get("odata.nextLink")
                if n:
                    print(f"{root}: {n} new", file=sys.stderr, flush=True)
    print(f"{total} document files on the site, {new} not in the catalogue -> {a.out}")

if __name__ == "__main__":
    main()
