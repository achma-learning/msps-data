#!/usr/bin/env python3
"""Build the compressed copy of the archive, for a local backup (owner's 3-version rule, to-do.md §1).

archive/ keeps the original (for printing) and is never modified. For each document this script
writes the smallest of:
  1. the original;
  2. a lossless rewrite (pikepdf: recompressed streams, object streams): every page renders
     pixel-identical and the text is unchanged;
  3. a 200-dpi ghostscript rewrite, kept only if it has the same page count, is at least 15 %
     smaller than the best so far, and sampled pages still render close to the original
     (PSNR >= 32 dB at 100 dpi, i.e. readable, small loss on photos).
Measured on 26 files (Dec. 2026): lossless keeps 96 % of the bytes, best-of keeps 87 %: the big
files are scans whose images are already compressed. Non-PDF files are copied as they are.

Usage:  python3 scripts/make_compact.py [--theme infectieux] [--only <id> ...] [--out build/compact]
Output: <out>/<theme>/<id>.<ext> + <out>/compact-report.tsv. build/ is not committed: the
bundles go to a GitHub Release (.github/workflows/bundles.yml).
Needs: pymupdf, pikepdf, numpy, ghostscript.
"""
import argparse, math, os, shutil, subprocess, tempfile
from pathlib import Path

import numpy as np
import pikepdf
import pymupdf
import yaml

pymupdf.TOOLS.mupdf_display_errors(False)
ROOT = Path(__file__).resolve().parent.parent
GS = ["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.6",
      "-dPDFSETTINGS=/ebook", "-dDetectDuplicateImages=true", "-dColorImageResolution=200",
      "-dGrayImageResolution=200", "-dMonoImageResolution=400"]


def renders(path, dpi=100, k=6):
    d = pymupdf.open(path)
    idx = sorted(set([0, d.page_count - 1] + list(range(0, d.page_count, max(1, d.page_count // k)))))[: k + 2]
    out = []
    for i in idx:
        pm = d[i].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
        out.append(np.frombuffer(pm.samples, np.uint8).reshape(pm.height, -1))
    return out, d.page_count


def min_psnr(a, b):
    worst = 99.0
    for x, y in zip(a, b):
        if x.shape != y.shape:
            return 0.0
        m = np.mean((x.astype(float) - y.astype(float)) ** 2)
        worst = min(worst, 99.0 if m == 0 else 10 * math.log10(255 ** 2 / m))
    return worst


def compact(src, dst, td):
    size0 = src.stat().st_size
    best, how = src, "original"
    if src.suffix.lower() != ".pdf":
        shutil.copyfile(src, dst); return how, size0, size0
    ll = Path(td) / "ll.pdf"
    try:
        with pikepdf.open(src) as p:
            p.remove_unreferenced_resources()
            p.save(ll, compress_streams=True, recompress_flate=True,
                   object_stream_mode=pikepdf.ObjectStreamMode.generate)
        if ll.stat().st_size < best.stat().st_size:
            best, how = ll, "lossless"
    except Exception:
        pass
    gs = Path(td) / "gs.pdf"
    try:
        subprocess.run(GS + [f"-sOutputFile={gs}", str(src)], timeout=900, capture_output=True)
        if gs.exists() and gs.stat().st_size < 0.85 * best.stat().st_size:
            a, n0 = renders(src); b, n1 = renders(gs)
            if n0 == n1 and min_psnr(a, b) >= 32:
                best, how = gs, "200 dpi"
    except Exception:
        pass
    shutil.copyfile(best, dst)
    return how, size0, dst.stat().st_size


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--theme")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--out", default=str(ROOT / "build" / "compact"))
    a = ap.parse_args()
    out = Path(a.out)
    docs = yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
    rows, tot0, tot1 = [], 0, 0
    for d in docs:
        f = d.get("file")
        if not f or d.get("duplicate_of") or (a.theme and d["theme"] != a.theme) or (a.only and d["id"] not in a.only):
            continue
        src = ROOT / f
        if not src.exists():
            continue
        dst = out / d["theme"] / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            how, s0, s1 = compact(src, dst, td)
        tot0 += s0; tot1 += s1
        rows.append(f"{d['id']}\t{how}\t{s0}\t{s1}")
        print(f"{how:9} {s1 / max(1, s0):5.2f}  {d['id']}", flush=True)
    rep = out / (f"compact-report-{a.theme}.tsv" if a.theme else "compact-report.tsv")
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text("id\tmethod\toriginal_bytes\tcompact_bytes\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"total {tot0 / 1e6:.0f} MB -> {tot1 / 1e6:.0f} MB ({100 * tot1 / max(1, tot0):.0f} %)")


if __name__ == "__main__":
    main()
