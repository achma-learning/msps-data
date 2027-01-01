#!/usr/bin/env python3
"""The words of our cause (data/search-words.yml, French and Arabic), turned into ready searches.

Usage:
  python3 scripts/search_words.py                         # the themes and topics of the list
  python3 scripts/search_words.py professionnels asthme   # for each: words, neighbours, Google and BO Search links
  python3 scripts/search_words.py --check                 # share of the catalogue that the words find, and what they miss

It sends nothing. `fold()` and `pattern()` are shared with coverage.py and datagov_search.py. Method: search.md.
"""
import argparse, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote_plus

import yaml

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "data" / "search-words.yml"


def fold(text):
    """Lower case, no accents, one spelling for the Arabic letters written in several ways."""
    text = unicodedata.normalize("NFD", (text or "").replace("’", "'"))
    text = "".join(c for c in text if not unicodedata.combining(c) and c != "ـ").lower()
    return text.translate(str.maketrans("أإآٱىة", "اااايه"))


def pattern(words):
    """Latin words match at the start of a word; Arabic ones also after an article or a preposition."""
    parts = []
    for w in map(fold, words):
        arabic = re.search(r"[\u0600-\u06ff]", w)
        whole = r"\b" if len(w) <= (2 if arabic else 4) else ""  # amo, chu, sida: the whole word only
        if w == "صح":
            whole = "(?:ه|ي|يه)" + whole  # صحة، صحي، صحية
        elif w == "طب":
            whole = "(?:ي|يه)?" + whole
        parts.append((r"\b(?:[وبلك]?ال|لل|[وبلك])?" if arabic else r"\b") + re.escape(w) + whole)
    return re.compile("|".join(parts))


def load(path=LIST):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def stems(data, broad=False):
    """Every beginning of word of the list, once. `broad` adds those that are only safe on a health site."""
    out = []
    for g in data["core"] + data["topics"]:
        if broad:
            out += g["stems"] + g.get("broad", [])
        elif not g.get("ambiguous"):
            out += g["stems"]
    return list(dict.fromkeys(out))


def google(words, site="sante.gov.ma"):
    """`OR` between the words, quotes around the phrases."""
    words = [f'"{w}"' if " " in w else w for w in words]
    terms = words[0] if len(words) == 1 else "(" + " OR ".join(words) + ")"
    return f"{terms} site:{site}"


def show(g):
    from bo_search import build_url
    print(f"\n## {g['id']}\nFrançais : {', '.join(g['fr'])}\nArabe    : {'، '.join(g['ar'])}")
    if g.get("neighbours"):
        print(f"Voisins  : {', '.join(g['neighbours'])}")
    if g.get("scope") == "drh":
        print("These documents go to drh.sante---userscript and drh-sante-docs, never into this wiki.")
    if g.get("ambiguous"):
        print("Ambigu   : hors d'un site de santé, ajoutez « santé » ou « الصحة »")
    site = "drh.sante.gov.ma" if g.get("scope") == "drh" else "sante.gov.ma"
    for label, words in (("fr", g["fr"]), ("ar", g["ar"])):
        q = google(words[:6], site)
        print(f"Google {label}: {q}\n  https://www.google.com/search?q={quote_plus(q)}")
    exact = [w for w in g["ar"] if len(w.split()) <= 2]
    if exact:
        print(f"BO Search: {build_url(exact[:12], recent=True)}")
    print(f"Agent WebSearch: one short query per word, allowed_domains=[\"{site}\"]; elsewhere add « Maroc » / « المغرب »")


def check(data, docs):
    rows = [(d, fold(f"{d.get('title')} {d['id'].replace('-', ' ')}")) for d in docs if not d.get("duplicate_of")]
    for name, rx in (("stems", pattern(stems(data))), ("stems + broad", pattern(stems(data, broad=True)))):
        missed = [d for d, t in rows if not rx.search(t)]
        print(f"{name}: {len(rows) - len(missed)} of {len(rows)} titles found ({100 * (1 - len(missed) / len(rows)):.0f} %)")
    return missed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="themes or topics (no argument: the list)")
    ap.add_argument("--check", action="store_true", help="test the words on the titles of the catalogue")
    a = ap.parse_args()
    data = load()
    groups = {g["id"]: g for g in data["core"] + data["topics"]}
    if a.check:
        docs = yaml.safe_load((ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]
        for d in check(data, docs):
            print(f"  missed | {d['id']} | {d.get('title')}")
    elif not a.ids:
        for part in ("core", "topics"):
            print(f"{part}: {', '.join(g['id'] for g in data[part])}")
    else:
        unknown = [i for i in a.ids if i not in groups]
        if unknown:
            sys.exit(f"unknown: {', '.join(unknown)} (run without argument for the list)")
        for i in a.ids:
            show(groups[i])


if __name__ == "__main__":
    main()
