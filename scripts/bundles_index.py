#!/usr/bin/env python3
"""Build data/bundles.tsv from a bundles release's *-report-<theme>.tsv files.

Each row records which document ids are present in the latest bundles release
(compact-<theme>.zip and interactive-<theme>.zip), so hooks/generate_pages.py
only shows the zip button and export URLs for documents actually in the release.

Usage:  python3 scripts/bundles_index.py <reports_dir> --release <tag> [--out data/bundles.tsv]
"""
import argparse, csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["id", "theme", "compact", "interactive", "release"]


def collect(reports_dir, release):
    """Read compact-report-<theme>.tsv and interactive-report-<theme>.tsv in reports_dir."""
    root = Path(reports_dir)
    rows = {}
    for p in sorted(root.glob("compact-report-*.tsv")):
        theme = p.name.removeprefix("compact-report-").removesuffix(".tsv")
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                doc_id = (r.get("id") or "").strip()
                if not doc_id:
                    continue
                rec = rows.setdefault(doc_id, {"id": doc_id, "theme": theme, "compact": "0", "interactive": "0", "release": release})
                rec["theme"] = theme
                rec["compact"] = "1"
    for p in sorted(root.glob("interactive-report-*.tsv")):
        theme = p.name.removeprefix("interactive-report-").removesuffix(".tsv")
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                doc_id = (r.get("id") or "").strip()
                if not doc_id or (r.get("outline") or "").startswith("failed"):
                    continue
                rec = rows.setdefault(doc_id, {"id": doc_id, "theme": theme, "compact": "0", "interactive": "0", "release": release})
                rec["theme"] = theme
                rec["interactive"] = "1"
    return [rows[k] for k in sorted(rows)]


def write_index(rows, out_path):
    if not rows:
        raise ValueError("no bundled documents found in reports")
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reports_dir", help="folder containing compact-report-*.tsv and interactive-report-*.tsv")
    ap.add_argument("--release", required=True, help="release tag (e.g. bundles-2026-12-20-1)")
    ap.add_argument("--out", default=str(ROOT / "data" / "bundles.tsv"), help="output TSV path")
    a = ap.parse_args(argv)
    rows = collect(a.reports_dir, a.release)
    if not rows:
        print(f"error: no report rows found in {a.reports_dir}", file=sys.stderr)
        return 1
    write_index(rows, a.out)
    n_c = sum(1 for r in rows if r["compact"] == "1")
    n_i = sum(1 for r in rows if r["interactive"] == "1")
    print(f"{len(rows)} documents ({n_c} compact, {n_i} interactive) from {a.release} -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
