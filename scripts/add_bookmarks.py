#!/usr/bin/env python3
"""Add bookmarks (PDF outline) to PDFs that have none, built from their own table of contents.

Usage:
  python3 scripts/add_bookmarks.py file.pdf [...]      # dry run: print what would be added
  python3 scripts/add_bookmarks.py --write file.pdf    # write bookmarks in place
  python3 scripts/add_bookmarks.py --write --catalogue # every archived PDF in data/documents.yml without bookmarks
                                                       #  (sets bookmarks_added: true, refreshes size/sha256)
Owner's rule (2026-12-19): files in archive/ stay the original, byte for byte. --catalogue therefore refuses
--write unless --allow-archive-edit is given. The interactive copy (bookmarks + « Accueil » button + OCR) is
built by scripts/enhance_pdf.py, which reuses this TOC parser, outside archive/ (to-do.md §1).
How it works (no guessing from fonts):
  1. find "Sommaire" / "Table des matières" pages in the first 15 pages;
  2. parse lines like "Titre ........ 12" (dots optional, roman numerals ignored);
  3. find the page offset (printed number → real page) by locating each title's text in the body,
     keep the most common offset; needs >= 3 titles that agree;
  4. level = numbering depth ("1.", "1.2", "A.", "I.") — else flat.
PDFs whose TOC can't be read reliably are left untouched (reported as "skip").
Needs: pymupdf.
"""
import argparse, re, sys, unicodedata
from collections import Counter
from pathlib import Path
import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)
TOC_HEAD = re.compile(r"(sommaire|table des mati[eè]res|contenu|contents|الفهرس|فهرس)", re.I)
# "Title ....... 12"  or "Title      12" (page number at end of line)
LINE = re.compile(r"^(?P<title>.*?\S)\s*(?:[.…·_\-–]{2,}\s*|\s{2,}|\t)(?P<page>\d{1,3})\s*$")

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def level_of(title):
    m = re.match(r"^\s*((?:\d+\.)*\d+)[.)]?\s", title)
    if m:
        return min(m.group(1).count(".") + 1, 4)
    if re.match(r"^\s*[IVXLC]+[.)\-–]\s", title):
        return 1
    if re.match(r"^\s*[A-H][.)]\s", title):
        return 2
    return 1

def toc_entries(doc):
    entries, toc_pages = [], []
    for i in range(min(15, doc.page_count)):
        text = doc[i].get_text()
        if not TOC_HEAD.search(text[:600]) and not (toc_pages and i == toc_pages[-1] + 1):
            continue
        found = []
        lines = [l.strip() for l in text.splitlines()]
        for j, l in enumerate(lines):
            m = LINE.match(l)
            if not m and j + 1 < len(lines) and re.fullmatch(r"[.…·\s]*\d{1,3}", lines[j + 1] or "x"):
                m = LINE.match(l + " .. " + re.sub(r"[^\d]", "", lines[j + 1]))  # number on next line
            if m:
                t = re.sub(r"[.…·_]{2,}", " ", m.group("title")).strip(" .-–")
                if 3 <= len(t) <= 160 and not re.fullmatch(r"[\d\s.]+", t):
                    found.append((t, int(m.group("page"))))
        if len(found) >= 3 or (toc_pages and found):
            entries += found
            toc_pages.append(i)
        elif toc_pages:
            break
    return entries, toc_pages

def find_offset(doc, entries, after):
    texts = [norm(doc[i].get_text()) for i in range(doc.page_count)]
    offsets = []
    for title, printed in entries:
        key = norm(re.sub(r"^\s*((\d+\.)*\d+|[IVXLC]+|[A-H])[.)\-–]?\s+", "", title))[:40]
        if len(key) < 6:
            continue
        for i in range(after + 1, doc.page_count):
            if key in texts[i]:
                offsets.append(i - printed)
                break
    if len(offsets) < 3:
        return None
    off, n = Counter(offsets).most_common(1)[0]
    return off if n >= max(3, len(offsets) // 3) else None

def build(doc):
    entries, toc_pages = toc_entries(doc)
    if len(entries) < 3:
        return None, "no readable table of contents"
    off = find_offset(doc, entries, toc_pages[-1])
    if off is None:
        return None, f"{len(entries)} TOC lines but page offset not found"
    toc, last = [], 0
    for title, printed in entries:
        page = printed + off + 1  # 1-based for pymupdf
        if not 1 <= page <= doc.page_count:
            continue
        lvl = min(level_of(title), last + 1) if toc else 1  # outline levels can't jump
        toc.append([lvl, title, page]); last = lvl
    if len(toc) < 3:
        return None, "too few entries inside the page range"
    toc.insert(0, [1, "Table des matières", toc_pages[0] + 1])
    for e in toc[1:]:
        e[0] = min(e[0] + 0, 4)
    return toc, f"{len(toc) - 1} entries, offset {off:+d}"

def process(path, write):
    doc = pymupdf.open(path)
    if doc.get_toc():
        return "has", "already has bookmarks"
    toc, msg = build(doc)
    if not toc:
        return "skip", msg
    if write:
        doc.set_toc(toc)
        tmp = Path(str(path) + ".tmp")
        doc.save(tmp, garbage=3, deflate=True)
        doc.close()
        tmp.replace(path)
    return "ok", msg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--catalogue", action="store_true")
    ap.add_argument("--allow-archive-edit", action="store_true", help="write into archive/ files (breaks the keep-the-original rule)")
    a = ap.parse_args()
    if a.catalogue and a.write and not a.allow_archive_edit:
        sys.exit("Refused: archive/ must keep the original file (to-do.md §1). Dry run: drop --write.")
    if a.catalogue:
        import yaml
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from archive_files import CAT, ROOT, sha256
        data = yaml.safe_load(CAT.read_text(encoding="utf-8"))
        stats = Counter()
        for d in data["documents"]:
            f = d.get("file")
            if not f or not f.endswith(".pdf") or d.get("bookmarks_added"):
                continue
            try:
                st, msg = process(ROOT / f, a.write)
            except Exception as e:
                st, msg = "err", str(e)
            stats[st] += 1
            print(f"{st:4} {f}: {msg}")
            if st == "ok" and a.write:
                d.update(bookmarks_added=True, size=(ROOT / f).stat().st_size, sha256=sha256(ROOT / f))
        if a.write:
            CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
        print(dict(stats))
        return
    for f in a.files:
        st, msg = process(f, a.write)
        print(f"{st:4} {f}: {msg}")

if __name__ == "__main__":
    main()
