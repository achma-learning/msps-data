#!/usr/bin/env python3
"""List MSPS files saved by the Internet Archive (Wayback Machine) that the catalogue lacks.

Queries the Wayback CDX index for each MSPS domain, keeps documents and images
(pdf, doc(x), xls(x), ppt(x), jpg, png), drops tiny images (logos, icons) and files
already in data/documents.yml (url or mirrors), and writes candidates to
data/wayback_candidates.jsonl, one JSON object per line:

  {"title", "url" (original, auth- stripped), "wayback" (raw-file URL), "timestamp",
   "mimetype", "length", "year", "domain", "verdict": keep|maybe|junk, "why"}

`verdict` is a first guess (keywords). Review it, then import the selected lines with
  python3 scripts/wayback_harvest.py --import data/wayback_candidates.jsonl [--verdict keep]
which writes data/new_links.jsonl and runs make_catalogue.py; archive_files.py then
downloads each file from its official URL or, if that is dead, from the Wayback copy.

web.archive.org is unreachable from some sandboxes; .github/workflows/wayback.yml
runs this script on GitHub's servers instead.
"""
import argparse, json, re, subprocess, sys, time, unicodedata
import urllib.parse, urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "documents.yml"
OUT = ROOT / "data" / "wayback_candidates.jsonl"
CDX = "https://web.archive.org/cdx/search/cdx"
# domain → matchType (domain = every sub-domain too)
TARGETS = [("sante.gov.ma", "domain"), ("capm-sante.ma", "domain"), ("sehati.gov.ma", "domain"),
           ("santejeunes.ma", "domain")]   # "domain" covers every sub-domain (srh., drh., cartesanitaire.…)
PAGE = 100_000   # rows per CDX page; sante.gov.ma alone has ~16,600 PDF rows. resumeKey fetches any rest.
MIME = r"application/pdf|application/msword|application/vnd\..*|image/jpeg|image/png"
EXT = re.compile(r"\.(pdf|docx?|xlsx?|pptx?|jpe?g|png)$", re.I)
MIN_IMAGE = 60_000          # bytes (CDX record length): smaller images are logos/icons/thumbnails
SKIP_PATH = re.compile(r"/_layouts/|/style ?library/|/_catalogs/|/sitecollectionimages/|/images/(?:icons?|logo)|"
                       r"/_vti_|/siteassets/(?:img|images)/|favicon|/thumb|/rendition|pages-to-jpg|-images-\d|_page-\d{4}", re.I)
JUNK = re.compile(r"concours|resultat|admis|convocation|appel.?d.?offres?|\bao\b|\bao[-_ ]?\d|marche|\bcps\b|"
                  r"reglement.?de.?(la.?)?consultation|recrutement|candidat|mouvement|bourses?|\bpv\b|proces.?verbal|"
                  r"offre.?d.?emploi|emploi.?du.?temps|avis.?(de|d)|attestation|formulaire.?de.?candidature|"
                  r"liste.?(des|nominative)|selection|preselection|cahier.?des.?charges|bordereau|devis|"
                  r"curriculum|\bcv\b|programme.?du.?colloque|badge|invitation", re.I)
KEEP = re.compile(r"guide|manuel|protocole|referentiel|strategi|plan|programme|rapport|enquete|etude|"
                  r"bulletin|circulaire|loi|decret|arrete|dahir|norme|recommandation|conduite|prise.?en.?charge|"
                  r"affiche|depliant|brochure|flyer|campagne|sante|vaccin|nutrition|statisti|chiffres|annuaire|"
                  r"comptes|carte.?sanitaire|revue|toxico|intoxication|maladie|depistage|prevention|formation|"
                  r"fiche|calendrier|indicateurs|logigramme|algorithme|directive|note", re.I)


def fold(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def norm(u):
    u = re.sub(r"^https?://auth-", "https://", u.strip())
    u = re.sub(r"^http://", "https://", u)
    u = re.sub(r":(80|443)/", "/", u)
    p = urllib.parse.urlsplit(u)
    path = urllib.parse.quote(urllib.parse.unquote(p.path), safe="/()',&=+$!*@;~")
    host = p.netloc.lower()
    if host == "sante.gov.ma":
        host = "www.sante.gov.ma"
    return urllib.parse.urlunsplit(("https", host, path, "", ""))


def cdx(domain, match):
    rows, key = [], None
    while True:
        q = {"url": domain, "matchType": match, "output": "json", "fl": "original,mimetype,timestamp,length",
             "filter": ["statuscode:200", "mimetype:" + MIME], "collapse": "urlkey", "limit": str(PAGE),
             "showResumeKey": "true"}
        if key:
            q["resumeKey"] = key
        url = CDX + "?" + urllib.parse.urlencode(q, doseq=True)
        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=180) as r:
                    data = json.loads(r.read().decode() or "[]")
                break
            except Exception as e:
                print(f"  cdx retry {attempt + 1}: {e}", file=sys.stderr)
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit(f"CDX query failed for {domain}")
        key = None
        if data and data[-1] and len(data[-1]) == 1:      # resume key row, preceded by an empty row
            key = data[-1][0]
            data = data[:-2]
        rows += [dict(zip(data[0], r)) for r in data[1:]] if data else []
        print(f"  {domain}: {len(rows)} rows", file=sys.stderr)
        if not key:
            return rows


def title_of(url):
    name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    name = EXT.sub("", name)
    name = re.sub(r"[_+]+|(?<=\w)-(?=\w)", " ", name)
    return re.sub(r"\s+", " ", name).strip() or url


def year_of(url):
    m = re.search(r"/(20[0-2]\d|19[89]\d)/", url) or re.search(r"(?<!\d)(20[0-2]\d)(?!\d)", urllib.parse.unquote(url))
    return int(m.group(1)) if m else None


def verdict_of(url):
    """First guess from the address PATH only. Testing the whole URL made every *.sante.gov.ma file "keep",
    because KEEP contains "sante" and matched the host name (bug found on 2026-12-25)."""
    f = fold(urllib.parse.unquote(urllib.parse.urlsplit(url).path))
    if JUNK.search(f):
        return "junk", JUNK.search(f).group(0)
    if KEEP.search(f):
        return "keep", KEEP.search(f).group(0)
    return "maybe", ""


def known_urls():
    docs = yaml.safe_load(CAT.read_text(encoding="utf-8"))["documents"]
    k = set()
    for d in docs:
        for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []]:
            if u:
                k.add(norm(re.sub(r"^https?://web\.archive\.org/web/\d+(?:id_)?/", "", u)).lower())
    return k


def harvest():
    known = known_urls()
    out, seen = [], set()
    for dom, match in TARGETS:
        for r in cdx(dom, match):
            orig = r["original"]
            u = norm(orig)
            low = u.lower()
            if low in known or low in seen or not EXT.search(urllib.parse.urlsplit(u).path):
                continue
            if SKIP_PATH.search(low):
                continue
            length = int(r.get("length") or 0)
            if r["mimetype"].startswith("image/") and length < MIN_IMAGE:
                continue
            seen.add(low)
            verdict, why = verdict_of(u)
            out.append({"title": title_of(u), "url": u, "wayback": f"https://web.archive.org/web/{r['timestamp']}id_/{orig}",
                        "timestamp": r["timestamp"], "mimetype": r["mimetype"], "length": length, "year": year_of(u),
                        "domain": urllib.parse.urlsplit(u).netloc, "verdict": verdict, "why": why})
    out.sort(key=lambda x: (x["domain"], x["url"]))
    OUT.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
    from collections import Counter
    print(f"{len(out)} candidates -> {OUT.relative_to(ROOT)}: {dict(Counter(x['verdict'] for x in out))}")


def import_(path, verdicts):
    new = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        x = json.loads(line)
        if x.get("verdict") not in verdicts:
            continue
        ts = x["timestamp"]
        new.append({"title": x["title"], "url": x["url"], "year": x.get("year"),
                    "source": "Internet Archive (Wayback Machine)",
                    "source_page": f"https://web.archive.org/web/{ts}/{x['url']}",
                    "mirrors": [{"url": x["wayback"], "label": f"Copie Internet Archive ({ts[:4]})"}],
                    **({"publisher": x["publisher"]} if x.get("publisher") else {})})
    out = ROOT / "data" / "new_links.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_catalogue.py"), str(out)], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--import", dest="imp", metavar="JSONL")
    ap.add_argument("--verdict", nargs="+", default=["keep"])
    a = ap.parse_args()
    import_(a.imp, set(a.verdict)) if a.imp else harvest()
