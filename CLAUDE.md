# CLAUDE.md

Read [`CONTEXT.md`](CONTEXT.md) first: it is this project's memory (what the wiki is, its rules, how to build and test, what is left).

## Working rule (owner, 2026-12-24)

The owner often sends many requests and files in a row, sometimes while you are still working.

- Add **every** request to a to-do list (the session's task list) as soon as it arrives. A request that arrives mid-task joins the list; it is not dropped.
- Do the tasks **in order**, and update the list after each step, so nothing is missed.
- At the end, say which tasks are done, which were skipped (and why), and which are left.
- Independent tasks may run in parallel agents.

## « topgrade » (owner's word, 2026-12-25)

When the owner says « topgrade », and at the end of every batch, update together every file that tells the project's past, present and future and its way of working: `CONTEXT.md`, `CHANGELOG.md` (one entry per change), `README.md` (*What's new*: the latest change only), `TRAJECTORY.md` (at most 3 tasks in *Now*; move the « you are here » when a milestone is reached; older finished tasks go to the end of `CHANGELOG.md`, never deleted), `TROUBLESHOOTING.md`, this file, `search.md`, `manual-assistance.txt` (open tasks on top, most useful first; finished lines move under « DONE », by date, newest first, never deleted), `to-do.md`, `relevant-website.txt`, `docs/contribuer.md`, and any page of that kind added later. Counts must match `data/documents.yml`.

## When something fails

Search the exact error text in [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) before trying anything. A new error, once solved or understood, gets its entry there.

## Paused by the owner (2026-12-25)

Legal AI (issue #33, T066), Adala Search, the MkDocs move (issue #31, T017): do not work on them until the owner says so.

## Before a new search

Read « Research guide » and « Limits and open problems at a glance » at the top of [`search.md`](search.md): what worked, what refuses us and why, what is still open. Add what you learn there, dead ends included.

Choose the words with `python3 scripts/search_words.py <theme or topic>`: always French **and** Arabic, a family of words (santé, sanitaire, médical, professionnels de santé…), never one word. New useful words go into `data/search-words.yml`, not into a script.

## Rules that are easy to break

- Keep originals byte for byte in `archive/`: never compress them or write bookmarks into them.
- A poster, form or table found inside a guide is an extract (`data/extraits.yml`, `scripts/make_extraits.py`): the original page, never redrawn or retyped; check every sheet by eye.
- Scope is MSPS only (see `CONTEXT.md` §1, which lists the exceptions the owner made: HCP, SOMIPEV, health data on data.gov.ma). No duplicates: a second address goes in `mirrors`.
- DRH exam pages (EAP, concours, mutations, emplois supérieurs: exam circulars, forms, results) never come into this wiki: the owner keeps them in a separate repo, [`drh.sante---userscript`](https://github.com/achma-learning/drh.sante---userscript) (owner, 2026-12-26).
- The PC session's inbox PRs (`inbox/…`, e.g. #39, #43, #48) are never merged: check each file against `manifest.json`, read it (OCR for scans), then move the useful ones into `archive/` in your own PR. A backup fetched from the Wayback Machine gets `from_wayback: <capture address>`.
- Never write personal data (the owner's email, names from document metadata or from the owner's folders) into files, commits or requests. Leave out documents that list people by name (nominations, delegations of signature, exam results, staff lists); a signatory is not written down either.
- MSPS helper: raise `@version` in `docs/assets/msps-helper.user.js` at each change; `msps-helper-release.yml` then publishes the release `msps-helper-v<version>`. Any release that is not the bundles must be made with `--latest=false`: every document page links to `/releases/latest` for its zips.
- Site search: its settings in `mkdocs.yml` work together (`CONTEXT.md` §6); after a change, try searches of several words as well.
- Before committing: `NO_MKDOCS_2_WARNING=1 python3 -m mkdocs build --strict` and `python3 -m unittest discover -s tests`. `checks.yml` runs both again on every pull request.
