#!/usr/bin/env python3
"""Back up every document of data/documents.yml into the repo (archive/<theme>/<id>.<ext>).

Why: sante.gov.ma moves and deletes files. The wiki shows two buttons per document:
"Copie GitHub" (this backup) and "Version en ligne MSPS" (the official URL).

Usage:
  python3 scripts/archive_files.py                 # download every entry that has a url but no file
  python3 scripts/archive_files.py --only ID ...   # just these ids
  python3 scripts/archive_files.py --no-compress   # keep originals byte-for-byte

Per entry it writes back: file, size, sha256, archived (date), and compressed: true when
Ghostscript shrank the PDF (only kept if it saves >= 25 %; original stays on sante.gov.ma).
Needs: curl, gs (ghostscript). Idempotent: entries that already have `file` are skipped.
"""
import argparse, concurrent.futures as cf, datetime, hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import unquote
import yaml

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "documents.yml"
ARCHIVE = ROOT / "archive"
MAX_BYTES = 95 * 2**20          # GitHub refuses files > 100 MB
COMPRESS_ABOVE = 3 * 2**20      # don't bother recompressing small PDFs
EXT_BY_TYPE = {"application/pdf": "pdf", "image/png": "png", "image/jpeg": "jpg",
               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx"}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def download(url, dest):
    """Return content-type or raise. Uses curl (handles the site's odd TLS/redirects)."""
    r = subprocess.run(["curl", "-sSL", "--fail", "-m", "300", "-A", "Mozilla/5.0",
                        "-o", str(dest), "-w", "%{content_type}", url], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"curl exit {r.returncode}")
    return r.stdout.split(";")[0].strip().lower()

def compress_pdf(src, dst):
    """Ghostscript at 200 dpi images. Returns True if dst was written and is >= 25 % smaller."""
    if not shutil.which("gs"):
        return False
    try:
        r = subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pdfwrite",
                        "-dCompatibilityLevel=1.6", "-dPDFSETTINGS=/ebook",
                        "-dColorImageResolution=200", "-dGrayImageResolution=200", "-dMonoImageResolution=400",
                        "-dDetectDuplicateImages=true", f"-sOutputFile={dst}", str(src)],
                       capture_output=True, timeout=900)
    except subprocess.TimeoutExpired:  # very heavy PDF: keep the original rather than fail
        return False
    return r.returncode == 0 and dst.exists() and dst.stat().st_size <= 0.75 * src.stat().st_size

def ext_for(url, ctype):
    if ctype in EXT_BY_TYPE:
        return EXT_BY_TYPE[ctype]
    tail = unquote(url.rsplit("/", 1)[-1]).rsplit(".", 1)
    return tail[1].lower()[:4] if len(tail) == 2 else "bin"

def archive_one(d, compress):
    """Download one entry into archive/<theme>/<id>.<ext>. Returns the fields to merge into the entry."""
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw"
        ctype = download(d["url"], raw)
        original_sha = sha256(raw)  # before compression: lets import_local.py spot identical personal copies
        if ctype == "application/pdf" and raw.read_bytes()[:5] != b"%PDF-":
            raise RuntimeError("not a real PDF (HTML error page?)")
        ext = ext_for(d["url"], ctype)
        out, extra = raw, {}
        if ext == "pdf" and compress and raw.stat().st_size > COMPRESS_ABOVE:
            small = Path(td) / "small.pdf"
            if compress_pdf(raw, small):
                out, extra["compressed"] = small, True
        if out.stat().st_size > MAX_BYTES:
            raise RuntimeError(f"too big for GitHub ({out.stat().st_size >> 20} MB)")
        rel = Path("archive") / d["theme"] / f"{d['id']}.{ext}"
        (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(out), ROOT / rel)
        return dict(extra, original_sha256=original_sha, file=rel.as_posix(), size=(ROOT / rel).stat().st_size,
                    sha256=sha256(ROOT / rel), archived=datetime.date.today().isoformat())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--no-compress", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    data = yaml.safe_load(CAT.read_text(encoding="utf-8"))
    todo = [d for d in data["documents"] if d.get("url") and not d.get("file")
            and (not a.only or d["id"] in a.only)]
    print(f"{len(todo)} to archive")
    ok = fail = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:   # download+gs in parallel; YAML written only here
        futs = {ex.submit(archive_one, d, not a.no_compress): d for d in todo}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            d = futs[fut]
            try:
                d.update(fut.result()); d.pop("archive_error", None); ok += 1
                print(f"[{i}/{len(todo)}] ok  {d['size'] >> 10:>7} KB {'(gs) ' if d.get('compressed') else ''}{d['file']}", flush=True)
            except Exception as e:  # keep going; report at the end
                d["archive_error"] = str(e)[:200]; fail += 1
                print(f"[{i}/{len(todo)}] ERR {d['id']}: {e}", file=sys.stderr, flush=True)
            if i % 10 == 0:  # save progress regularly
                CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    print(f"done: {ok} archived, {fail} failed")

if __name__ == "__main__":
    main()
