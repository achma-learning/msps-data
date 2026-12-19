#!/usr/bin/env python3
"""Build the interactive copy of archived PDFs (owner's 3-version rule, to-do.md §1).

The file in archive/ is never touched (it is the original, for printing). This script writes a
new PDF for smart browsing (and, later, RAG):
  1. text layer: if most pages have no text and `ocrmypdf` is installed, OCR it (fra+ara, --skip-text);
  2. bookmarks, first method that works: the PDF's own outline; its printed table of contents
     (page numbers aligned by title search or by the page numbers printed in footers); a table of
     contents without page numbers (titles found in the body, in order); legal headings
     (Titre / Chapitre / Section / Article, الباب / الفصل / المادة); large-font headings.
     A top bookmark "Accueil" opens the home page (the table of contents if found, else page 1);
  3. a home button "« Accueil" in the top-right corner of every page, linking to that page.
     It is visible on screen but not printed (annotation without the Print flag);
  4. the viewer opens with the bookmarks panel shown.

Usage:
  python3 scripts/enhance_pdf.py archive/x/y.pdf [...] [--out build/interactive]
  python3 scripts/enhance_pdf.py --catalogue [--theme <t>] [--only <id> ...] [--out build/interactive]
                                 [--ocr-budget <minutes>]
Output: <out>/<theme>/<id>.pdf (catalogue mode) or <out>/<name>.pdf, and <out>/interactive-report[-<theme>].tsv
(id, outline method, bookmarks, OCR, home page). build/ is not committed: the interactive copies go to
a GitHub Release (.github/workflows/bundles.yml), never into git.
Needs: pymupdf; optional ocrmypdf + tesseract-ocr-ara/-fra for scans.
"""
import argparse, re, shutil, subprocess, sys, tempfile, time
from collections import Counter
from pathlib import Path

import pymupdf
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_bookmarks import LINE, TOC_HEAD, find_offset, norm  # noqa: E402

pymupdf.TOOLS.mupdf_display_errors(False)
ROOT = Path(__file__).resolve().parent.parent
LABEL = "« Accueil"
LEGAL = re.compile(r"^\s*(?:(?P<k>TITRE|Titre|CHAPITRE|Chapitre|SECTION|Section)\s+(?:[IVXLC]+|\d+|PREMIER|premier|UNIQUE|unique)\b"
                   r"|(?P<a>ARTICLE|Article|ART\.|Art\.)\s*(?:PREMIER|premier|1er|\d+)(?:\s*(?:bis|ter))?\b"
                   r"|(?P<ar>الباب|الفصل|الفرع|القسم|المادة)\s+\S+)")
LEGAL_LEVEL = {"titre": 1, "chapitre": 2, "section": 3}
PART = re.compile(r"^(?:[A-ZÉÈ]+\s+PARTIE|PARTIE|INTRODUCTION|CONCLUSION|ANNEXES?\b|R[ÉE]F[ÉE]RENCES|BIBLIOGRAPHIE)", re.I)


def lines_of(page):
    """Text lines of a page with their largest font size: [(text, size)]."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(sp["text"] for sp in l["spans"]).strip()
            if t:
                out.append((t, max(sp["size"] for sp in l["spans"])))
    return out


def footer_offset(doc):
    """Offset real index - printed number, read from page numbers printed in headers/footers."""
    votes = Counter()
    for i, page in enumerate(doc):
        h = page.rect.height
        for w in page.get_text("words"):
            if (w[1] > h * 0.88 or w[3] < h * 0.08) and re.fullmatch(r"\d{1,3}", w[4]):
                votes[i - int(w[4])] += 1
    if not votes:
        return None
    off, n = votes.most_common(1)[0]
    return off if n >= 5 and n >= 0.4 * doc.page_count else None


FUNC = re.compile(r"\b(?:de|des|du|la|le|les|et|à|a|au|aux|pour|en|sur|par|dans|d[’']|l[’'])$", re.I)
STRIP = re.compile(r"^\s*(?:[•\-–]|(?:\d+\.)*\d+[.)\-–]?|[IVXLC]+[.)\-–]|[A-H][.)])\s*")


def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"[€\uf0b7\uf0a7]", "", t)).strip(" .\t-–")


def key_of(t, n=35):
    return norm(STRIP.sub("", t))[:n]


def level(t):
    """Outline level from the numbering: PARTIE/ANNEXES or I- -> 1, 1- / III-1. / 1.2 -> 2 (deeper -> 3), • / a) -> 3."""
    if PART.match(t) or re.match(r"^[IVXLC]+\s*[-.)–]\s", t):
        return 1
    m = re.match(r"^(?:[IVXLC]+-)?(\d+(?:\.\d+)*)[-.)]?\s", t)
    if m:
        return min(2 + m.group(1).count("."), 4)
    if re.match(r"^(?:•|-|[a-h][.)])\s*", t):
        return 3
    return 1 if t.isupper() else 2


def tidy(toc):
    """Levels must start at 1 and never jump by more than one."""
    out = []
    for l, t, p in toc:
        l = min(l, out[-1][0] + 1) if out else 1
        out.append([l, t, p])
    return out


def precision(doc, toc):
    """Share of bookmarks whose title appears on the page they open (or the next one)."""
    hits = 0
    for _, t, p in toc:
        k = key_of(t, 25)
        hits += any(k in norm(doc[q].get_text()) for q in (p - 1, p) if 0 <= q < doc.page_count)
    return hits / max(1, len(toc))


def locate(doc, titles, start):
    """Find each title in the body, in reading order -> outline entries."""
    texts = [norm(doc[i].get_text()) for i in range(doc.page_count)]
    out = []
    for t in titles:
        k = key_of(t)
        if len(k) < 6:
            continue
        for i in range(start, doc.page_count):
            if k in texts[i]:
                out.append([level(t), t.lstrip("• "), i + 1]); start = i
                break
    return tidy(out)


def page_toc_lines(text):
    """TOC lines "Title .... 12" of one page (number possibly on the next line) and the share of such lines."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    found, j = [], 0
    while j < len(lines):
        l = lines[j]; m = LINE.match(l)
        if not m and j + 1 < len(lines) and re.fullmatch(r"[.…·\s]*\d{1,3}", lines[j + 1]):
            m = LINE.match(l + " .. " + re.sub(r"[^\d]", "", lines[j + 1])); j += 1 if m else 0
        if m:
            t = re.sub(r"[.…·_]{2,}", " ", m.group("title")).strip(" .-–")
            if 3 <= len(t) <= 160 and not re.fullmatch(r"[\d\s.]+", t):
                found.append((t, int(m.group("page"))))
        j += 1
    return found, len(found) / max(1, len(lines))


def toc_entries(doc):
    """Entries of the printed table of contents: the page with the heading, then following pages
    only while at least 40 % of their lines are TOC lines (tables full of numbers are not a TOC)."""
    for i in range(min(15, doc.page_count)):
        text = doc[i].get_text()
        if not TOC_HEAD.search(text[:600]):
            continue
        entries, share = page_toc_lines(text)
        if len(entries) < 3:
            continue
        pages = [i]
        for k in range(i + 1, min(i + 6, doc.page_count)):
            more, share = page_toc_lines(doc[k].get_text())
            if not more or share < 0.4:
                break
            entries += more; pages.append(k)
        return entries, pages
    return [], []


def from_numbered_toc(doc):
    entries, toc_pages = toc_entries(doc)
    if len(entries) < 3:
        return None, toc_pages
    off = find_offset(doc, entries, toc_pages[-1])
    if off is None:
        off = footer_offset(doc)
    out, last = [], 0
    if off is not None:
        for title, printed in entries:
            page = printed + off
            if 0 <= page < doc.page_count:
                out.append([level(clean(title)), clean(title), page + 1])
        out = tidy(out)
    if len(out) >= 3 and precision(doc, out) >= 0.6:
        return out, toc_pages
    out = locate(doc, [clean(t) for t, _ in entries], toc_pages[-1] + 1)   # numbers unusable: search titles
    return (out if len(out) >= 3 and len(out) >= 0.5 * len(entries) else None), toc_pages


def from_plain_toc(doc):
    """Table of contents without page numbers: find each title in the body, in order."""
    toc_pages, titles = [], []
    for i in range(min(15, doc.page_count)):
        text = doc[i].get_text()
        m = TOC_HEAD.search(text[:600])
        if not m:
            continue
        toc_pages.append(i)
        for l in text[m.end():].splitlines():
            l = l.strip(" .\t")
            if 3 <= len(l) <= 160 and not re.fullmatch(r"[\d\s.]+", l):
                titles.append(l)
        break
    merged = []
    for t in (clean(x) for x in titles):
        if merged and FUNC.search(merged[-1]):
            merged[-1] += " " + t
        elif t:
            merged.append(t)
    if not toc_pages or len(merged) < 3:
        return None, toc_pages
    out = locate(doc, merged, toc_pages[-1] + 1)
    return (out if len(out) >= 3 and len(out) >= 0.5 * len(merged) else None), toc_pages


def from_legal_headings(doc):
    out, seen = [], set()
    for i, page in enumerate(doc):
        for t, _ in lines_of(page):
            m = LEGAL.match(t)
            if not m:
                continue
            title = t[:100]
            if (title, i) in seen:
                continue
            seen.add((title, i))
            if m.group("k"):
                lvl = LEGAL_LEVEL[m.group("k").lower()]
            else:
                lvl = 4
            out.append([lvl, title, i + 1])
    if len(out) < 3:
        return None
    # compact levels so that the outline never jumps (1 -> 3)
    used = sorted({l for l, _, _ in out}); remap = {l: k + 1 for k, l in enumerate(used)}
    res, last = [], 0
    for l, t, p in out:
        l = min(remap[l], last + 1) if res else 1
        res.append([l, t, p]); last = l
    return res


def from_font_sizes(doc):
    sizes, cands, pages_of = Counter(), [], Counter()
    for i, page in enumerate(doc):
        for t, sz in lines_of(page):
            sizes[round(sz * 2) / 2] += len(t)
            cands.append((i, t, round(sz * 2) / 2))
            pages_of[t] += 1
    if not sizes:
        return None
    body = sizes.most_common(1)[0][0]
    heads = [(i, t, sz) for i, t, sz in cands if sz >= body * 1.25 and 3 <= len(t) <= 120
             and not re.fullmatch(r"[\d\s.,:/-]+", t) and pages_of[t] < max(3, doc.page_count * 0.2)]
    levels = sorted({sz for _, _, sz in heads}, reverse=True)[:3]
    out, last, prev = [], 0, None
    for i, t, sz in heads:
        if sz not in levels:
            continue
        if prev and prev[0] == i and prev[2] == sz and out:  # a heading wrapped on two lines
            out[-1][1] = (out[-1][1] + " " + t)[:120]; continue
        lvl = levels.index(sz) + 1
        lvl = min(lvl, last + 1) if out else 1
        out.append([lvl, t, i + 1]); last = lvl; prev = (i, t, sz)
    return out[:300] if 3 <= len(out) else None


def build_outline(doc):
    """(outline, home page index, method)"""
    own = doc.get_toc(simple=True)
    weak = len(own) < 4 and doc.page_count > 20 or any(re.search(r"\.(pdf|indd|docx?)$|^Couv", t, re.I) for _, t, _ in own)
    if own and not weak:
        return own, 0, f"own outline ({len(own)})"
    toc, toc_pages = from_numbered_toc(doc)
    if toc:
        return toc, toc_pages[0], f"printed table of contents ({len(toc)})"
    toc, toc_pages2 = from_plain_toc(doc)
    home = (toc_pages or toc_pages2 or [0])[0]
    if toc:
        return toc, home, f"table of contents without page numbers ({len(toc)})"
    toc = from_legal_headings(doc)
    if toc:
        return toc, home, f"legal headings: titres, chapitres, articles ({len(toc)})"
    toc = from_font_sizes(doc)
    if toc:
        return toc, home, f"large-font headings ({len(toc)})"
    if own:
        return own, 0, f"own outline, weak ({len(own)})"
    return [], home, "none"


def needs_ocr(doc):
    pages = range(min(doc.page_count, 12))
    empty = sum(1 for i in pages if len(doc[i].get_text().strip()) < 40)
    return empty > len(pages) / 2


def ocr(src, dst):
    if not shutil.which("ocrmypdf"):
        return False
    try:
        r = subprocess.run(["ocrmypdf", "--skip-text", "-l", "fra+ara", "--optimize", "0", "--output-type", "pdf",
                            "--quiet", str(src), str(dst)], capture_output=True, text=True, timeout=OCR_TIMEOUT)
    except subprocess.TimeoutExpired:
        return False
    return r.returncode == 0 and dst.exists()


def add_home_button(page, home):
    w, h = page.rect.width, page.rect.height
    vis = pymupdf.Rect(w - 86, 6, w - 8, 24)  # top-right, in the page as displayed
    rect = vis * page.derotation_matrix if page.rotation else vis
    page.insert_link({"kind": pymupdf.LINK_GOTO, "page": home, "from": rect, "to": pymupdf.Point(0, 0)})
    a = page.add_freetext_annot(rect, LABEL, fontsize=9, fontname="helv", text_color=(0.1, 0.25, 0.55),
                                fill_color=(0.93, 0.95, 1.0), align=pymupdf.TEXT_ALIGN_CENTER, rotate=page.rotation)
    a.set_border(width=0.5)
    a.set_flags(pymupdf.PDF_ANNOT_IS_READ_ONLY | pymupdf.PDF_ANNOT_IS_LOCKED)  # no Print flag: screen only
    a.update()


USE_OCR = True
OCR_TIMEOUT = 1800  # seconds per file; past it the copy is made without OCR
OCR_DEADLINE = None  # time.monotonic() after which no new OCR is started (CI time limit)


def enhance(src, dst):
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    report = {"ocr": False}
    with tempfile.TemporaryDirectory() as td:
        work = src
        doc = pymupdf.open(work)
        if USE_OCR and (OCR_DEADLINE is None or time.monotonic() < OCR_DEADLINE) and needs_ocr(doc):
            doc.close()
            o = Path(td) / "ocr.pdf"
            if ocr(src, o):
                work, report["ocr"] = o, True
            doc = pymupdf.open(work)
        toc, home, report["outline"] = build_outline(doc)
        head = [[1, "Accueil" + (" (sommaire)" if home else ""), home + 1]]
        doc.set_toc(head + [[lvl, t, p] for lvl, t, p in toc])
        for page in doc:
            add_home_button(page, home)
        try:
            doc.set_pagemode("UseOutlines")
        except Exception:
            pass
        doc.save(dst, garbage=3, deflate=True)
        report["home_page"] = home + 1
        report["bookmarks"] = len(toc)
        report["pages"] = doc.page_count
        doc.close()
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--catalogue", action="store_true", help="every archived PDF of data/documents.yml")
    ap.add_argument("--theme", help="with --catalogue: this theme only")
    ap.add_argument("--only", nargs="*", default=[], help="with --catalogue: these ids only")
    ap.add_argument("--out", default=str(ROOT / "build" / "interactive"))
    ap.add_argument("--no-ocr", action="store_true", help="skip OCR of scans (faster test runs)")
    ap.add_argument("--ocr-budget", type=float, help="minutes after which no new OCR is started")
    a = ap.parse_args()
    global USE_OCR, OCR_DEADLINE
    USE_OCR = not a.no_ocr
    if a.ocr_budget:
        OCR_DEADLINE = time.monotonic() + 60 * a.ocr_budget
    out = Path(a.out)
    jobs = []
    if a.catalogue:
        for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]:
            f = d.get("file") or ""
            if (f.lower().endswith(".pdf") and not d.get("duplicate_of") and (ROOT / f).exists()
                    and (not a.theme or d["theme"] == a.theme) and (not a.only or d["id"] in a.only)):
                jobs.append((d["id"], ROOT / f, out / d["theme"] / f"{d['id']}.pdf"))
    jobs += [(Path(f).stem, Path(f), out / Path(f).name) for f in a.files]
    rows = []
    for key, src, dst in jobs:
        try:
            r = enhance(src, dst)
            r["outline"] = re.sub(r" \(\d+\)$", "", r["outline"])
            rows.append(f"{key}\t{r['outline']}\t{r['bookmarks']}\t{'yes' if r['ocr'] else 'no'}\t{r['home_page']}")
            print(f"ok   {dst}  home p.{r['home_page']}  {r['outline']} ({r['bookmarks']}){'  +OCR' if r['ocr'] else ''}",
                  flush=True)
        except Exception as e:  # keep going: one broken PDF must not stop a batch
            rows.append(f"{key}\tfailed: {type(e).__name__}\t0\tno\t")
            print(f"FAIL {src}: {type(e).__name__}: {e}", flush=True)
    if rows:
        out.mkdir(parents=True, exist_ok=True)
        rep = out / (f"interactive-report-{a.theme}.tsv" if a.theme else "interactive-report.tsv")
        rep.write_text("id\toutline\tbookmarks\tocr\thome_page\n" + "\n".join(rows) + "\n", encoding="utf-8")
        cols = [r.split("\t") for r in rows]
        made = sum(1 for c in cols if not c[1].startswith("failed"))
        marked = sum(1 for c in cols if c[1] != "none" and not c[1].startswith("failed"))
        print(f"{made}/{len(rows)} interactive copies, {marked} with bookmarks beyond « Accueil »")


if __name__ == "__main__":
    main()
