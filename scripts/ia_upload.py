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

Pacing. Measured on the runs of 20–23 Dec. 2026 (one upload every ~30 s, the timestamps of the "ok"
lines): archive.org's anti-spam check ("Please reduce your request rate … appears to be spam")
let 5–23 uploads through in 3–24 min, then refused for ~46 min (45.6–48.6 in most cases), with short
1–17 min blips in between; the first stretch of every day ended after 5–9 quick uploads, so speed is
the trigger. Nobody knows the safe speed, so the script measures it, as TCP does on a network:
it starts one upload every --spacing s (90), shortens the gap by --step s (3) after each success
down to --min-spacing (60), and doubles it (up to --max-spacing, 600) once per refusal block; it
remembers the gap that caused a block and never goes below --memory (1.25) times it again in that
run (TCP's "ssthresh"). On a model fitted to the logs (> 12 uploads in 15 min → 46 min block) this
gives ~190 uploads a run with 2 refused requests, against ~72 and ~480 for the old loop. A
refusal is retried on the same file after the --waits schedule (3 min: most blips are over; 44 min:
the rest of the ~46 min penalty; then 15 min each), so a block costs ~2 refused requests, not the 50–80
of the old loop (each of which sent the whole file). The run stops for the day after --max-blocked
minutes in one block or --max-refusals in all; the next run goes on. The S3 load is checked first
(`check_limit`: archive.org's global task queue, ~11,000 of 12,000 on 23 Dec.).
A read timeout is not a failure: archive.org often stores the file and answers late, so the item
is checked (same md5) before anything is retried. A PDF that archive.org refuses as malformed
("Uploaded content is unacceptable") goes up inside a .zip, bytes unchanged.
Order: the 224 modified backups first (archive.org is the only place their original is kept), then
Guides2print, then the rest. Problems are kept in data/ia_errors.tsv (`retry`: next run;
`permanent`: not retried until the row is removed). Error text is stripped of e-mail addresses and
keys before it reaches the public Actions log.

When archive.org takes nothing at all, the run ends in error (red job) and data/ia_status.tsv says since when;
--count then answers 0 for 7 days, so the workflow tries once a week instead of twice a day.

Usage:
  python3 scripts/ia_upload.py --count             # how many documents need work (no network)
  python3 scripts/ia_upload.py --dry-run [--limit 5]
  IA_ACCESS_KEY=… IA_SECRET_KEY=… python3 scripts/ia_upload.py [--budget 290] [--limit N] [--only <id> …]
      [--spacing 90] [--min-spacing 60] [--max-spacing 600] [--step 3] [--memory 1.25] [--waits 3,44,15]
      [--max-blocked 120] [--max-refusals 25]
Keys: the owner's archive.org S3 keys, as repository secrets. Never write them in a file.
Needs: internetarchive, pymupdf, pyyaml, requests.
"""
import argparse, ast, csv, datetime, hashlib, os, re, signal, sys, tempfile, time, zipfile
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "ia_items.tsv"
ERRORS = ROOT / "data" / "ia_errors.tsv"
COLS = ["id", "identifier", "file", "kind", "sha256", "uploaded", "checked"]
ERROR_COLS = ["id", "status", "attempts", "last_try", "error"]
THROTTLE = ("appears to be spam", "reduce your request rate", "total_tasks_queued", "global_limit",
            "slowdown", "slow down", "s3 is overloaded")
BAD_CONTENT = ("uploaded content is unacceptable", "syntax error detected")
TIMEOUT = ("readtimeout", "read timed out", "connectionerror", "connection aborted", "remotedisconnected")
EMAIL = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
PREFIX = "msps-maroc-"
RETRY_DAYS = 30
REST_DAYS = 7
TODAY = datetime.date.today().isoformat()
UA = {"User-Agent": "msps-data-backup/1.0 (+https://github.com/achma-learning/msps-data)"}
LANG = {"fr": ["fre"], "ar": ["ara"], "fr+ar": ["fre", "ara"], "en": ["eng"]}
CREATOR = {"MSPS": "Ministère de la Santé et de la Protection Sociale (Maroc)"}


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
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t") if not r["id"].startswith("__")}


def save_errors(errors):
    with ERRORS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ERROR_COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for k in sorted(errors):
            w.writerow({c: errors[k].get(c, "") for c in ERROR_COLS})


def load_status():
    """Does archive.org take our files? {result: open|refused, since, last_try}, or {} before the first run."""
    p = STATE.with_name("ia_status.tsv")
    if not p.exists():
        return {}
    with p.open(encoding="utf-8", newline="") as f:
        return next(csv.DictReader(f, delimiter="\t"), {})


def save_status(result):
    old = load_status()
    row = {"result": result, "since": old["since"] if old.get("result") == result else TODAY, "last_try": TODAY}
    with STATE.with_name("ia_status.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(row), delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerow(row)


def resting(status):
    """While archive.org refuses the account, one try a week: insisting looks like the spam it suspects."""
    return status.get("result") == "refused" and \
        (datetime.date.today() - datetime.date.fromisoformat(status["last_try"])).days < REST_DAYS


def safe(message):
    """Error text fit for a public log: no keys, no e-mail address, one line."""
    out = str(message)
    for secret in (os.environ.get("IA_ACCESS_KEY"), os.environ.get("IA_SECRET_KEY")):
        if secret:
            out = out.replace(secret, "[key]")
    return " ".join(EMAIL.sub("[account]", out).split())[:300]


def classify(message):
    """throttle (archive.org asks us to slow down), bad-content, timeout, or other."""
    t = str(message).lower()
    if any(m in t for m in THROTTLE):
        return "throttle"
    if any(m in t for m in BAD_CONTENT):
        return "bad-content"
    if any(m in t for m in TIMEOUT):
        return "timeout"
    return "other"


def error_due(row):
    """A `retry` problem is tried again on the next day's run; a `permanent` one is not."""
    if not row:
        return True
    return row.get("status") != "permanent" and (row.get("last_try") or "") < TODAY


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def remote_has(item, name, digest):
    return any(f.get("name") == name and f.get("md5") == digest for f in (item.files or []))


def priority(d):
    return 0 if modified(d) else 1 if d.get("guides2print") else 2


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
    ap.add_argument("--force", action="store_true", help="with --count: also in the week of rest after a refusal")
    ap.add_argument("--dry-run", action="store_true", help="show what would be uploaded; no network for uploads")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--limit", type=int, default=0, help="at most this many documents (0 = all)")
    ap.add_argument("--budget", type=float, default=0, help="minutes; stop starting new uploads after that")
    ap.add_argument("--spacing", type=float, default=90, help="seconds between two upload starts, at first")
    ap.add_argument("--min-spacing", type=float, default=60, help="fastest pace, seconds")
    ap.add_argument("--max-spacing", type=float, default=600, help="slowest pace, seconds")
    ap.add_argument("--step", type=float, default=3, help="seconds taken off the gap after each success")
    ap.add_argument("--memory", type=float, default=1.25,
                    help="after a block, never again go faster than the gap that caused it times this (1 = forget)")
    ap.add_argument("--waits", default="3,44,15", help="minutes before retrying after the 1st, 2nd, then each refusal in a row")
    ap.add_argument("--max-blocked", type=float, default=120, help="minutes of one refusal block after which the run stops")
    ap.add_argument("--max-refusals", type=int, default=25, help="refusals in all after which the run stops for the day")
    a = ap.parse_args()
    waits = [float(x) for x in a.waits.split(",") if x.strip()] or [15.0]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)  # true timestamps in the Actions log, line by line
    docs = [d for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
            if d.get("file") and not d.get("duplicate_of") and (not a.only or d["id"] in a.only)]
    state, errors = load_state(), load_errors()
    todo = sorted((d for d in docs if needs_work(d, state.get(d["id"])) and error_due(errors.get(d["id"]))), key=priority)
    if a.count:
        if resting(load_status()) and not a.force:
            print(f"archive.org refused the last run ({load_status()['last_try']}): next try {REST_DAYS} days after it", file=sys.stderr)
            todo = []
        print(len(todo)); return 0
    if a.limit:
        todo = todo[: a.limit]
    themes, site = theme_labels(), site_url()
    session = ak = None
    if not a.dry_run:
        from internetarchive import get_session
        ak, sk = os.environ.get("IA_ACCESS_KEY"), os.environ.get("IA_SECRET_KEY")
        if not ak or not sk:
            sys.exit("IA_ACCESS_KEY and IA_SECRET_KEY must be set (repository secrets)")
        session = get_session(config={"s3": {"access": ak, "secret": sk}})
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # a cancelled job still saves its progress
    deadline = time.monotonic() + 60 * a.budget if a.budget else float("inf")
    spacing, refusals, last_start, floor = a.spacing, 0, -1e9, a.min_spacing
    in_row, blocked_since, blocks, blocked_min = 0, None, 0, 0.0  # current refusal block, and totals
    done = {"uploaded": 0, "already there": 0, "failed": 0, "taken": 0}
    stop = ""

    def left(seconds=0):
        return time.monotonic() + seconds < deadline

    def note_error(d, status, message):
        old = errors.get(d["id"], {})
        errors[d["id"]] = {"id": d["id"], "status": status, "attempts": int(old.get("attempts") or 0) + 1,
                           "last_try": TODAY, "error": message}

    try:
        for d in todo:
            if stop:
                break
            if not left():
                stop = "time budget reached"; break
            ident, row = PREFIX + d["id"], state.get(d["id"])
            if not (ROOT / d["file"]).exists():
                print(f"skip {d['id']}: {d['file']} not checked out"); continue
            with tempfile.TemporaryDirectory() as tmp:
                src, kind, h = pick(d, tmp)
                if row and row["kind"] == "github-copy" and kind == "github-copy":
                    row["checked"] = TODAY; print(f"still no original: {d['id']}"); continue
                name = item_name(d, kind)
                md = metadata(d, kind, h, themes, site)
                if a.dry_run:
                    print(f"{kind:18} {ident}/{name}  {src.stat().st_size / 1e6:.1f} MB"); continue
                digest, result, tries = md5(src), None, 0
                while result is None:
                    wait = last_start + spacing - time.monotonic()
                    if wait > 0:
                        if not left(wait):
                            stop = "time budget reached"; break
                        time.sleep(wait)
                    try:
                        if session.s3_is_overloaded(identifier=ident, access_key=ak):
                            raise RuntimeError("s3 is overloaded (check_limit)")
                        item = session.get_item(ident)
                        if item.exists and item.metadata.get("msps_data_id") != d["id"]:
                            result = "taken"; break
                        if item.exists and remote_has(item, name, digest):
                            result = "already there"; break
                        last_start = time.monotonic()
                        if item.exists:  # ours, but the file changed: refresh only what differs (each change is a task)
                            diff = {k: md[k] for k in ("msps_data_kind", "msps_data_sha256", "description")
                                    if item.metadata.get(k) != md[k]}
                            if diff:
                                item.modify_metadata(diff)
                        rs = item.upload({name: str(src)}, metadata=md, retries=3, retries_sleep=120, verify=True,
                                         checksum=True, queue_derive=True, request_kwargs={"timeout": (30, 900)})
                        bad = [r for r in rs if getattr(r, "status_code", 200) >= 400]
                        if bad:
                            raise RuntimeError(f"HTTP {bad[0].status_code} {getattr(bad[0], 'text', '')[:200]}")
                        result = "uploaded"
                    except Exception as e:
                        msg = safe(f"{type(e).__name__}: {e}")
                        cls = classify(msg)
                        if cls == "throttle":
                            refusals += 1; in_row += 1
                            if in_row == 1:  # a new block: halve the speed once, and remember the pace that caused it
                                blocks += 1; blocked_since = time.monotonic()
                                floor = min(a.max_spacing, max(floor, spacing * a.memory))
                                spacing = min(a.max_spacing, max(spacing * 2, floor))
                            pause = 60 * waits[min(in_row, len(waits)) - 1]
                            so_far = (time.monotonic() - blocked_since) / 60
                            if refusals > a.max_refusals:
                                stop = f"archive.org refused {refusals} times (anti-spam rate limit)"; break
                            if so_far + pause / 60 > a.max_blocked:
                                stop = f"archive.org refused for more than {a.max_blocked:.0f} min in a row"; break
                            if not left(pause):
                                stop = "time budget reached during a refusal"; break
                            print(f"wait {ident}: archive.org refused ({in_row} in a row, blocked {so_far:.0f} min: {msg[:70]}); "
                                  f"retrying in {pause / 60:.0f} min, then one upload every {spacing:.0f} s")
                            time.sleep(pause); continue
                        if cls == "timeout" and tries < 1:  # often stored anyway: check before uploading again
                            tries += 1; time.sleep(90)
                            try:
                                if remote_has(session.get_item(ident), name, digest):
                                    result = "uploaded"; break
                            except Exception:
                                pass
                            continue
                        if cls == "bad-content" and not name.endswith(".zip"):
                            z = Path(tmp) / f"{name}.zip"
                            with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
                                zf.write(src, arcname=name)
                            print(f"zip  {ident}: archive.org refused the file as malformed; sending it inside {z.name}")
                            md["description"] = md["description"].replace("</p>", " Le fichier est dans une archive .zip "
                                                                          "(octets inchangés) : archive.org refusait le PDF.</p>", 1)
                            src, name, digest = z, z.name, md5(z); continue
                        note_error(d, "permanent" if cls == "bad-content" else "retry", msg)
                        result = "failed"
                        print(f"FAIL {ident}: {msg}", flush=True)
                if result is None:
                    break
                if in_row and result in ("uploaded", "failed"):  # archive.org answered something else: the block is over
                    blocked_min += (time.monotonic() - blocked_since) / 60
                    print(f"open again after {(time.monotonic() - blocked_since) / 60:.0f} min and {in_row} refusals")
                    in_row = 0
                if result == "uploaded" and not in_row:
                    spacing = max(floor, spacing - a.step)
                done[result] += 1
                if result == "taken":
                    note_error(d, "permanent", "the identifier belongs to another archive.org item")
                    print(f"TAKEN {ident}: the identifier belongs to another archive.org item"); continue
                if result == "failed":
                    continue
                state[d["id"]] = {"id": d["id"], "identifier": ident, "file": name, "kind": kind, "sha256": h,
                                  "uploaded": TODAY, "checked": TODAY}
                errors.pop(d["id"], None)
                print(f"ok   {kind:18} {result:13} gap {spacing:3.0f} s  https://archive.org/details/{ident}")
                if (done["uploaded"] + done["already there"]) % 10 == 0:
                    save_state(state)
    finally:
        if not a.dry_run:
            save_state(state); save_errors(errors)
    if stop:
        print(f"stopped: {stop}; the next run goes on")
    kinds = {}
    for r in state.values():
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    left_n = sum(1 for d in docs if needs_work(d, state.get(d["id"])))
    summary = (f"Internet Archive: {done['uploaded']} uploaded, {done['already there']} already there, {done['failed']} failed, "
               f"{refusals} refusals in {blocks} blocks ({blocked_min:.0f} min blocked), pace at the end one upload every "
               f"{spacing:.0f} s{'; ' + stop if stop else ''}. {len(state)}/{len(docs)} documents on "
               f"archive.org ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); {left_n} to go")
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary + "\n")
    passed = done["uploaded"] + done["already there"]
    if a.dry_run or not (passed or refusals or done["failed"]):
        return 0
    if passed or refusals:
        save_status("open" if passed else "refused")
    if not passed:
        print("::error::archive.org took no file in this run (see the summary line above)")
    return 0 if passed else 1  # a job that sent nothing must turn red: 13 runs stayed green in December 2026

if __name__ == "__main__":
    sys.exit(main())
