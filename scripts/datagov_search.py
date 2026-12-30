#!/usr/bin/env python3
"""Find the health datasets of data.gov.ma (Morocco's open-data portal) and say which files the catalogue lacks.

The portal runs CKAN, whose public API gives every dataset with its files. This script reads a saved copy of
that list and searches it whole: French and Arabic words, accents ignored, in the titles, descriptions, tags,
organisations and file names (the portal's own box only finds the exact word). See search.md, section 6.

Usage:
  python3 scripts/datagov_search.py list-*.json                          # health words
  python3 scripts/datagov_search.py list-*.json --words emploi تشغيل      # other words

The saved list: https://data.gov.ma/data/api/3/action/package_search?rows=100&start=0 (then 100, 200, ...),
one page per file. It changes no file of the catalogue: read each file first (scope: CONTEXT.md, section 5),
because files are sometimes filed in the wrong dataset.
"""
import argparse, json, re, unicodedata
from pathlib import Path

import yaml

import urlkey

# beginnings of words, written without accents
WORDS = """sante medic hopita hospital clinique soins maladie malade patient infirmier pharmac
dentaire dentiste chirurg vaccin epidemi covid mortalite morbidite deces naissance natalite fecondite
accouchement maternel contracept handicap dialyse cancer tuberculose vih sida diabete nutrition
amo ramed cnops anam mutuelle sage-femme ambulance biolog radiolog psychiatr toxico ispits chu
صح طب طبيب مستشف مستوصف تمريض ممرض صيدل دواء ادويه مرض امراض لقاح تلقيح وفيات ولاد التغطيه الاجباري كوفيد اعاقه""".split()


def fold(text):
    """Lower case, no accents, one spelling for the Arabic letters written in several ways."""
    text = unicodedata.normalize("NFD", text or "")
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


def official(url):
    """The portal still prints its former address (datagovma.webhi.net) for files uploaded before 2022."""
    return re.sub(r"^https?://(?:datagovma\.webhi\.net|(?:www\.)?data\.gov\.ma)/", "https://data.gov.ma/", url or "")


def text_of(value):
    """Every piece of text of a record, translations included, without its addresses and ids."""
    if isinstance(value, dict):
        return " ".join(text_of(v) for k, v in value.items() if not re.search(r"(^|_)(id|url|hash|type|created|modified)$", k))
    if isinstance(value, list):
        return " ".join(map(text_of, value))
    return value if isinstance(value, str) else ""


def matches(dataset, regex):
    return sorted(set(regex.findall(fold(text_of(dataset)))))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("lists", nargs="+", help="saved answers of package_search")
    ap.add_argument("--words", nargs="+", default=WORDS)
    a = ap.parse_args()
    datasets, count = {}, 0
    for f in a.lists:
        page = json.loads(Path(f).read_text(encoding="utf-8"))["result"]
        count = page["count"]
        datasets.update({d["name"]: d for d in page["results"]})
    docs = yaml.safe_load((urlkey.ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]
    known, skipped, regex = urlkey.catalogue_keys(docs), urlkey.skipped_keys(), pattern(a.words)
    found = new = 0
    for d in datasets.values():
        words = matches(d, regex)
        if not words:
            continue
        found += 1
        org = (d.get("organization") or {}).get("title") or "?"
        print(f"\n## {d.get('title')} [{org}] ({', '.join(words)})\nhttps://data.gov.ma/data/fr/dataset/{d['name']}")
        for r in d.get("resources") or []:
            url = official(r.get("url"))
            k = urlkey.key(url)
            state = f"held: {known[k]}" if k in known else "left out" if k in skipped else "NEW"
            new += state == "NEW"
            print(f"- {state} | {r.get('name')} | {r.get('format')} | {url}")
    print(f"\n{len(datasets)} of the portal's {count} datasets read, {found} match, {new} files not in the catalogue")


if __name__ == "__main__":
    main()
