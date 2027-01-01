#!/usr/bin/env python3
"""The weekly issue « Nouveaux documents du Ministère à ajouter au wiki »: the owner ticks, this script adds.

No AI anywhere. The owner's rule (2027-01-01): nothing enters the wiki without a tick, because a script cannot
see that a document names people, and this repository is public.

Run by .github/workflows/new-documents.yml, in this order:
  add    read the issue: download each ticked document, check it, add it to data/documents.yml + archive/;
         write each refused one (« ne pas garder ») in data/sharepoint_skipped.txt, so it never comes back
  list   write the new issue text (what the sites have and the wiki lacks, plus what still waits), the comment
         that notifies the owner, and one dated line in data/weekly-checks.tsv
  ticks  copy the ticks made in the issue while the job was running into the new text
  rehearse  (pull requests only) add one known document again for real, and check that it is the same

Each line of the issue carries its own record in an HTML comment, so a document waiting for a tick is kept
even in a week when its site does not answer. Those the issue has no room for wait in
data/new-documents-waiting.jsonl, so nothing is lost if the owner ticks nothing for months.

Checks before a file is added: its site is one we crawl (relevant-website.txt); the address is not in the
catalogue; it is a real file of the announced kind, not an error page; a PDF opens; its sha256 is not that of a
file we hold (then only the address is added, as a mirror). Not checked: names of people, scope, a second
edition of the same text. That is what the tick is for.
"""
import argparse, csv, datetime, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
import yaml

import archive_files as af
import make_catalogue as mc
import urlkey
from urlkey import catalogue_keys, key, skipped_keys

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "weekly-checks.tsv"
FIELDS = ["date", "pages_read", "no_answer", "new", "added", "refused", "failed", "waiting", "repo_gb", "archive_org", "alerts"]
EXTS = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "png", "jpg", "jpeg", "rtf"}
KEEP = ("title", "url", "year", "source", "source_page", "legal", "publisher", "snapshot")
ITEM = re.compile(r"^- \[([ xX])\] .*<!--(\{.*\})-->\s*$")
REFUSE = re.compile(r"^\s+- \[([ xX])\] ne pas garder\s*$")
WAITING = ROOT / "data" / "new-documents-waiting.jsonl"
MAX_ITEMS = 80
MAX_BYTES = 55_000        # of the list; GitHub refuses an issue text over 65,536 characters
WARN_GB, STOP_GB = 4.2, 4.5  # GitHub: « less than 5 GB is strongly recommended »; owner's threshold: 4.5 (T020)
SILENT_WEEKS = 4
LIBRARY = "Bibliothèque SharePoint sante.gov.ma (API)"


# ---------- the issue text ----------

def parse(body):
    """Records of the issue, each with `tick` and `refuse`."""
    out = []
    for line in (body or "").replace("\r", "").split("\n"):
        m = ITEM.match(line)
        if m:
            try:
                rec = json.loads(m.group(2))
            except ValueError:
                continue
            if rec.get("url") and rec.get("title"):
                out.append(dict(rec, tick=m.group(1) != " ", refuse=False))
            continue
        m = REFUSE.match(line)
        if m and out:
            out[-1]["refuse"] = m.group(1) != " "
    return out


def render_item(r):
    rec = {k: r[k] for k in KEEP if r.get(k)}
    hidden = json.dumps(rec, ensure_ascii=False).replace(">", "\\u003e").replace("<", "\\u003c").replace("@", "\\u0040")
    title = re.sub(r"([\[\]<])", r"\\\1", r["title"]).replace("@", "＠")  # no GitHub notification by accident
    url = r["url"].replace(" ", "%20").replace("<", "%3C").replace(">", "%3E")
    year = f" ({r['year']})" if r.get("year") else ""
    box = lambda on: "x" if on else " "
    return [f"- [{box(r.get('tick'))}] [{title}](<{url}>){year} <!--{hidden}-->",
            f"  - [{box(r.get('refuse'))}] ne pas garder"]


def room(items):
    """How many of the first items fit in the issue."""
    size = 0
    for n, r in enumerate(items[:MAX_ITEMS]):
        size += len("\n".join(render_item(r)).encode()) + 1
        if size > MAX_BYTES:
            return n
    return min(len(items), MAX_ITEMS)


def read_waiting():
    return [json.loads(x) for x in WAITING.read_text(encoding="utf-8").splitlines() if x] if WAITING.exists() else []


def render(items, failed, notes=(), alerts=()):
    out = []
    if alerts:
        out += ["> [!WARNING]"] + [f"> - {a}" for a in alerts] + [""]
    out += [f"**{len(items)} document(s) absent(s) du wiki.**", "",
            "Cochez ceux à garder : le robot les télécharge, les vérifie et les ajoute le lundi suivant (ou tout de suite : "
            "Actions → « New documents on the ministry's sites » → Run workflow). « Ne pas garder » les écarte pour toujours.",
            "**Ouvrez chaque document avant de cocher : ce dépôt est public, aucune liste de personnes ne doit y entrer.**"]
    shown = items[:room(items)]
    for src in dict.fromkeys(r["source"] for r in shown):
        out += ["", f"### {src}", ""]
        for r in (r for r in shown if r["source"] == src):
            out += render_item(r)
    if len(items) > len(shown):
        out += ["", f"… et {len(items) - len(shown)} autres, affichés quand ceux-ci seront traités."]
    if notes:
        out += ["", "### Dernier passage", ""] + [f"- {n}" for n in notes]
    if failed:
        out += ["", "### Sans réponse, à revoir la semaine prochaine", ""] + [f"- {f}" for f in failed]
    return "\n".join(out) + "\n"


def merge(old, found, known):
    """What still waits (ticks kept), then what was just found; never what the wiki has or left out."""
    out, seen = [], set(known)
    for r in old + found:
        if key(r["url"]) not in seen:
            seen.add(key(r["url"])); out.append(r)
    return out


def carry_ticks(new_body, fresh_body):
    """Ticks made in the issue while the job ran."""
    fresh = {key(r["url"]): r for r in parse(fresh_body)}
    lines, current = [], None
    for line in new_body.split("\n"):
        m = ITEM.match(line)
        if m:
            current = fresh.get(key(json.loads(m.group(2))["url"]))
            if current and current["tick"]:
                line = "- [x]" + line[5:]
        elif REFUSE.match(line) and current and current["refuse"]:
            line = line.replace("[ ]", "[x]", 1)
        lines.append(line)
    return "\n".join(lines)


# ---------- adding ----------

def host(url):
    return urlsplit(url or "").netloc.lower().removeprefix("auth-").removeprefix("www.")


def crawled_hosts():
    from crawl_sources import parse_sites
    return {host(s["url"]) for s in parse_sites() if s.get("crawl") == "yes"}


def check_file(path):
    """Number of pages of a PDF (None for another kind of file); raises if the file is not a real document."""
    head = path.read_bytes()[:512].lstrip().lower()
    if head.startswith((b"<!doctype", b"<html", b"<?xml", b"<head")):
        raise RuntimeError("page web reçue à la place du fichier")
    if path.suffix[1:].lower() not in EXTS:
        raise RuntimeError(f"type de fichier inattendu ({path.suffix or 'sans extension'})")
    if path.stat().st_size < 1000:
        raise RuntimeError("fichier presque vide")
    if path.suffix.lower() != ".pdf":
        return None
    import pymupdf
    with pymupdf.open(path) as doc:
        if doc.needs_pass or not doc.page_count:
            raise RuntimeError("PDF illisible ou protégé par un mot de passe")
        doc[doc.page_count - 1].get_text()  # the last page is missing from a download cut short
        return doc.page_count


def snapshot(d, docs):
    """PDF capture of a web page, by snapshot_pages.py (it works on the catalogue file)."""
    save(docs + [d])
    subprocess.run([sys.executable, str(ROOT / "scripts" / "snapshot_pages.py"), "--only", d["id"]], check=True)
    got = next(x for x in load() if x["id"] == d["id"])
    if not got.get("file"):
        raise RuntimeError(got.get("archive_error") or "capture impossible")
    import pymupdf
    with pymupdf.open(ROOT / got["file"]) as doc:
        text = "".join(p.get_text() for p in doc)
    if len(text.strip()) < 200 or re.search(r"One moment, please|Just a moment", text):
        (ROOT / got["file"]).unlink()
        raise RuntimeError("la page demande une vérification anti-robot")
    return {k: got[k] for k in ("file", "size", "sha256", "archived")}


def load():
    return yaml.safe_load(mc.CAT.read_text(encoding="utf-8"))["documents"]


def save(docs):
    mc.CAT.write_text(yaml.safe_dump({"documents": docs}, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")


def add_one(rec, docs, hosts):
    """Add one ticked record to `docs`. Returns (status, sentence for the issue)."""
    known = catalogue_keys(docs)
    if key(rec["url"]) in known:
        return "known", f"déjà dans le wiki : {rec['title']}"
    if urlsplit(rec["url"]).scheme not in ("http", "https") or host(rec["url"]) not in hosts:
        raise RuntimeError("adresse hors des sites suivis")
    d = mc.entry(rec, {x["id"] for x in docs})
    fields = snapshot(d, docs) if rec.get("snapshot") else af.archive_one(d, False)
    path = ROOT / fields["file"]
    try:
        pages = check_file(path)
        twin = next((x for x in docs if fields["sha256"] in (x.get("sha256"), x.get("original_sha256"))), None)
        if twin:
            path.unlink()
            twin = next((x for x in docs if x["id"] == twin.get("duplicate_of")), twin)
            twin["mirrors"] = (twin.get("mirrors") or []) + [{"url": rec["url"], "label": "Autre copie MSPS"}]
            return "twin", f"même fichier que « {twin['title']} » : adresse ajoutée à sa page"
        d.update(fields)
        if pages:
            d["pages"] = pages
        from detect_lang import detect
        d["lang"] = detect(d)[1]
    except Exception:
        path.unlink(missing_ok=True)
        raise
    docs.append(d)
    return "added", f"ajouté : {d['title']} ({d['file']})"


def cmd_add(a):
    items = parse(Path(a.body).read_text(encoding="utf-8"))
    res = {"added": [], "refused": [], "failed": [], "notes": []}
    wanted = [r for r in items if r["tick"] and not r["refuse"]]
    for r in items:
        if r["tick"] and r["refuse"]:
            res["notes"].append(f"{r['title']} : deux cases cochées, rien n'a été fait. Laissez-en une seule.")
    for r in (r for r in items if r["refuse"] and not r["tick"]):
        with urlkey.SKIPPED.open("a", encoding="utf-8") as f:
            f.write(f"{r['url']} | écarté par le propriétaire dans l'issue hebdomadaire, {datetime.date.today()}\n")
        res["refused"].append(r["title"])
    docs, hosts = load(), crawled_hosts()
    if wanted and a.repo_gb >= STOP_GB:
        res["failed"] = [r["title"] for r in wanted]
        res["notes"].append(f"Rien n'a été ajouté : le dépôt a atteint {a.repo_gb:.1f} Go (tâche T020 de TRAJECTORY.md).")
        wanted = []
    changed = False
    for r in wanted:
        try:
            status, note = add_one(r, docs, hosts)
            changed |= status in ("added", "twin")
            if status == "added":
                res["added"].append(r["title"])
        except Exception as e:  # its tick stays in the issue: tried again at the next run
            res["failed"].append(r["title"]); note = f"échec, nouvel essai au prochain passage : {r['title']} ({str(e)[:150]})"
        res["notes"].append(note); print(note, flush=True)
    if wanted:
        save(docs) if changed else subprocess.run(["git", "checkout", "-q", "--", "data/documents.yml"], cwd=ROOT)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")


def cmd_rehearse(a):
    """On a pull request: forget the newest ministry PDF, add it back from the ministry's site, compare. Keeps nothing."""
    docs = load()
    d = [x for x in docs if x.get("file", "").endswith(".pdf") and host(x["url"]) == "sante.gov.ma"
         and x.get("sha256") == x.get("original_sha256") and not x.get("superseded_by")][-1]
    docs.remove(d)
    print(add_one({k: d[k] for k in KEEP if d.get(k)}, docs, crawled_hosts()))
    (ROOT / docs[-1]["file"]).unlink()
    if docs[-1]["sha256"] != d["sha256"]:
        sys.exit("the file added is not the one the wiki holds")
    print(f"same bytes as our copy, {docs[-1].get('pages')} pages, language {docs[-1]['lang']}")


# ---------- the weekly list ----------

def library_records(path):
    """sharepoint_list.py's candidates as issue records."""
    from crawl_sources import year_of
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        x = json.loads(line)
        title = (x.get("sp_title") or "").strip() or x["ref"].rsplit("/", 1)[-1].rsplit(".", 1)[0]
        out.append({"title": title, "url": x["url"], "year": year_of(x["url"], title), "source": LIBRARY,
                    "source_page": "https://www.sante.gov.ma" + x["library"]})
    return out


def read_log():
    if not LOG.exists():
        return []
    with LOG.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def alerts_for(pages, no_answer, repo_gb, rows, ia):
    """(sentences, must the job turn red)"""
    out, red = [], False
    if not pages:
        out.append("Aucun site n'a répondu : la recherche de cette semaine n'a rien vérifié."); red = True
    for s in no_answer:
        past = rows[-(SILENT_WEEKS - 1):]
        if len(past) == SILENT_WEEKS - 1 and all(s in r["no_answer"].split("; ") for r in past):
            out.append(f"{s} : pas de réponse depuis {SILENT_WEEKS} passages.")
    if repo_gb >= STOP_GB:
        out.append("Le dépôt a atteint 4,5 Go : plus aucun fichier n'est ajouté avant la tâche T020 (fichiers hors du dépôt)."); red = True
    elif repo_gb >= WARN_GB:
        out.append("Le dépôt dépasse 4,2 Go : il est temps de préparer la tâche T020 (nouveaux fichiers hors du dépôt, à 4,5 Go).")
    if ia.get("result") == "refused":
        out.append(f"L'Internet Archive refuse nos envois depuis le {ia['since']}.")
    return out, red


def cmd_list(a):
    import ia_upload
    crawl = json.loads(Path(a.crawl).read_text(encoding="utf-8"))
    res = json.loads(Path(a.result).read_text(encoding="utf-8"))
    docs = load()
    known = set(catalogue_keys(docs)) | skipped_keys()
    old = merge(parse(Path(a.body).read_text(encoding="utf-8")) + read_waiting(), [], known)
    found = crawl["new"] + (library_records(a.library) if a.library and Path(a.library).exists() else [])
    items = merge(old, found, known)
    new = len(items) - len(old)
    rows = read_log()
    names = [f["name"] for f in crawl["failed"]]
    alerts, red = alerts_for(crawl["pages"], names, a.repo_gb, rows, ia_upload.load_status())
    on_ia = len(ia_upload.load_state())
    with_file = sum(1 for d in docs if d.get("file") and not d.get("duplicate_of"))
    row = dict(zip(FIELDS, [datetime.date.today().isoformat(), crawl["pages"], "; ".join(names), new, len(res["added"]),
                            len(res["refused"]), len(res["failed"]), len(items), f"{a.repo_gb:.2f}", f"{on_ia}/{with_file}",
                            " ".join(alerts)]))
    with LOG.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows + [row])
    WAITING.write_text("".join(json.dumps({k: r[k] for k in KEEP if r.get(k)}, ensure_ascii=False) + "\n"
                               for r in items[room(items):]), encoding="utf-8")
    failed = [f"{f['name']} ({f['missed']} page(s))" for f in crawl["failed"]]
    Path(a.out).write_text(render(items, failed, res["notes"], alerts), encoding="utf-8")
    # A comment notifies the owner; an edit of the issue does not. So: only when there is something to know.
    say = []
    if new:
        say.append(f"{new} nouveau(x) document(s) à cocher ou à écarter, en haut de cette page.")
    say += res["notes"]
    if alerts and (not rows or rows[-1]["alerts"] != row["alerts"]):
        say += [f"⚠️ {x}" for x in alerts]
    Path(a.comment).write_text("\n".join(f"- {s}" for s in say) + "\n" if say else "", encoding="utf-8")
    print(f"{new} new, {len(items)} waiting, {len(res['added'])} added; {crawl['pages']} pages read; repository {a.repo_gb:.2f} GB"
          + (f"; no answer: {'; '.join(names)}" if names else ""))
    for x in alerts:
        print(f"::{'error' if red else 'warning'}::{x}")
    Path(a.out + ".red").write_text("1" if red else "0")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.set_defaults(f=cmd_add)
    p.add_argument("--body", required=True); p.add_argument("--out", required=True); p.add_argument("--repo-gb", type=float, default=0)
    p = sub.add_parser("list"); p.set_defaults(f=cmd_list)
    for o in ("--body", "--crawl", "--result", "--out", "--comment"):
        p.add_argument(o, required=True)
    p.add_argument("--library"); p.add_argument("--repo-gb", type=float, default=0)
    sub.add_parser("rehearse").set_defaults(f=cmd_rehearse)
    p = sub.add_parser("ticks")
    p.add_argument("--fresh", required=True); p.add_argument("--body", required=True)
    p.set_defaults(f=lambda a: Path(a.body).write_text(carry_ticks(Path(a.body).read_text(encoding="utf-8"),
                                                                   Path(a.fresh).read_text(encoding="utf-8")), encoding="utf-8"))
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
