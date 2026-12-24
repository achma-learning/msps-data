#!/usr/bin/env python3
"""Cut printable extracts (posters, forms, tables) out of catalogued documents (owner, 2026-12-24).

Reads data/extraits.yml. For each extract, every listed page of the original in archive/ is placed on an
A4 sheet: upright (rotate), cropped to its content (the band `clip`, then trimmed to the printed pixels),
scaled to fit, as vector content (the original page itself, nothing redrawn or retyped). A source line is
written under it: document, page, version, and a warning when a newer recommendation exists.
The file in archive/ is never changed.

Usage:  python3 scripts/make_extraits.py [--only <slug> ...] [--preview <dir>]
Output: extraits/<doc>/<slug>.pdf (committed: a few hundred kB each). --preview also writes a PNG of
each sheet, to check them by eye before committing.
Needs: pymupdf, pyyaml.
"""
import argparse, sys
from pathlib import Path

import pymupdf
import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://achma-learning.github.io/msps-data/documents/"
A4 = (595.28, 841.89)
MARGIN = 28            # 1 cm
FIXED_DATE = "D:20261224000000Z"   # same bytes on every rebuild
TODAY = "24/12/2026"


def content_box(page, band, rotate):
    """Rectangle of the printed content inside the band [y0, y1] (unrotated page coordinates)."""
    r = page.rect
    y0, y1 = band if band else (0, r.height)
    zone = pymupdf.Rect(0, y0, r.width, y1) & r
    zoom = 3
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=zone, colorspace=pymupdf.csGRAY)
    w, h, s = pix.width, pix.height, pix.samples
    rows = [any(s[y * w + x] < 235 for x in range(0, w, 2)) for y in range(h)]
    # Bands of inked rows; drop small isolated marks at the top or bottom (the guide's ribbon logo).
    bands, start = [], None
    for y, ink in enumerate(rows + [False]):
        if ink and start is None:
            start = y
        if not ink and start is not None:
            if bands and start - bands[-1][1] < 4 * zoom:
                bands[-1][1] = y
            else:
                bands.append([start, y])
            start = None
    def small(b):
        xs = [x for x in range(0, w, 2) if any(s[y * w + x] < 235 for y in range(b[0], b[1]))]
        return (b[1] - b[0]) < 16 * zoom and (xs[-1] - xs[0]) < 60 * zoom
    while len(bands) > 1 and small(bands[0]):
        bands.pop(0)
    while len(bands) > 1 and small(bands[-1]):
        bands.pop()
    if not bands:
        return zone
    top, bot = bands[0][0], bands[-1][1] - 1
    cols = [any(s[y * w + x] < 235 for y in range(top, bot, 2)) for x in range(w)]
    left, right = cols.index(True), w - 1 - cols[::-1].index(True)
    pad = 4
    box = pymupdf.Rect(zone.x0 + left / zoom - pad, zone.y0 + top / zoom - pad,
                       zone.x0 + right / zoom + pad, zone.y0 + bot / zoom + pad)
    return box & zone


def text_height(text, font, size, width):
    """Height of a text box that holds `text` wrapped to `width` (one spare line for word wrap)."""
    lines = int(pymupdf.get_text_length(text, fontname=font, fontsize=size) // width) + 2
    return lines * size * 1.3 + 1


def stamp_lines(e, src_label, pno):
    printed = str(e.get("printed", ""))
    if "-" in printed:  # a range "24-25": the printed number of this page
        printed = str(int(printed.split("-")[0]) + e["pages"].index(pno))
    pg = f"page {printed} du document (page {pno} du PDF)" if printed else f"page {pno} du PDF"
    return [f"Source : {src_label} - {pg} - version : {e['version']}.",
            f"Page originale, sans modification, recadrée pour l'impression en A4. Wiki msps-data, {TODAY} : {SITE}{e['doc']}/"]


def build(e, out_dir, preview=None):
    doc_entry = DOCS[e["doc"]]
    src = pymupdf.open(ROOT / doc_entry["file"])
    out = pymupdf.open()
    rot = e.get("rotate", 0)
    warn = "ATTENTION : " + e["warning"] if e.get("warning") else None
    # One orientation (the first page's) and one scale for all the pages of an extract: same text size.
    boxes, sizes = [], []
    for pno in e["pages"]:
        box = content_box(src[pno - 1], e.get("clip"), rot)
        boxes.append(box)
        sizes.append((box.height, box.width) if rot in (90, 270) else (box.width, box.height))
    W, H = A4 if sizes[0][1] >= sizes[0][0] else A4[::-1]
    wide = W - 2 * MARGIN
    plans = []
    for pno, (cw, ch) in zip(e["pages"], sizes):
        blocks = ([(warn, "hebo", 7.5, (0.75, 0, 0))] if warn else []) + \
                 [(t, "helv", 6.5, (0.35, 0.35, 0.35)) for t in stamp_lines(e, e["source"], pno)]
        heights = [text_height(t, f, z, wide) for t, f, z, _ in blocks]
        area = pymupdf.Rect(MARGIN, MARGIN, W - MARGIN, H - MARGIN - 8 - sum(heights))
        plans.append((blocks, heights, area, min(area.width / cw, area.height / ch)))
    scale = min(p[3] for p in plans)
    for pno, box, (cw, ch), (blocks, heights, area, _) in zip(e["pages"], boxes, sizes, plans):
        tw, th = cw * scale, ch * scale
        target = pymupdf.Rect(area.x0 + (area.width - tw) / 2, area.y0, area.x0 + (area.width + tw) / 2, area.y0 + th)
        sheet = out.new_page(width=W, height=H)
        # show_pdf_page turns the source counter-clockwise: -rot turns it clockwise.
        sheet.show_pdf_page(target, src, pno - 1, clip=box, rotate=-rot, keep_proportion=True)
        y = area.y1 + 8 if len(e["pages"]) > 1 else target.y1 + 8
        for (t, f, z, c), hh in zip(blocks, heights):
            left = sheet.insert_textbox(pymupdf.Rect(MARGIN, y, W - MARGIN, y + hh), t, fontname=f, fontsize=z, color=c)
            assert left >= 0, f"{e['slug']}: text does not fit: {t[:40]}"
            y += hh
    out.set_metadata({"title": e["title"], "subject": f"{e['source']} - PDF p. {', '.join(map(str, e['pages']))}",
                      "keywords": f"msps-data, {e['kind']}, {e['doc']}", "creator": "msps-data scripts/make_extraits.py",
                      "producer": "PyMuPDF", "creationDate": FIXED_DATE, "modDate": FIXED_DATE})
    dst = out_dir / e["doc"] / f"{e['slug']}.pdf"
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, garbage=4, deflate=True, no_new_id=True)
    if preview:
        for i, p in enumerate(out):
            p.get_pixmap(dpi=60).save(Path(preview) / f"{e['slug']}-{i + 1}.png")
    return dst


def load():
    spec = yaml.safe_load((ROOT / "data" / "extraits.yml").read_text(encoding="utf-8"))
    items = []
    for e in spec["extraits"]:
        items.append({**spec["defaults"].get(e["doc"], {}), **e})
    return items


DOCS = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--preview")
    a = ap.parse_args()
    DOCS.update({d["id"]: d for d in yaml.safe_load((ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]})
    if a.preview:
        Path(a.preview).mkdir(parents=True, exist_ok=True)
    for e in load():
        if a.only and e["slug"] not in a.only:
            continue
        dst = build(e, ROOT / "extraits", a.preview)
        print(f"{dst.relative_to(ROOT)}  {dst.stat().st_size // 1024} kB")


if __name__ == "__main__":
    sys.exit(main())
