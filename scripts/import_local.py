#!/usr/bin/env python3
"""Import PDFs you found yourself (USB, WhatsApp, zip…) into the archive + catalogue.

Usage: python3 scripts/import_local.py manifest.yml --root /path/to/unzipped/folder [--no-compress]

manifest.yml is a list. Each item is either:
  - attach_to: <existing id>     # same document as an official entry already in data/documents.yml
    src: relative/path.pdf       #   → used only if that entry has no backup yet (official copy wins)
  - src: relative/path.pdf       # a new document
    id: short-slug
    title: …
    year: 2024 | null
    theme: <THEMES key>
    type: Guide | Protocole | …
    publisher: MSPS | ANAM | OMS | …   (optional, default MSPS)
    note: …                            (optional)
  - skip: relative/path            # documented skip (duplicate, not a document…), with reason:

Copies to archive/<theme>/<id>.pdf (Ghostscript-compressed if >3 MB and >=25 % smaller),
fills file/size/sha256/archived/pages, and appends new entries with source "Fichier personnel".
Files with the same sha256 as an already archived file are skipped automatically.
"""
import argparse, datetime, hashlib, shutil, sys, tempfile
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive_files import compress_pdf, sha256, CAT, ROOT, COMPRESS_ABOVE, MAX_BYTES  # noqa: E402

def pdf_pages(p):
    try:
        from pypdf import PdfReader
        return len(PdfReader(str(p)).pages)
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--root", required=True)
    ap.add_argument("--no-compress", action="store_true")
    a = ap.parse_args()
    root = Path(a.root)
    items = yaml.safe_load(open(a.manifest, encoding="utf-8"))
    data = yaml.safe_load(CAT.read_text(encoding="utf-8"))
    docs = data["documents"]
    by_id = {d["id"]: d for d in docs}
    src_sha_seen = set()
    # bytes already archived (official downloads keep their pre-compression hash)
    archived_sha = {d.get("original_sha256") or d.get("sha256"): d["id"] for d in docs if d.get("file")}
    today = datetime.date.today().isoformat()
    added = attached = skipped = 0
    for it in items:
        if "skip" in it:
            skipped += 1
            continue
        src = root / it["src"]
        if not src.exists():
            print(f"MISSING {src}", file=sys.stderr); continue
        h_src = sha256(src)
        if h_src in src_sha_seen:
            print(f"dup     {it['src']}"); skipped += 1; continue
        src_sha_seen.add(h_src)
        if h_src in archived_sha:
            print(f"same    {it['src']} == {archived_sha[h_src]} (already archived)"); skipped += 1; continue
        if "attach_to" in it:
            d = by_id[it["attach_to"]]
            if d.get("file"):
                print(f"has-bak {it['attach_to']} (official copy kept)"); skipped += 1; continue
        else:
            if it["id"] in by_id:
                print(f"exists  {it['id']}"); skipped += 1; continue
            d = {"id": it["id"], "title": it["title"], "year": it.get("year"), "theme": it["theme"],
                 "type": it["type"], "source": it.get("source", "Fichier personnel"), "url": it.get("url"),
                 "source_page": it.get("source_page")}
            if it.get("publisher"):
                d["publisher"] = it["publisher"]
            if it.get("note"):
                d["note"] = it["note"]
        ext = src.suffix.lower().lstrip(".")
        rel = Path("archive") / d["theme"] / f"{d['id']}.{ext}"
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            out = src
            if ext == "pdf" and not a.no_compress and src.stat().st_size > COMPRESS_ABOVE:
                small = Path(td) / "small.pdf"
                if compress_pdf(src, small):
                    out, d["compressed"] = small, True
            if out.stat().st_size > MAX_BYTES:
                print(f"TOO BIG {it['src']}", file=sys.stderr); continue
            shutil.copyfile(out, dest)
        d.update(file=rel.as_posix(), size=dest.stat().st_size, sha256=sha256(dest), archived=today)
        if ext == "pdf" and not d.get("pages"):
            d["pages"] = pdf_pages(dest)
        d.pop("archive_error", None)
        if "attach_to" in it:
            attached += 1; print(f"attach  {rel}")
        else:
            docs.append(d); by_id[d["id"]] = d; added += 1; print(f"new     {rel}")
    CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    print(f"done: {added} new, {attached} attached, {skipped} skipped")

if __name__ == "__main__":
    main()
