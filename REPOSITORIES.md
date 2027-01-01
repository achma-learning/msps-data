# The four repositories

One map for every AI assistant and for the owner. It lives here only, and the `AGENTS.md` of each repository links to it: correct it here.

| Repository | Who can see it | What it is for | It never holds |
|---|---|---|---|
| [`msps-data`](https://github.com/achma-learning/msps-data) | public | The wiki of the Ministry of Health's documents, and the dated reminders of the whole project | lists of people, exam pages of the DRH |
| [`msps-waiting-room`](https://github.com/achma-learning/msps-waiting-room) | **private** | Files found by the wiki's Monday robot, kept until the owner ticks them | anything by hand: a robot fills it |
| [`drh.sante---userscript`](https://github.com/achma-learning/drh.sante---userscript) | public | The button for the Ministry's HR site: open contests, posts per year | documents of the archive, names |
| [`drh-sante-docs`](https://github.com/achma-learning/drh-sante-docs) | **private** | The archive of the HR site, read and checked | nothing leaves it except through its export tool |

## How they feed each other

```text
Ministry's sites ──► msps-data: weekly issue ──► the owner ticks ──► the wiki
                          └──► msps-waiting-room: the file, kept meanwhile

HR site ──► drh-sante-docs ──► export, without names ──► drh.sante---userscript
```

The two lines never mix: exams and contests stay out of the wiki.

**From private to public, one way only:** through the export tool (HR data), or after the owner has approved that document (waiting room). Never by copying a file.

## Which list lives where

« Is this document saved already? » has four answers, in three repositories. MSPS helper reads them and shows one color each.

| List | Repository | Where | Label in MSPS helper |
|---|---|---|---|
| Documents of the wiki | `msps-data` (public) | `data/documents.yml`, published as [`adresses.json`](https://achma-learning.github.io/msps-data/adresses.json) | wiki (green) |
| Left out on purpose | `msps-data` (public) | `data/sharepoint_skipped.txt`, in `adresses.json` too | écarté (grey) |
| Waiting for the owner's tick | `msps-data` (public) | the weekly issue, and `data/new-documents-waiting.jsonl` when it is full | en attente (yellow) |
| Copies of the waiting files | `msps-waiting-room` (**private**) | `files/` and `list.csv`: the same documents as the line above, so the script does not need it | none |
| Saved HR documents | `drh-sante-docs` (**private**) | `data/fichiers.csv` and `data/fichiers-lies.csv`, also in its release `listes-drh` | archive DRH (purple) |

## Where to start

1. Open the repository the task is about, its own folder, and read its `AGENTS.md`, then the files it names.
2. No task given? In `msps-data`: the oldest open issue `agent-task`. Elsewhere: *Now* in `TRAJECTORY.md`.
3. A task that touches two repositories: one branch and one pull request in each, and each names the other.

| You look for | Read |
|---|---|
| How a repository works, its traps, its present state | `CONTEXT.md` (`README.md` in the waiting room) |
| What is left to do | `TRAJECTORY.md` |
| What changed, and when | `CHANGELOG.md` |
| How to search for documents, and the dead ends | [`search.md`](./search.md) here, `METHODS.md` in `drh-sante-docs` |
| An error | [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md) here, `RESCUE.md` in the userscript |
| What only the owner can do | [`manual-assistance.txt`](./manual-assistance.txt) |
