#!/usr/bin/env python3
"""Fill the `lang` field (fr / ar / fr+ar / en) of entries in data/documents.yml.

How: share of Arabic letters vs Latin letters in the archived file's text
  > 80 % Arabic -> ar · 12–80 % -> fr+ar · otherwise fr, or en if English stop-words win.
Text comes from the PDF text layer (first 12 pages + 4 in the middle); for scans and
images, from OCR of the first 2 pages (needs `tesseract` with ara+fra:
`apt-get install tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra`); else from the title.

Usage:  python3 scripts/detect_lang.py          # only entries without `lang`
        python3 scripts/detect_lang.py --all    # recompute every entry
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pymupdf
import yaml

pymupdf.TOOLS.mupdf_display_errors(False)
ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "documents.yml"
AR = re.compile(r"[؀-ۿ]")
LA = re.compile(r"[A-Za-zÀ-ÿ]")
FR = set("le la les des et du une pour dans est sont aux sur par avec au".split())
EN = set("the and of to in is for with are on by this that".split())


def classify(text, min_letters=150):
    a, l = len(AR.findall(text)), len(LA.findall(text))
    if a + l < min_letters:
        return None
    r = a / (a + l)
    if r > 0.8:
        return "ar"
    if r > 0.12:
        return "fr+ar"
    w = Counter(re.findall(r"[a-z]+", text.lower()))
    return "en" if sum(w[x] for x in EN) > 1.5 * sum(w[x] for x in FR) else "fr"


def ocr(paths):
    if not shutil.which("tesseract"):
        return ""
    out = ""
    for p in paths:
        try:
            out += subprocess.run(["tesseract", str(p), "-", "-l", "ara+fra", "--psm", "3"], capture_output=True,
                                  text=True, timeout=180, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
        except subprocess.TimeoutExpired:
            pass
    return out


def detect(d):
    f = ROOT / d["file"] if d.get("file") else None
    lang = None
    if f and f.exists():
        if f.suffix.lower() == ".pdf":
            doc = pymupdf.open(f)
            n = doc.page_count
            pages = sorted(set(range(min(n, 12))) | set(range(n // 2, min(n, n // 2 + 4))))
            lang = classify(" ".join(doc[i].get_text() for i in pages), 200)
            if not lang:
                with tempfile.TemporaryDirectory() as tmp:
                    imgs = []
                    for i in range(min(2, n)):
                        imgs.append(Path(tmp) / f"{i}.png")
                        doc[i].get_pixmap(dpi=110).save(imgs[-1])
                    lang = classify(ocr(imgs))
        elif f.suffix.lower() in (".png", ".jpg", ".jpeg"):
            lang = classify(ocr([f]))
    if not lang:  # fall back on the title's script
        t = d["title"]
        lang = "ar" if len(AR.findall(t)) > len(LA.findall(t)) else "fr"
    return d["id"], lang


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    raw = yaml.safe_load(CAT.read_text(encoding="utf-8"))
    todo = [d for d in raw["documents"] if not d.get("duplicate_of") and (a.all or not d.get("lang"))]
    with ThreadPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(detect, todo))
    for d in raw["documents"]:
        if d["id"] in res:
            d["lang"] = res[d["id"]]
    CAT.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(f"{len(todo)} entries: {dict(Counter(res.values()))}", file=sys.stderr)


if __name__ == "__main__":
    main()
