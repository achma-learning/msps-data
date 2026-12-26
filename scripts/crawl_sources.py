#!/usr/bin/env python3
"""Re-crawl the sites listed in relevant-website.txt and add any new document links to the catalogue.

Usage:
  python3 scripts/crawl_sources.py               # only sites whose last_checked is older than 6 months (or never)
  python3 scripts/crawl_sources.py --all         # every crawl=yes site, now
  python3 scripts/crawl_sources.py --only capm   # sites whose URL or name contains this text
  python3 scripts/crawl_sources.py --dry-run     # print what's new, change nothing
  python3 scripts/crawl_sources.py --all --dry-run --report new.md   # also write the list as Markdown
                                                 # (used every week by .github/workflows/new-documents.yml)

What it does per site: fetch the page (and sub-pages matching `follow=`), extract document links
(pdf/doc/xls/ppt/images) with their titles, strip the `auth-` bug, drop links already known
(a `url` or a `mirrors` address of data/documents.yml, or a file left out on purpose in
data/sharepoint_skipped.txt), write them to data/new_links.jsonl, merge with scripts/make_catalogue.py,
and set `last_checked` to today in relevant-website.txt (only for the sites that answered).
Pages are fetched 4 at a time: faster, and still light for the ministry's server.
Afterwards run scripts/archive_files.py to back the new files up.
"""
import argparse, concurrent.futures as cf, datetime, html, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse, quote, unquote
import yaml

from urlkey import catalogue_keys, key, skipped_keys

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "relevant-website.txt"
CAT = ROOT / "data" / "documents.yml"
OUT = ROOT / "data" / "new_links.jsonl"
DOC = re.compile(r"\.(pdf|docx?|xlsx?|pptx?|png|jpe?g)(\?|$)", re.I)
GENERIC = re.compile(r"^(t[ée]l[ée]charger|download|cliquez ici|ici|lire la suite|voir|pdf|\d+)?$", re.I)
SAFE = ":/()',&=+$!*@;~"
WORKERS = 4
BOT_CHECK = re.compile(r"<title>\s*(?:One moment, please|Just a moment)", re.I)

def norm_url(u):
    u = re.sub(r"^(https?://)auth-", r"\1", u, flags=re.I)  # sante.gov.ma "auth-" bug
    u = re.sub(r"\?csf=1.*$", "", u)
    return quote(unquote(u), safe=SAFE)

def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("​", "")
    s = re.sub(r"^\s*==>\s*", "", s)
    s = re.sub(r"^\s*(?:\d{1,2}\s*)?[-–•]\s*", "", s)  # list bullets like "-Arrêté", "1-Arrêté", "- Dahir"
    return re.sub(r"\s+", " ", s).strip()

def fetch(url):
    r = subprocess.run(["curl", "-sSL", "--fail", "-m", "90", "-A", "Mozilla/5.0", url], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="ignore").strip())
    return r.stdout.decode("utf-8", errors="ignore")

def year_of(url, title):
    m = re.search(r"/(?:Documents|PublishingImages)/(?:[^/]*/)?((?:19|20)\d\d)/", unquote(url))
    if m:
        return int(m.group(1))
    ys = re.findall(r"(?<!\d)(20[0-3]\d|19[5-9]\d)(?!\d)", title + " " + unquote(url.rsplit("/", 1)[-1]))
    return int(ys[-1]) if ys else None

def links_in(page_html, page_url, capm_titles, sehati_titles=False, pages_re=None):
    """(url, title, is_web_page) for every document link — and, with pages_re, every link to a
    web page whose path matches it (saved later as a PDF by scripts/snapshot_pages.py)."""
    out = []
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page_html, re.S):
        href, inner = m.group(1), m.group(2)
        url = norm_url(urljoin(page_url, html.unescape(href).strip()))
        web = bool(pages_re and re.search(pages_re, urlparse(url).path) and urlparse(url).netloc == urlparse(page_url).netloc)
        if not (DOC.search(url) or web):
            continue
        title = clean(inner)
        if web and GENERIC.match(title):  # CAPM alerts: image link, title in the next div.titreactelem
            near = re.search(r'class="titreactelem">(.*?)</div>', page_html[m.end():m.end() + 800], re.S)
            if near:
                title = clean(near.group(1))
            date = re.search(r'class="[^"]*dateact[^"]*">\s*<div>\s*(\d\d)-(\d\d)\s*</div>', page_html[m.end():m.end() + 800])
            if date:
                title += f" ({date.group(1)}/20{date.group(2)})"
        if web:
            out.append((url, title, True))
            continue
        if capm_titles or GENERIC.match(title):
            near = re.search(r'class="[^"]*Titre(?:Conduite|Revue)[^"]*"[^>]*>(.*?)</div>', page_html[m.end():m.end() + 1500], re.S)
            if near:
                title = clean(near.group(1))
                # CAPM journal (/revue/N): issue number and date follow the title, e.g. "N°55-2023"
                num = re.match(r'\s*<div class="[^"]*dateRevue[^"]*"[^>]*>(.*?)</div>', page_html[m.end() + near.end():], re.S)
                if num and clean(num.group(1)):
                    title = f"Revue Toxicologie Maroc {clean(num.group(1))} : {title}"
        if sehati_titles:  # sehati.gov.ma/support: <div class='name'>TITLE</div> … href='/uploads/…'
            names = re.findall(r"class='name'>(.*?)</div>", page_html[max(0, m.start() - 1500):m.start()], re.S)
            if names:
                title = clean(names[-1])
        if GENERIC.match(title):
            title = unquote(url.rsplit("/", 1)[-1]).rsplit(".", 1)[0]
        out.append((url, title, False))
    # clickable image maps (e.g. the rabies-centres map of Morocco): <area href=… title=…>
    for m in re.finditer(r"<area\b[^>]*>", page_html, re.I):
        tag = m.group(0)
        href = re.search(r'href="([^"]+)"', tag)
        if not href:
            continue
        url = norm_url(urljoin(page_url, html.unescape(href.group(1)).strip()))
        if DOC.search(url) and url not in {u for u, _, _ in out}:
            t = re.search(r'(?:title|alt)="([^"]+)"', tag)
            title = clean(t.group(1)) if t else unquote(url.rsplit("/", 1)[-1]).rsplit(".", 1)[0]
            out.append((url, title, False))
    return out

def issue_year(title):
    m = re.match(r"Revue Toxicologie Maroc N°\s*\d+\s*-\s*((?:19|20)\d\d)", title)
    return int(m.group(1)) if m else None

def parse_sites():
    sites = []
    for i, line in enumerate(SITES.read_text(encoding="utf-8").splitlines()):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in line.split(" | ")]
        f = dict(p.split("=", 1) for p in parts[2:] if "=" in p)
        sites.append({"line": i, "url": parts[0], "name": parts[1], **f})
    return sites

def due(s, months=6):
    lc = s.get("last_checked", "never")
    if not re.match(r"\d{4}-\d\d-\d\d$", lc):
        return True
    return (datetime.date.today() - datetime.date.fromisoformat(lc)).days > months * 30.5

def try_fetch(url):
    try:
        h = fetch(url)
        if BOT_CHECK.search(h[:5000]):  # sehati.gov.ma, capm-sante.ma, at times: status 200, but not the page
            raise RuntimeError("robot check instead of the page; try again later or from a browser")
        return h
    except Exception as e:
        print(f"  ! {url}: {e}", file=sys.stderr)
        return None

def pages_of(s, pool, first):
    """A site's start page, then the sub-pages that match `follow=`, level by level (80 at most):
    ([(url, html)], number of pages that gave no answer)."""
    host, seen, out = urlparse(s["url"]).netloc, {s["url"]}, []
    level = [(s["url"], first.result())]
    while level:
        level = [(p, h) for p, h in level if h is not None]
        out += level
        todo = []
        if s.get("follow", "-") != "-":
            for p, h in level:
                for sub in re.findall(r'href="(' + s["follow"] + ')"', h):
                    u = urljoin(p, html.unescape(sub))
                    if urlparse(u).netloc == host and u not in seen and len(seen) < 80:
                        seen.add(u); todo.append(u)
        level = list(zip(todo, pool.map(try_fetch, todo)))
    return out, len(seen) - len(out)

def report(new, failed):
    """Markdown list of the new links, one section per source."""
    out = [f"{len(new)} document(s) absent(s) du wiki."]
    for src in dict.fromkeys(r["source"] for r in new):
        out += ["", f"### {src}", ""]
        for r in (r for r in new if r["source"] == src):
            title = re.sub(r"([\[\]<])", r"\\\1", r["title"]).replace("@", "＠")  # no GitHub notification by accident
            out.append(f"- [ ] [{title}](<{r['url']}>)" + (f" ({r['year']})" if r["year"] else ""))
    if failed:
        out += ["", "Sans réponse, à revoir plus tard :", ""] + [f"- {f}" for f in failed]
    return "\n".join(out) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", type=Path, help="also write the new links to this Markdown file")
    a = ap.parse_args()
    known = set()
    if CAT.exists():
        known = set(catalogue_keys(yaml.safe_load(CAT.read_text(encoding="utf-8"))["documents"])) | skipped_keys()
    sites = [s for s in parse_sites() if s.get("crawl") == "yes"]
    if a.only:
        sites = [s for s in sites if a.only.lower() in (s["url"] + s["name"]).lower()]
    elif not a.all:
        sites = [s for s in sites if due(s)]
    new, seen, checked, failed = [], set(known), [], []
    pool = cf.ThreadPoolExecutor(WORKERS)
    first = {s["url"]: pool.submit(try_fetch, s["url"]) for s in sites}
    for s in sites:
        extra = s.get("extra", "-")
        pages, missed = pages_of(s, pool, first[s["url"]])
        if missed:
            failed.append(f"{s['name']} ({missed} page(s))")
        for p, h in pages:
            opts = extra.split(",")
            pages_re = next((o.split("=", 1)[1] for o in opts if o.startswith("pages=")), None)
            for url, title, web in links_in(h, p, "titles=capm" in extra, "titles=sehati" in extra, pages_re):
                if key(url) in seen or "." not in urlparse(url).netloc:  # known, or a broken link (https://documents/…)
                    continue
                seen.add(key(url))
                rec = {"title": title, "url": url, "year": issue_year(title) or year_of(url, title), "source": s["source"], "source_page": p}
                opts = extra.split(",")
                if "legal" in opts:
                    rec["legal"] = True
                if web:
                    rec["snapshot"] = True
                for o in opts:
                    if o.startswith("publisher="):
                        rec["publisher"] = o.split("=", 1)[1]
                new.append(rec)
        if not missed:  # else keep the old last_checked, so that the next run tries again
            checked.append(s)
        print(f"{s['name']}: {len(pages)} page(s) visited")
    print(f"{len(new)} new document link(s)" + (f"; no answer from: {'; '.join(failed)}" if failed else ""))
    if a.report:
        a.report.write_text(report(new, failed), encoding="utf-8")
    if a.dry_run:
        for r in new:
            print(f"  {r['year']} | {r['title'][:80]} | {r['url']}")
        return
    if new:
        OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new), encoding="utf-8")
        subprocess.run([sys.executable, str(ROOT / "scripts" / "make_catalogue.py"), str(OUT)], check=True)
    lines = SITES.read_text(encoding="utf-8").splitlines()
    today = datetime.date.today().isoformat()
    for s in checked:
        lines[s["line"]] = re.sub(r"last_checked=\S+", f"last_checked={today}", lines[s["line"]])
    SITES.write_text("\n".join(lines) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
