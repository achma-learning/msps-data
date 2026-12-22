#!/usr/bin/env python3
"""Upload the original of every document to the Internet Archive (archive.org), one item per document.

Second home for the originals, independent of GitHub (owner's decision, 2026-12-19). Each document
gets the item `msps-maroc-<id>` (an archive.org item is a folder of files), holding:
  <id>.<ext>              the original, byte for byte as MSPS published it;
  <id>.copie-github.<ext> only when the original could not be found again: the modified GitHub copy.
One item per document, not per theme: a complaint disables a whole item, so it then hides one
document, not 450; and each document gets its own page, metadata and full-text search.

Which file goes up (column `kind` of data/ia_items.tsv):
  original            the archive/ file is the original (no compression, no bookmarks written in)
  snapshot            the archive/ file is our PDF capture of a web page (Sehati articles, CAPM alerts)
  redownloaded        the 224 modified backups: original downloaded again from `url`/`mirrors`,
                      same sha256 as `original_sha256`
  redownloaded-pages  same, when no `original_sha256` was kept: same page count as the GitHub copy
  github-copy         original not found: the GitHub copy goes up, and the original is tried again
                      every 30 days
archive/ is not changed: the restored originals live on archive.org, so git does not grow.

data/ia_items.tsv is written by this script only (run by .github/workflows/ia-originals.yml); the
wiki reads it to show the "Original sur l'Internet Archive" button. Never edit it by hand.

Usage:
  python3 scripts/ia_upload.py --count             # how many documents need work (no network)
  python3 scripts/ia_upload.py --dry-run [--limit 5]
  IA_ACCESS_KEY=… IA_SECRET_KEY=… python3 scripts/ia_upload.py [--budget 300] [--limit N]
      [--daily-limit 25] [--only <id> …]
Keys: the owner's archive.org S3 keys, as repository secrets. Never write them in a file.
Needs: internetarchive, pymupdf, pyyaml, requests.
"""
import argparse, ast, csv, datetime, hashlib, os, re, sys, tempfile, time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "ia_items.tsv"
ERRORS = ROOT / "data" / "ia_errors.tsv"
COLS = ["id", "identifier", "file", "kind", "sha256", "uploaded", "checked"]
ERROR_COLS = ["id", "status", "attempts", "last_try", "error"]
PREFIX = "msps-maroc-"
RETRY_DAYS = 30
ERROR_RETRY_DAYS = 7
TODAY = datetime.date.today().isoformat()
UA = {"User-Agent": "msps-data-backup/1.0 (+https://github.com/achma-learning/msps-data)"}
LANG = {"fr": ["fre"], "ar": ["ara"], "fr+ar": ["fre", "ara"], "en": ["eng"]}
CREATOR = {"MSPS": "Ministère de la Santé et de la Protection Sociale (Maroc)"}
ACCOUNT_ROW = "__account__"
SPAM_MARKERS = ("appears to be spam", "please reduce your request rate", "total_tasks_queued",
                "exceeds global_limit")
PERMANENT_MARKERS = ("uploaded content is unacceptable", "syntax error detected in pdf data")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)


def site_url():
    m = re.search(r"^site_url:\s*(\S+)", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"), re.M)
    return (m.group(1) if m else "https://achma-learning.github.io/msps-data/").rstrip("/") + "/"


def theme_labels():
    """THEMES of hooks/generate_pages.py, read without importing mkdocs."""
    tree = ast.parse((ROOT / "hooks" / "generate_pages.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "THEMES":
            return {k: v[0] for k, v in ast.literal_eval(node.value).items()}
    return {}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_state():
    if not STATE.exists():
        return {}
    with STATE.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}


def save_state(state):
    with STATE.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for k in sorted(state):
            w.writerow({c: state[k].get(c, "") for c in COLS})


def load_errors():
    if not ERRORS.exists():
        return {}
    with ERRORS.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}


def save_errors(errors):
    with ERRORS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ERROR_COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for k in sorted(errors):
            w.writerow({c: errors[k].get(c, "") for c in ERROR_COLS})


def safe_error(message):
    """Remove credentials and email addresses before an exception reaches public Actions logs."""
    out = str(message)
    for secret in (os.environ.get("IA_ACCESS_KEY"), os.environ.get("IA_SECRET_KEY")):
        if secret:
            out = out.replace(secret, "[REDACTED]")
    return EMAIL_RE.sub("[REDACTED_EMAIL]", out)[:500]


def error_status(message):
    text = str(message).lower()
    if any(marker in text for marker in SPAM_MARKERS):
        return "blocked-account"
    if any(marker in text for marker in PERMANENT_MARKERS):
        return "permanent"
    return "retry"


def error_is_due(row, account_blocked=False):
    if not row:
        return True
    if row.get("status") == "permanent":
        return False
    if row.get("status") == "blocked-account":
        return not account_blocked
    last = datetime.date.fromisoformat(row.get("last_try") or "2000-01-01")
    return (datetime.date.today() - last).days >= ERROR_RETRY_DAYS


def pending_documents(docs, state, errors):
    account_blocked = errors.get(ACCOUNT_ROW, {}).get("status") == "blocked-account"
    if account_blocked:
        return []
    return [d for d in docs if needs_work(d, state.get(d["id"])) and error_is_due(errors.get(d["id"]))]


def modified(d):
    return bool(d.get("compressed") or d.get("bookmarks_added"))


def needs_work(d, row):
    """True if this document still has to be uploaded (or its original looked for again)."""
    if not row:
        return True
    if row["kind"] == "github-copy":
        return (datetime.date.today() - datetime.date.fromisoformat(row["checked"] or "2000-01-01")).days >= RETRY_DAYS
    if row["kind"] in ("original", "snapshot"):  # the backup was replaced since (e.g. new version of the file)
        return not modified(d) and d.get("sha256") and row["sha256"] != d["sha256"]
    return False


def raw(url):
    """A Wayback address serves the file with its toolbar unless `id_` follows the timestamp."""
    return re.sub(r"(web\.archive\.org/web/\d{14})(?!id_)/", r"\1id_/", url)


def fetch(url, tmp):
    url = raw(url)
    try:
        r = requests.get(url, headers=UA, timeout=180, stream=True, allow_redirects=True)
        if r.status_code != 200:
            return None
        p = Path(tmp) / "download"
        with p.open("wb") as f:
            for b in r.iter_content(1 << 20):
                f.write(b)
        return p if p.stat().st_size > 0 else None
    except requests.RequestException:
        return None


def page_count(path):
    try:
        import pymupdf
        with pymupdf.open(path) as doc:
            return doc.page_count
    except Exception:
        return -1


def pick(d, tmp):
    """(path, kind, sha256) of the file to upload."""
    path = ROOT / d["file"]
    if not modified(d):
        return path, ("snapshot" if d.get("snapshot") else "original"), sha256(path)
    want = d.get("original_sha256")
    for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []]:
        if not u or not u.startswith("http"):
            continue
        f = fetch(u, tmp)
        if not f:
            continue
        h = sha256(f)
        if want and h == want:
            return f, "redownloaded", h
        if not want and f.read_bytes()[:5] == b"%PDF-" and page_count(f) == page_count(path) > 0:
            return f, "redownloaded-pages", h
    return path, "github-copy", sha256(path)


def item_name(d, kind):
    ext = d["file"].rsplit(".", 1)[-1].lower()
    return f"{d['id']}.copie-github.{ext}" if kind == "github-copy" else f"{d['id']}.{ext}"


def metadata(d, kind, h, themes, site):
    ext = d["file"].rsplit(".", 1)[-1].lower()
    image = ext in ("jpg", "jpeg", "png")
    pub = d.get("publisher", "MSPS")
    creator = CREATOR.get(pub, pub)
    url = d.get("url") or ""
    link = f'<a href="{url}">{url}</a>' if url.startswith("http") else "(pas d'adresse en ligne)"
    what = {
        "original": f"Fichier original, tel que publié à l'adresse {link} (sha256 {h}).",
        "redownloaded": f"Fichier original, téléchargé de nouveau à l'adresse officielle le {TODAY} "
                        f"et vérifié par son empreinte (sha256 {h}).",
        "redownloaded-pages": f"Fichier original, téléchargé de nouveau à l'adresse officielle le {TODAY} "
                              f"(même nombre de pages que la copie de sauvegarde ; sha256 {h}).",
        "snapshot": f"Capture PDF de la page web {link}, faite le {d.get('archived', '?')}.",
        "github-copy": f"Copie de sauvegarde modifiée (compressée ou avec signets ajoutés) : l'original n'a pas "
                       f"encore été retrouvé. Adresse officielle : {link}.",
    }[kind]
    subject = ["Maroc", "santé publique", "Ministère de la Santé et de la Protection Sociale", themes.get(d["theme"], d["theme"])]
    subject += [d["type"]] if d.get("type") else []
    subject += ["Texte juridique"] if d.get("legal") else []
    subject += ["Guides2print"] if d.get("guides2print") else []
    md = {
        "mediatype": "image" if image else "texts",
        "collection": "opensource_image" if image else "opensource",
        "title": d["title"],
        "creator": creator,
        "subject": list(dict.fromkeys(subject)),
        "description": (f"<p>{what}</p><p>Fiche du document : <a href=\"{site}documents/{d['id']}/\">{site}documents/{d['id']}/</a>. "
                        "Collection « msps-data » : copies de sauvegarde des documents du Ministère de la Santé et de la "
                        "Protection Sociale du Maroc et de ses organismes. Site non officiel.</p>"),
        "msps_data_id": d["id"],
        "msps_data_kind": kind,
        "msps_data_sha256": h,
    }
    if d.get("year"):
        md["date"] = str(d["year"])
    if d.get("lang") in LANG:
        md["language"] = LANG[d["lang"]]
    if url.startswith("http"):
        md["source"] = url
    return md


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--count", action="store_true", help="print how many documents need work, then stop")
    ap.add_argument("--dry-run", action="store_true", help="show what would be uploaded; no network for uploads")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--limit", type=int, default=0, help="at most this many documents (0 = all)")
    ap.add_argument("--daily-limit", type=int, default=25,
                    help="at most this many upload attempts per run (0 = unlimited)")
    ap.add_argument("--budget", type=float, default=0, help="minutes; stop starting new uploads after that")
    a = ap.parse_args()
    docs = [d for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
            if d.get("file") and not d.get("duplicate_of") and (not a.only or d["id"] in a.only)]
    state = load_state()
    errors = load_errors()
    account_blocked = errors.get(ACCOUNT_ROW, {}).get("status") == "blocked-account"
    todo = pending_documents(docs, state, errors)
    if a.count:
        print(len(todo)); return
    if a.limit:
        todo = todo[: a.limit]
    if a.daily_limit:
        todo = todo[: a.daily_limit]
    themes, site = theme_labels(), site_url()
    session = None
    if not a.dry_run:
        from internetarchive import get_session
        ak, sk = os.environ.get("IA_ACCESS_KEY"), os.environ.get("IA_SECRET_KEY")
        if not ak or not sk:
            sys.exit("IA_ACCESS_KEY and IA_SECRET_KEY must be set (repository secrets)")
        session = get_session(config={"s3": {"access": ak, "secret": sk}})
    deadline = time.monotonic() + 60 * a.budget if a.budget else None
    done = {"ok": 0, "failed": 0, "permanent": 0, "taken": 0, "paused": 0}
    if account_blocked:
        print("uploads paused: archive.org previously rejected this account as spam; clear the "
              f"{ERRORS.relative_to(ROOT)} {ACCOUNT_ROW!r} row only after the account is unblocked")
    for n, d in enumerate(todo, 1):
        if deadline and time.monotonic() > deadline:
            print(f"time budget reached: {len(todo) - n + 1} left for the next run"); break
        ident = PREFIX + d["id"]
        row = state.get(d["id"])
        with tempfile.TemporaryDirectory() as tmp:
            if not (ROOT / d["file"]).exists():
                print(f"skip {d['id']}: {d['file']} not checked out"); continue
            src, kind, h = pick(d, tmp)
            if row and row["kind"] == "github-copy" and kind == "github-copy":
                row["checked"] = TODAY; print(f"still no original: {d['id']}"); continue
            name = item_name(d, kind)
            md = metadata(d, kind, h, themes, site)
            if a.dry_run:
                print(f"{kind:18} {ident}/{name}  {src.stat().st_size / 1e6:.1f} MB"); continue
            try:
                item = session.get_item(ident)
                if item.exists and item.metadata.get("msps_data_id") != d["id"]:
                    old = errors.get(d["id"], {})
                    errors[d["id"]] = {
                        "id": d["id"], "status": "permanent",
                        "attempts": int(old.get("attempts") or 0) + 1, "last_try": TODAY,
                        "error": "archive.org identifier belongs to another item",
                    }
                    print(f"TAKEN {ident}: identifier belongs to another item")
                    done["taken"] += 1
                    done["permanent"] += 1
                    continue
                if item.exists:  # ours: refresh what changed (kind, checksum, description)
                    item.modify_metadata({k: md[k] for k in ("msps_data_kind", "msps_data_sha256", "description")})
                rs = item.upload({name: str(src)}, metadata=md, retries=2, retries_sleep=60,
                                 verify=True, checksum=True, queue_derive=True)
                bad = [r for r in rs if getattr(r, "status_code", 200) >= 400]
                if bad:
                    raise RuntimeError(f"HTTP {bad[0].status_code}")
            except Exception as e:
                message = safe_error(e)
                status = error_status(message)
                old = errors.get(d["id"], {})
                attempts = int(old.get("attempts") or 0) + 1
                errors[d["id"]] = {"id": d["id"], "status": status, "attempts": attempts,
                                   "last_try": TODAY, "error": message}
                if status == "blocked-account":
                    errors[ACCOUNT_ROW] = {"id": ACCOUNT_ROW, "status": status,
                                           "attempts": str(int(errors.get(ACCOUNT_ROW, {}).get("attempts") or 0) + 1),
                                           "last_try": TODAY, "error": message}
                    done["paused"] += 1
                    print(f"PAUSED {ident}: archive.org rate limit or spam rejection; remaining uploads "
                          "will wait until the account is unblocked")
                    break
                done["failed"] += 1
                if status == "permanent":
                    done["permanent"] += 1
                print(f"FAIL {ident}: {type(e).__name__}: {message}")
                time.sleep(30)
                continue
        state[d["id"]] = {"id": d["id"], "identifier": ident, "file": name, "kind": kind, "sha256": h,
                          "uploaded": TODAY, "checked": TODAY}
        errors.pop(d["id"], None)
        done["ok"] += 1
        print(f"ok   {kind:18} https://archive.org/details/{ident}", flush=True)
        if done["ok"] % 10 == 0:
            save_state(state)
        if n < len(todo):
            time.sleep(60)
    if not a.dry_run:
        save_state(state)
        save_errors(errors)
    kinds = {}
    for r in state.values():
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    summary = (f"Internet Archive: {done['ok']} uploaded this run, {done['failed']} failed "
               f"({done['permanent']} permanent), {done['taken']} identifiers taken, "
               f"{done['paused']} rate-limit pauses; "
               f"{len(state)}/{len(docs)} documents on archive.org ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))})")
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary + "\n")


if __name__ == "__main__":
    main()
