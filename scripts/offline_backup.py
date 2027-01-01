#!/usr/bin/env python3
"""Offline copy of the repositories on a USB drive, and the test that it can rebuild everything.

Plug the drive in, run `update`, unplug it. Once a month is enough. Needs Python 3.9+ and git, nothing else.

  python offline_backup.py update E:\\sauvegarde            # msps-data and drh.sante---userscript (public)
  python offline_backup.py update F:\\ --private            # drh-sante-docs: ONLY on an encrypted drive, it names people
  python offline_backup.py check  E:\\sauvegarde            # no internet: read every file again and compare
  python offline_backup.py restore E:\\sauvegarde D:\\essai  # rebuild the folders from the drive alone, and compare

Why it holds against a hacker or a mistake:
- each repository is a bare git copy, with its whole history. An update only ADDS: if `main` was rewritten or
  cut on GitHub, git refuses it, the drive keeps the good version, and the script says ALERT;
- fingerprints-<repo>.tsv on the drive holds the SHA-256 of every document the drive has ever seen in archive/ or
  documents/. A document that changes or disappears later is reported, even if the list on GitHub was changed too;
- it never writes to GitHub.
"""
import argparse, hashlib, os, re, subprocess, sys
from pathlib import Path

OWNER = "https://github.com/achma-learning/"
PUBLIC = ["msps-data", "drh.sante---userscript"]
PRIVATE = ["drh-sante-docs"]
KEPT = ("archive/", "documents/")  # folders whose files never change once added


def git(*args, cwd=None, ok=(0,)):
    r = subprocess.run(["git", *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode not in ok:
        raise RuntimeError(r.stderr.strip() or f"git {args[0]}: code {r.returncode}")
    return r


def fingerprints(bare):
    """path -> SHA-256 of every file of main, read from the drive itself."""
    paths = {}
    for line in git("-c", "core.quotepath=off", "ls-tree", "-r", "-z", "main", cwd=bare).stdout.split("\0"):
        if line:
            meta, path = line.split("\t", 1)
            if meta.split()[1] == "blob":
                paths[path] = meta.split()[2]
    out = {}
    # one object at a time: git stops writing until we read, so nothing piles up in memory
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=bare, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        for path, blob in paths.items():
            p.stdin.write(blob.encode() + b"\n"); p.stdin.flush()
            head = p.stdout.readline().split()
            if len(head) != 3:
                out[path] = "missing"; continue
            h, left = hashlib.sha256(), int(head[2])
            while left:
                b = p.stdout.read(min(left, 1 << 20))
                if not b:
                    raise RuntimeError(f"damaged copy, cannot read {path}")
                h.update(b); left -= len(b)
            p.stdout.read(1)
            out[path] = h.hexdigest()
        p.stdin.close()
    return out


def catalogue(bare):
    """file -> sha256 written in msps-data's own catalogue."""
    text = git("show", "main:data/documents.yml", cwd=bare, ok=(0, 128)).stdout
    out = {}
    for entry in re.split(r"(?m)^- ", text):
        f, s = re.search(r"(?m)^  file: (\S+)$", entry), re.search(r"(?m)^  sha256: (\w+)$", entry)
        if f and s:
            out[f.group(1)] = s.group(1)
    return out


def compare(bare, log, learn):
    """Alerts of one repository; with `learn`, new documents join the drive's own list."""
    now, alerts = fingerprints(bare), []
    known = dict(l.split("\t", 1)[::-1] for l in log.read_text(encoding="utf-8").splitlines()) if log.exists() else {}
    for path, h in known.items():
        if path not in now:
            alerts.append(f"disappeared from main: {path} (still in the history on this drive)")
        elif now[path] != h:
            alerts.append(f"changed since the drive first saw it: {path}")
    for path, h in catalogue(bare).items():
        if now.get(path) != h:
            alerts.append(f"does not match the catalogue: {path}")
    alerts += [f"cannot be read: {p}" for p, h in now.items() if h == "missing"]
    if learn:
        known = {**{p: h for p, h in now.items() if p.startswith(KEPT) and h != "missing"}, **known}
        tmp = log.with_suffix(".tmp")
        tmp.write_text("".join(f"{h}\t{p}\n" for p, h in sorted(known.items())), encoding="utf-8")
        os.replace(tmp, log)
    return now, alerts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=["update", "check", "restore"])
    ap.add_argument("drive", type=Path)
    ap.add_argument("to", type=Path, nargs="?", help="restore: an empty folder")
    ap.add_argument("--private", action="store_true", help="drh-sante-docs, instead of the public repositories")
    ap.add_argument("--source", default=OWNER, help=argparse.SUPPRESS)  # for the tests
    a = ap.parse_args()
    if a.do == "restore" and (not a.to or a.to.exists() and any(a.to.iterdir())):
        ap.error("restore needs an empty folder")
    if a.private and a.do == "update":
        print("This repository names people: the drive must be encrypted (BitLocker or VeraCrypt).")
        if input("Is it encrypted? Type yes: ").strip().lower() != "yes":
            return 1
    bad = 0
    for repo in PRIVATE if a.private else PUBLIC:
        bare, log, alerts = a.drive / f"{repo}.git", a.drive / f"fingerprints-{repo}.tsv", []
        print(f"{repo}: working, a few minutes for the large ones", flush=True)
        try:
            if a.do == "update":
                if not bare.exists():
                    a.drive.mkdir(parents=True, exist_ok=True)
                    git("init", "-q", "--bare", "-b", "main", bare)
                # no « + » and no --force: git itself refuses a main that lost or rewrote its history
                r = git("fetch", "-q", "--no-tags", a.source + repo, "refs/heads/main:refs/heads/main", cwd=bare, ok=(0, 1))
                if r.returncode:
                    alerts.append("main was REWRITTEN on GitHub. The drive keeps the earlier version. " + r.stderr.strip()[:200])
            now, more = compare(bare, log, learn=a.do == "update")
            alerts += more
            if a.do == "restore":
                out = a.to / repo
                git("clone", "-q", "-c", "core.longpaths=true", "-c", "core.autocrlf=false", bare, out)
                for path, h in now.items():
                    f = out / path
                    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
                        alerts.append(f"not restored as it was: {path}")
        except (RuntimeError, OSError) as e:
            print(f"  ALERT: {e}"); bad += 1; continue
        head = git("log", "-1", "--format=%h of %cs", "main", cwd=bare).stdout.strip()
        print(f"  {len(now)} files read, last change {head}" + ("" if alerts else ": everything matches"))
        for x in alerts[:20]:
            print(f"  ALERT: {x}")
        if len(alerts) > 20:
            print(f"  ... and {len(alerts) - 20} more")
        bad += bool(alerts)
    print("DONE. Now unplug the drive." if not bad else "STOP: read the ALERT lines before doing anything else.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
