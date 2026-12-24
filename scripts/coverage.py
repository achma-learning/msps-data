#!/usr/bin/env python3
"""Where are the gaps? Check leads and GP topics against the catalogue before searching (search.md, method 7).

Usage:
  python3 scripts/coverage.py                       # GP topics with 0-1 documents: the gaps worth searching
  python3 scripts/coverage.py --all                 # every topic with its count
  python3 scripts/coverage.py <url|words> ...       # is this lead already known? (url, mirrors, or title words)

Why: the SharePoint API lists every file of sante.gov.ma, so a topic with no document means MSPS
published nothing there on it, or it lives on another host (WHO extranet, UNICEF…), or under another
name. Searching by need (what a GP in a centre de santé uses) finds those; searching by site does not.
Matching is accent-blind and on word stems, in titles and ids: "hta" also finds "…-hta".
"""
import argparse, sys, unicodedata, urllib.parse
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# What a GP in a centre de santé deals with (hub page docs/centre-de-sante.md, internship report lessons).
# One stem per line, accents removed; several stems = all must match.
TOPICS = """hypertension|hta
diabet
risque cardiovasculaire
asthm
bpco
tubercul
vih|sida
hepatit
infections sexuellement|ist
planification familiale|contracept
grossesse|prenat
accouchement|post-partum
nouveau-ne|neonat
allaitement
pcime
vaccin
croissance
malnutrition
anemi
iode|goitre
diarrh|deshydrat
rougeole
diphter
coqueluch
grippe|ira
rage
scorpion
morsure|serpent
intoxic
leishman
paludism
brucell
bilharz
hygiene|infections associees|nosocom
steril
dechets
sante mentale|mhgap
depress
epilep
addict|tabac
violence
handicap
personnes agees
sante scolaire
bucco|dentaire
cancer du sein
col uterin|col de l'uterus
douleur|palliat
drepano|thalass
antibio
medicaments essentiels
certificat
maladies a declaration|mdo
urgence""".splitlines()


def fold(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def norm_url(u):
    return urllib.parse.unquote(u or "").lower().replace("http://", "https://").rstrip("/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("leads", nargs="*", help="URLs or title words to look up")
    ap.add_argument("--all", action="store_true", help="show every topic, not only the gaps")
    a = ap.parse_args()
    docs = [d for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
            if not d.get("duplicate_of")]
    hay = {d["id"]: fold(d.get("title")) + " " + d["id"].replace("-", " ") for d in docs}
    if a.leads:
        urls = {}
        for d in docs:
            for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []]:
                if u:
                    urls[norm_url(u)] = d["id"]
        for q in a.leads:
            if q.startswith("http"):
                print(f"{'known ' + urls[norm_url(q)] if norm_url(q) in urls else 'NEW'} | {q}")
            else:
                hits = [d for d in docs if all(w in hay[d["id"]] for w in fold(q).split())]
                print(f"{len(hits):3d} [{q}] " + "; ".join(f"{d['id'][:48]} ({d.get('year')})" for d in hits[:5]))
        return
    rows = []
    for t in TOPICS:
        alts = [s.strip() for s in t.split("|")]
        n = sum(1 for d in docs if any(all(w in hay[d["id"]] for w in alt.split()) for alt in alts))
        rows.append((n, t))
    rows.sort()
    shown = rows if a.all else [r for r in rows if r[0] <= 1]
    for n, t in shown:
        print(f"{n:4d}  {t}")
    if not a.all:
        print(f"\n{len(shown)} of {len(rows)} GP topics have 0-1 documents (search these; --all for the full list)")


if __name__ == "__main__":
    sys.exit(main())
