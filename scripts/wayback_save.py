#!/usr/bin/env python3
"""Make sure the Wayback Machine holds a capture of every document's official address.

An upload to archive.org proves we have a copy; a Wayback capture of the MSPS address proves that
MSPS published this file at that address on that date (anyone can upload anything, but only a
capture shows where the file came from). For each document with an official `url`:
  1. ask the CDX index whether a capture with HTTP status 200 already exists: keep the latest one;
  2. else ask Save Page Now (SPN2, authenticated with the owner's archive.org keys) to capture it,
     a few at a time, and note the capture's timestamp.
Results go to data/wayback_saved.tsv (written by this script only, run by
.github/workflows/ia-originals.yml); the wiki shows a "Capture Wayback Machine" button from it.
A failed address is tried again after 7 days, at most 3 times.

Usage:
  python3 scripts/wayback_save.py --count
  IA_ACCESS_KEY=… IA_SECRET_KEY=… python3 scripts/wayback_save.py [--budget 300] [--limit N]
Needs: pyyaml, requests. Runs where web.archive.org is reachable (not Claude's sandbox).
"""
import argparse, csv, datetime, os, sys, time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "wayback_saved.tsv"
COLS = ["id", "url", "status", "timestamp", "via", "tries", "last_try"]
CDX = "https://web.archive.org/cdx/search/cdx"
SAVE = "https://web.archive.org/save"
TODAY = datetime.date.today()
UA = "msps-data-backup/1.0 (+https://github.com/achma-learning/msps-data)"
IN_FLIGHT = 4
ACCOUNT_ROW = "__account__"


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


def wanted(d):
    u = d.get("url") or ""
    return u.startswith("http") and "archive.org/" not in u and not d.get("from_wayback")


def needs_work(d, row, account_blocked=False):
    if not row or row["url"] != d["url"]:
        return True
    if row["status"] == "success":
        return False
    if row["status"] == "error:blocked-user" and not account_blocked:
        return True
    tries = int(row.get("tries") or 0)
    last = datetime.date.fromisoformat(row.get("last_try") or "2000-01-01")
    return tries < 3 and (TODAY - last).days >= 7


def blocked_user(response, payload):
    detail = " ".join(str(payload.get(k) or "") for k in ("status_ext", "message", "status")).lower()
    return "blocked-user" in detail or (response is not None and response.status_code == 403
                                         and "blocked" in detail)


def account_is_blocked(state):
    marker = state.get(ACCOUNT_ROW)
    if marker is not None:
        return marker.get("status") == "blocked-user"
    return any("blocked-user" in row.get("status", "") for row in state.values())


def existing_capture(s, url):
    try:
        r = s.get(CDX, params={"url": url, "output": "json", "fl": "timestamp,statuscode",
                               "filter": "statuscode:200", "limit": "-1"}, timeout=60)
        rows = r.json() if r.status_code == 200 and r.text.strip() else []
        return rows[-1][0] if len(rows) > 1 else None
    except (requests.RequestException, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--count", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--budget", type=float, default=0, help="minutes")
    a = ap.parse_args()
    docs = [d for d in yaml.safe_load((ROOT / "data/documents.yml").read_text(encoding="utf-8"))["documents"]
            if not d.get("duplicate_of") and wanted(d)]
    state = load_state()
    account_blocked = account_is_blocked(state)
    if account_blocked and ACCOUNT_ROW not in state:
        state[ACCOUNT_ROW] = {"id": ACCOUNT_ROW, "url": "", "status": "blocked-user",
                             "timestamp": "", "via": "", "tries": 0, "last_try": TODAY.isoformat()}
    todo = [d for d in docs if needs_work(d, state.get(d["id"]), account_blocked)]
    if a.count:
        print(len(todo)); return
    if a.limit:
        todo = todo[: a.limit]
    ak, sk = os.environ.get("IA_ACCESS_KEY"), os.environ.get("IA_SECRET_KEY")
    if not ak or not sk:
        sys.exit("IA_ACCESS_KEY and IA_SECRET_KEY must be set (repository secrets)")
    s = requests.Session()
    s.headers.update({"User-Agent": UA})
    auth = {"Accept": "application/json", "Authorization": f"LOW {ak}:{sk}"}
    deadline = time.monotonic() + 60 * a.budget if a.budget else None
    count = {"existing": 0, "saved": 0, "failed": 0, "blocked": 0}

    def record(d, status, ts="", via="", count_attempt=True):
        old = state.get(d["id"]) or {}
        tries = 0 if status == "success" else int(old.get("tries") or 0) + int(count_attempt)
        state[d["id"]] = {"id": d["id"], "url": d["url"], "status": status, "timestamp": ts, "via": via,
                          "tries": tries, "last_try": TODAY.isoformat()}

    queue, flight = list(todo), {}  # flight: job_id -> (doc, started)
    saved_at = 0
    rate_limits = 0
    while queue or flight:
        if deadline and time.monotonic() > deadline and not flight:
            print(f"time budget reached: {len(queue)} left for the next run"); break
        while queue and len(flight) < IN_FLIGHT and not (deadline and time.monotonic() > deadline):
            d = queue.pop(0)
            ts = existing_capture(s, d["url"])
            if ts:
                record(d, "success", ts, "existing"); count["existing"] += 1; continue
            if account_blocked:
                record(d, "error:blocked-user", count_attempt=False)
                count["blocked"] += 1
                continue
            try:
                r = s.post(SAVE, headers=auth, data={"url": d["url"], "skip_first_archive": "1",
                                                     "if_not_archived_within": "365d"}, timeout=120)
                j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            except (requests.RequestException, ValueError) as e:
                r, j = None, {"status_ext": f"error:{type(e).__name__}"}
            if blocked_user(r, j):
                account_blocked = True
                state[ACCOUNT_ROW] = {"id": ACCOUNT_ROW, "url": "", "status": "blocked-user",
                                     "timestamp": "", "via": "", "tries": 0, "last_try": TODAY.isoformat()}
                record(d, "error:blocked-user", count_attempt=False)
                count["blocked"] += 1
                print("Save Page Now reports this account as blocked; stopping new capture requests. "
                      "CDX checks will continue.")
                continue
            if r is not None and r.status_code == 429:
                queue.insert(0, d)
                rate_limits += 1
                delay = min(900, 60 * 2 ** min(rate_limits, 4))
                print(f"slow down (429): waiting {delay} seconds")
                time.sleep(delay)
                break
            if j.get("job_id"):
                flight[j["job_id"]] = (d, time.monotonic())
            else:
                ext = j.get("status_ext") or j.get("message") or f"HTTP {getattr(r, 'status_code', '?')}"
                if "session-limit" in str(ext) or "too-many" in str(ext):
                    rate_limits += 1
                    queue.insert(0, d)
                    time.sleep(min(900, 60 * 2 ** min(rate_limits, 4)))
                    break
                record(d, f"error:{str(ext)[:80]}"); count["failed"] += 1
            time.sleep(3)
        time.sleep(10)
        for job, (d, t0) in list(flight.items()):
            try:
                j = s.get(f"{SAVE}/status/{job}", headers=auth, timeout=60).json()
            except (requests.RequestException, ValueError):
                continue
            st = j.get("status")
            if st == "success":
                record(d, "success", j.get("timestamp", ""), "save"); count["saved"] += 1; del flight[job]
                print(f"ok   {j.get('timestamp')} {d['url']}", flush=True)
            elif st == "error" or time.monotonic() - t0 > 300:
                ext = j.get("status_ext") or "timeout"
                if blocked_user(None, j):
                    account_blocked = True
                    state[ACCOUNT_ROW] = {"id": ACCOUNT_ROW, "url": "", "status": "blocked-user",
                                         "timestamp": "", "via": "", "tries": 0, "last_try": TODAY.isoformat()}
                    record(d, "error:blocked-user", count_attempt=False); count["blocked"] += 1
                    print("Save Page Now reports this account as blocked; stopping new capture requests. "
                          "CDX checks will continue.")
                else:
                    record(d, f"error:{ext[:80]}"); count["failed"] += 1
                    print(f"FAIL {d['url']}: {ext}", flush=True)
                del flight[job]
        if sum(count.values()) - saved_at >= 25:
            save_state(state); saved_at = sum(count.values())
    save_state(state)
    ok = sum(1 for r in state.values() if r["status"] == "success")
    summary = (f"Wayback Machine: {count['existing']} already captured, {count['saved']} newly captured, "
               f"{count['failed']} failed, {count['blocked']} deferred while the account is blocked; "
               f"{ok}/{len(docs)} official addresses have a capture")
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary + "\n")


if __name__ == "__main__":
    main()
