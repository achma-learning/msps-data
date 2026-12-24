#!/usr/bin/env python3
"""Export three AMMPS databases as JSON (and CSV), page by page.

The AMMPS site (Agence marocaine du médicament et des produits de santé)
offers no file for its databases, only HTML pages of 20 rows (`?page=N`).
Each page already holds the details (prices, status, presentation) in
modal boxes, so one request per page is enough. robots.txt allows these
pages. Requests are spaced (--delay, default 1.5 s) and retried.

    python3 scripts/ammps_export.py                 # all three
    python3 scripts/ammps_export.py --only vaccins-liberes --out /tmp/x

Output, per database, in --out (default archive/pharmacie/):
    ammps-<slug>-<date>.json   {"meta": {...}, "records": [...]}
    ammps-<slug>-<date>.csv    same records, one row each (UTF-8 with BOM, for Excel)
"""
import argparse
import csv
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://www.ammps.gov.ma/basesdedonnes/"
UA = "Mozilla/5.0 (compatible; msps-data archiver)"

DATABASES = {
    "liste-marocaine-des-medicaments": {
        "path": "liste_marocaine_des_medicaments",
        "title": "Liste marocaine des médicaments",
    },
    "medicaments-retires": {
        "path": "medicaments-retires",
        "title": "Médicaments retirés du marché",
    },
    "vaccins-liberes": {
        "path": "vaccins-liberes",
        "title": "Vaccins libérés (certificats de libération de lots)",
    },
}


def clean(s):
    """Text of an HTML fragment, spaces collapsed."""
    s = re.sub(r"<[^>]+>", " ", s or "")
    return " ".join(html.unescape(s).split())


def dh(value):
    """'4.303.00 DH' -> 4303.0 ; '30,50 DH' -> 30.5 ; '-' -> None."""
    v = (value or "").upper().replace("DH", "").replace(" ", "").replace("\u00a0", "")
    if not re.search(r"\d", v):
        return None
    m = re.match(r"^([\d.,]*?)[.,](\d{1,2})$", v)
    if m:
        whole = re.sub(r"[.,]", "", m.group(1)) or "0"
        return float(f"{whole}.{m.group(2)}")
    digits = re.sub(r"[.,]", "", v)
    return float(digits) if digits.isdigit() else None


def fetch(url, tries=5, delay=1.5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # network hiccup: wait longer each time
            wait = delay * (2 ** (i + 1))
            print(f"  retry {i + 1} after {e!r} ({wait:.0f}s)", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"failed: {url}")


def last_page(page_html):
    pages = [int(x) for x in re.findall(r"[?&]page=(\d+)", page_html)]
    return max(pages) if pages else 1


def modal_blocks(page_html):
    """{modal id: html of that modal}."""
    out = {}
    parts = re.split(r'(<div\s+class="modal fade"\s+id="medicamentModal\d+")', page_html)
    for i in range(1, len(parts) - 1, 2):
        mid = re.search(r"medicamentModal(\d+)", parts[i]).group(1)
        out[mid] = parts[i + 1]
    return out


def link_of(fragment):
    m = re.search(r'href="([^"]+)"', fragment or "")
    return urllib.parse.urljoin("https://www.ammps.gov.ma/", html.unescape(m.group(1))) if m else None


def parse_liste(page_html):
    modals = modal_blocks(page_html)
    tbody = page_html.split("<tbody", 1)[-1]
    recs = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", tbody, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(cells) < 7:
            continue
        mid = re.search(r"#medicamentModal(\d+)", row)
        rec = {
            "ammps_id": int(mid.group(1)) if mid else None,
            "specialite": clean(cells[0]),
            "dosage": clean(cells[1]),
            "forme": clean(cells[2]),
            "substance_active": clean(cells[3]),
            "classe_therapeutique": clean(cells[4]),
            "epi": clean(cells[5]),
            "statut_commercialisation": clean(cells[6]),
        }
        blk = modals.get(mid.group(1)) if mid else None
        if blk:
            fields = {}
            for lab, val in re.findall(
                r'ammps-modal-label">(.*?)</span>\s*<span class="ammps-modal-value">(.*?)</span>', blk, re.S
            ):
                fields[clean(lab)] = val
            rec["statut_amm"] = clean(fields.get("Statut AMM"))
            rec["presentation"] = clean(fields.get("Présentation"))
            rec["pp_gn"] = clean(fields.get("PP / GN"))
            for key, lab in (("ppv", "PPV"), ("ph", "PH"), ("pfht", "PFHT")):
                rec[key] = clean(fields.get(lab))
                rec[key + "_dh"] = dh(rec[key])
            rec["tva"] = clean(fields.get("TVA"))
            raw = fields.get("Lien RCP / NAF")
            rec["lien_rcp_naf"] = link_of(raw) or (clean(raw) if clean(raw) not in ("", "-") else None)
        for k, v in list(rec.items()):
            if v == "-":
                rec[k] = None
        recs.append(rec)
    return recs


def parse_retires(page_html):
    modals = modal_blocks(page_html)
    recs = []
    for card in re.finditer(r'<div\s+class="medicament-card"[^>]*data-bs-target="#medicamentModal(\d+)"', page_html):
        mid = card.group(1)
        blk = modals.get(mid, "")
        blk = re.split(r'class="medicament-card"', blk)[0]  # stop before the next card
        rec = {"ammps_id": int(mid)}
        t = re.search(r'medicament-modal-title[^>]*>(.*?)</h3>', blk, re.S)
        rec["specialite"] = clean(t.group(1)) if t else None
        for lab, val in re.findall(r"<strong>(.*?)</strong>(.*?)</span>", blk, re.S):
            key = clean(lab).rstrip(" :").strip()
            key = (
                key.lower()
                .replace("é", "e").replace("è", "e").replace("ê", "e").replace("à", "a").replace("ç", "c")
            )
            key = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
            v = clean(val)
            rec[key] = None if v in ("", "-") else v
        for key in ("ppv", "ph"):
            if key in rec:
                rec[key + "_dh"] = dh(rec[key])
        # card status pill (e.g. « Retiré du Marché »)
        seg = page_html[card.end(): card.end() + 2000]
        pill = re.search(r'status-pill[^"]*">(.*?)</span>', seg, re.S)
        rec["statut"] = clean(pill.group(1)) if pill else None
        recs.append(rec)
    return recs


def parse_vaccins(page_html):
    tbody = page_html.split("<tbody", 1)[-1]
    keys = [
        "numero_certificat", "nom_vaccin", "numero_lot", "laboratoire_demandeur",
        "nombre_doses_liberees", "date_peremption", "date_liberation",
    ]
    recs = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", tbody, re.S):
        cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) != len(keys):
            continue
        rec = dict(zip(keys, cells))
        n = re.sub(r"\D", "", rec["nombre_doses_liberees"])
        rec["nombre_doses_liberees"] = int(n) if n else None
        recs.append(rec)
    return recs


PARSERS = {
    "liste-marocaine-des-medicaments": parse_liste,
    "medicaments-retires": parse_retires,
    "vaccins-liberes": parse_vaccins,
}


def export(slug, out_dir, delay):
    db = DATABASES[slug]
    url = BASE + db["path"]
    first = fetch(url, delay=delay)
    n_pages = last_page(first)
    print(f"{slug}: {n_pages} pages", file=sys.stderr)
    records, failed, per_page = [], [], {}
    for p in range(1, n_pages + 1):
        page_html = first if p == 1 else fetch(f"{url}?page={p}", delay=delay)
        try:
            recs = PARSERS[slug](page_html)
        except Exception as e:
            print(f"  page {p}: parse error {e!r}", file=sys.stderr)
            recs = []
        if not recs:
            failed.append(p)
        per_page[p] = len(recs)
        records.extend(recs)
        if p % 25 == 0:
            print(f"  page {p}/{n_pages}: {len(records)} records", file=sys.stderr)
        if p < n_pages:
            time.sleep(delay)
    today = dt.date.today().isoformat()
    meta = {
        "title": db["title"],
        "publisher": "AMMPS — Agence marocaine du médicament et des produits de santé",
        "source_url": url,
        "exported": today,
        "method": "scripts/ammps_export.py (pages HTML ?page=1..N, détails lus dans les fenêtres « Voir détail »)",
        "pages": n_pages,
        "pages_without_rows": failed,
        "records": len(records),
    }
    base = f"{out_dir.rstrip('/')}/ammps-{slug}-{today}"
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "records": records}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    cols = []
    for r in records:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(records)
    print(f"{slug}: {len(records)} records, pages without rows: {failed}", file=sys.stderr)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=sorted(DATABASES), action="append")
    ap.add_argument("--out", default="archive/pharmacie")
    ap.add_argument("--delay", type=float, default=1.5)
    a = ap.parse_args()
    for slug in a.only or DATABASES:
        export(slug, a.out, a.delay)


if __name__ == "__main__":
    main()
