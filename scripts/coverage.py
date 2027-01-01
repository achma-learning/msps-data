#!/usr/bin/env python3
"""Where are the gaps? Check leads and GP topics against the catalogue before searching (search.md, method 7).

Usage:
  python3 scripts/coverage.py                       # GP topics with 0-1 documents: the gaps worth searching
  python3 scripts/coverage.py --all                 # every topic with its count
  python3 scripts/coverage.py <url|words> ...       # is this lead already known? (url, mirrors, or title words)

Why: the SharePoint API lists every file of sante.gov.ma, so a topic with no document means MSPS
published nothing there on it, or it lives on another host (WHO extranet, UNICEF…), or under another
name. Searching by need (what a GP in a centre de santé uses) finds those; searching by site does not.
Topics and their words, French and Arabic: data/search-words.yml. Matching is accent-blind, on the beginning
of words, in titles and ids; a stem of 4 letters or less is a whole word ("ist" no longer finds "ministre").
"""
import argparse, sys
from pathlib import Path

import yaml

from search_words import fold, load, pattern
from urlkey import catalogue_keys, key

ROOT = Path(__file__).resolve().parent.parent

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("leads", nargs="*", help="URLs or title words to look up")
    ap.add_argument("--all", action="store_true", help="show every topic, not only the gaps")
    a = ap.parse_args()
    docs = [d for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
            if not d.get("duplicate_of")]
    hay = {d["id"]: fold(d.get("title")) + " " + d["id"].replace("-", " ") for d in docs}
    if a.leads:
        urls = catalogue_keys(docs)
        for q in a.leads:
            if q.startswith("http"):
                print(f"{'known ' + urls[key(q)] if key(q) in urls else 'NEW'} | {q}")
            else:
                hits = [d for d in docs if all(w in hay[d["id"]] for w in fold(q).split())]
                print(f"{len(hits):3d} [{q}] " + "; ".join(f"{d['id'][:48]} ({d.get('year')})" for d in hits[:5]))
        return
    rows = []
    topics = load()["topics"]
    for t in topics:
        rx = pattern(t["stems"])
        near = f"  (see also: {', '.join(t['neighbours'])})" if t.get("neighbours") else ""
        rows.append((sum(1 for h in hay.values() if rx.search(h)), t["id"] + near))
    rows.sort()
    shown = rows if a.all else [r for r in rows if r[0] <= 1]
    for n, t in shown:
        print(f"{n:4d}  {t}")
    if not a.all:
        print(f"\n{len(shown)} of {len(rows)} GP topics have 0-1 documents (search these; --all for the full list)")


if __name__ == "__main__":
    sys.exit(main())
