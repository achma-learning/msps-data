#!/usr/bin/env python3
"""Back up every document of data/documents.yml into the repo (archive/<theme>/<id>.<ext>).

Why: sante.gov.ma moves and deletes files. The wiki shows two buttons per document:
"Copie GitHub" (this backup) and "Version en ligne MSPS" (the official URL).

Usage:
  python3 scripts/archive_files.py                 # download every entry that has a url but no file
  python3 scripts/archive_files.py --only ID ...   # just these ids
  python3 scripts/archive_files.py --compress      # opt-in, lossy: never for archive/ (owner: keep the original)

Per entry it writes back: file, size, sha256, archived (date), and compressed: true when
Ghostscript shrank the PDF (only kept if it saves >= 25 %; original stays on sante.gov.ma).
Needs: curl, gs (ghostscript). Idempotent: entries that already have `file` are skipped.
"""
import argparse, re, concurrent.futures as cf, datetime, hashlib, shutil, subprocess, sys, tempfile, zipfile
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

MAGIC = ((b"%PDF-", "pdf"), (b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpg"), (b"{\\rtf", "rtf"))
OOXML = (("xl/", "xlsx"), ("word/", "docx"), ("ppt/", "pptx"))  # Office files are zip archives: the folder inside says which

def ext_for(url, ctype, head=b"", path=None):
    """Extension from the server's type, else the URL (query string dropped), else the file's content:
    a link such as …/download/4062 or hcp.ma/file/245768/ served as application/octet-stream is still a PDF,
    an RTF or an Excel file."""
    if ctype in EXT_BY_TYPE:
        return EXT_BY_TYPE[ctype]
    tail = unquote(url.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1]).rsplit(".", 1)
    if len(tail) == 2 and tail[1].isalnum() and len(tail[1]) <= 4:
        return tail[1].lower()
    e = next((e for sig, e in MAGIC if head.startswith(sig)), None)
    if e:
        return e
    if head.startswith(b"PK\x03\x04") and path:
        try:
            names = zipfile.ZipFile(path).namelist()
        except zipfile.BadZipFile:
            return "bin"
        return next((e for top, e in OOXML if any(n.startswith(top) for n in names)), "zip")
    return "bin"

def archive_one(d, compress):
    """Download one entry into archive/<theme>/<id>.<ext>. Returns the fields to merge into the entry."""
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw"
        # official URL first; if it is dead, the Internet Archive copies listed in `mirrors`
        wayback = [re.sub(r"(web\.archive\.org/web/\d+)/", r"\1id_/", m["url"]) for m in d.get("mirrors") or []
                   if "web.archive.org/web/" in m["url"]]
        errors, via = [], None
        for src in [d["url"]] + wayback:
            try:
                ctype = download(src, raw)
                if ctype == "application/pdf" and raw.read_bytes()[:5] != b"%PDF-":
                    raise RuntimeError("not a real PDF (HTML error page?)")
                via = src
                break
            except Exception as e:
                errors.append(str(e))
        if via is None:
            raise RuntimeError(" / ".join(errors))
        original_sha = sha256(raw)  # before compression: lets import_local.py spot identical personal copies
        ext = ext_for(d["url"], ctype, raw.read_bytes()[:8], raw)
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
        if via != d["url"]:
            extra["from_wayback"] = via
        return dict(extra, original_sha256=original_sha, file=rel.as_posix(), size=(ROOT / rel).stat().st_size,
                    sha256=sha256(ROOT / rel), archived=datetime.date.today().isoformat())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    # Owner's rule (2026-12-19): the backup is the original, byte for byte. Compression is opt-in only
    # (for a derived copy, never for archive/); --no-compress is kept for old command lines.
    ap.add_argument("--compress", action="store_true", help="gs-compress PDFs over 3 MB (lossy; not for archive/, see to-do.md)")
    ap.add_argument("--no-compress", action="store_true", help="default, kept for compatibility")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--limit", type=int, help="archive at most N entries (commit in batches)")
    ap.add_argument("--retry-failed", action="store_true", help="also retry entries that already have an archive_error")
    a = ap.parse_args()
    data = yaml.safe_load(CAT.read_text(encoding="utf-8"))
    todo = [d for d in data["documents"] if d.get("url") and not d.get("file") and not d.get("snapshot") and not d.get("duplicate_of")
            and (not a.only or d["id"] in a.only)
            and (a.only or a.retry_failed or not d.get("archive_error"))]
    todo = todo[:a.limit] if a.limit else todo
    print(f"{len(todo)} to archive")
    ok = fail = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:   # download+gs in parallel; YAML written only here
        futs = {ex.submit(archive_one, d, a.compress and not a.no_compress): d for d in todo}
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
