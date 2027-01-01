#!/usr/bin/env python3
"""Dated reminders, without AI: one file in .github/reminders/ = one GitHub issue when its day comes.

Each file starts with  title:, due: (MM-DD = every year, YYYY-MM-DD = once) and who: (agent or owner),
between two --- lines; the rest is the text of the issue. The label is agent-task or owner-task.
Run every week by .github/workflows/reminders.yml. A week missed is caught up for 60 days, and an issue that
was already opened for that year, even closed since, is never opened twice.

  python3 scripts/reminders.py            what is due today (changes nothing)
  python3 scripts/reminders.py --open     open the issues (needs gh and GH_REPO)
"""
import argparse, datetime, json, os, re, subprocess
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / ".github" / "reminders"
CATCH_UP = 60  # days


def read(path):
    head, body = re.fullmatch(r"---\n(.*?)\n---\n+(.*)", path.read_text(encoding="utf-8"), re.S).groups()
    r = dict(re.split(r":\s*", line, maxsplit=1) for line in head.splitlines())
    if set(r) != {"title", "due", "who"} or r["who"] not in ("agent", "owner"):
        raise ValueError(f"{path.name}: needs title, due and who (agent or owner)")
    return dict(r, body=body)


def last_due(due, today):
    """The last time this date came, or None if it never did."""
    if len(due) == 10:
        day = datetime.date.fromisoformat(due)
        return day if day <= today else None
    month, day = map(int, due.split("-"))
    this = datetime.date(today.year, month, day)
    return this if this <= today else datetime.date(today.year - 1, month, day)


def to_open(reminders, titles, today):
    out = []
    for r in reminders:
        day = last_due(r["due"], today)
        if day and (today - day).days <= CATCH_UP:
            title = f"{r['title']} ({day.year})"
            if title not in titles:
                out.append(dict(r, title=title))
    return out


def gh(*args, **kw):
    return subprocess.run(["gh", *args], check=True, text=True, capture_output=True, **kw).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--open", action="store_true")
    a = ap.parse_args()
    titles = set()
    if a.open:
        repo = os.environ["GH_REPO"]
        pages = gh("api", "--paginate", f"repos/{repo}/issues?state=all&creator=github-actions%5Bbot%5D&per_page=100",
                   "--jq", ".[].title | @json")
        titles = {json.loads(x) for x in pages.splitlines()}
    for r in to_open([read(p) for p in sorted(FOLDER.glob("*.md"))], titles, datetime.date.today()):
        print(f"{r['who']}: {r['title']}")
        if a.open:
            label = f"{r['who']}-task"
            gh("label", "create", label, "--force", "--color", "1D76DB" if r["who"] == "agent" else "D93F0B", "--description",
               "An AI assistant can do it alone" if r["who"] == "agent" else "Needs the owner")
            # assigned to the owner, so that GitHub notifies them
            print(gh("issue", "create", "--title", r["title"], "--label", label, "--assignee", repo.split("/")[0],
                     "--body-file", "-", input=r["body"]).strip())


if __name__ == "__main__":
    main()
