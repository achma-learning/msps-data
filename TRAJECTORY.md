# TRAJECTORY
_Last synced: 2026-12-19 @ 3a90d82 (+ originals on the Internet Archive, one item per document; Wayback captures) · built from: my requests (chat) + README + GitHub issues · GitHub issues: 1 open (#15), 0 closed_

## 🎯 Final Goal
A MkDocs-style wiki where I "gather and organise all MSPS files I found" — goal: **save all MSPS guides and guidelines** (French mainly, also Arabic, rarely English; MSPS-only; legal texts included; posters, images and web pages too): every MSPS guide and PDF in one place, with the option to categorise them, a search page and an option to download. **We must keep a backup in the GitHub repo, so we have the data even if MSPS deletes a file.** Each page links to our GitHub copy and keeps a button for the MSPS online version. Files organised into folders/sub-folders with a clean root, links fixed (no `auth-`), PDFs given bookmarks when they lack them.

**Done when:**
- [ ] Every document from the sites in `relevant-website.txt` (sante.gov.ma Publications + Réglementation, CAPM, Sehati) is in `data/documents.yml` with a working (non-`auth-`) link
- [x] Each document is browsable by theme, type and release year (tags 2024, 2025…), and findable by search
- [x] Every document has a backup in `archive/<theme>/` and a page with "Copie GitHub" + "Version en ligne MSPS" buttons (1002/1002; the 2010 national health accounts were recovered from the Wayback Machine)
- [ ] The site is live on GitHub Pages and rebuilds on push
- [ ] Repo root holds only config + docs files (no loose PDFs)

## ✅ To Do

### Now
- [ ] **T041** — Originals of the 224 modified backups: `ia-originals.yml` re-downloads them and stores them on the Internet Archive (not git). Test 2026-12-19: 213 recoverable (115 checksum, 98 page count); the 11 others are TODO lines in `manual-assistance.txt` (7 uploaded by the owner: send the files again if you still have them) · `(chat, to-do.md §1)`
- [ ] **T046** — Owner: choose the archive.org account (its email is shown on every item; a separate project account keeps yours private), then Actions → "Internet Archive: originals and Wayback captures" → Run workflow with limit 5, check one item, Run with 0 (then it runs daily) · `(chat, manual-assistance.txt)`
- [ ] **T042** — Owner: Actions → "Snapshot to the Internet Archive" → Run workflow (secrets `IA_ACCESS_KEY` / `IA_SECRET_KEY` added 2026-12-19); note the archive.org address in `manual-assistance.txt` · `(chat, CONTEXT §5)`
- [ ] **T045** — Owner: Actions → "Build the backup and interactive bundles" → Run workflow (first release of `compact-<theme>.zip` + `interactive-<theme>.zip`); then add a button to the release on each document page · `(chat, to-do.md §1)`
- [ ] **T010** — Merge PR https://github.com/achma-learning/msps-data/pull/2 (PR #1 merged only the first commit) — "Copie GitHub" buttons point at `main` and 404 until then · `(chat, CONTEXT §7)`
- [ ] **T030** — Run `scripts/wayback_harvest.py` where web.archive.org is reachable (own computer, or a GitHub Actions workflow — needs the owner's OK), review `data/wayback_candidates.jsonl`, import + archive · `(chat)`
- [ ] **T011** — Review auto-guessed `theme` / `type` and agent-written titles in `data/documents.yml` (agent flagged 8 reconstructed titles) — guesses, some will be off · `(CONTEXT §6)`

### Next
- [ ] **T018** — *Comptes nationaux de la santé 2010*: `archive_files.py --retry-failed` now falls back to its Wayback copy — run it where web.archive.org is reachable (or download by hand) · `(archive run)`
- [ ] **T013b** — drh.sante.gov.ma (DRH circulars): unreachable from the sandbox — try from another network · `(chat, agents)`
- [ ] **T019** — Identify `/Documents/GuideFinal.pdf` (unknown document left out by the agents) · `(agents)`
- [ ] **T024** — Review auto-guessed types of the 253 legal texts (many "Texte juridique") · `(crawl)`
- [ ] **T025** — Re-crawl `relevant-website.txt` sources on 2027-06-13 (6-month rule) or when asked: `python3 scripts/crawl_sources.py` · `(chat)`
- [ ] **T014** — Link checker in CI: flag official URLs that die (the backup keeps the page useful) · `(chat)`
- [ ] **T015** — Bookmarks for the PDFs without (mostly scanned legal texts and CAPM issues) a readable table of contents (fonts-based headings, or OCR for scans), written into the interactive copy, never into `archive/` · `(README, to-do.md §2)`

### Later
- [ ] **T020** — Let new documents live on the Internet Archive only (no file in `archive/`; buttons point to the item) · start when: the repo nears 4.5 GB (2.3 GB on 2026-12-19) · decided 2026-12-19: plain git until then, never Git LFS · `(chat, GitHub limits)`
- [ ] **T038** — RAG search over the database (ask a question → passage + document), Fandom-style wiki for the GP stays the core · start when: the owner says so (not now) · `(chat, #15)`
- [ ] **T017** — Migrate from Material for MkDocs to Zensical · start when: before 2027-05-05 EOL · `(build warning)`

## ✔️ Done (latest 10)
- [x] **T047** — Second home for the originals: `ia_upload.py` (one archive.org item per document, `msps-maroc-<id>`; originals of the 224 modified backups re-downloaded and checked), `wayback_save.py` (a Wayback capture of each official address, as proof of publication), daily workflow `ia-originals.yml`, buttons "Original sur l'Internet Archive" and "Capture Wayback Machine" + export fields · `(chat)`
- [x] **T043** — Three versions, owner's rule: original in `archive/` for printing; compressed copy for a local backup (`make_compact.py`: lossless, or 200 dpi when ≥ 15 % smaller and readable); interactive copy for browsing and RAG (`enhance_pdf.py`: bookmarks from the table of contents / legal / font headings, « Accueil » button on every page, OCR of scans). Both derived copies built by `bundles.yml` into a GitHub Release, never into git · `(chat, to-do.md §1)`
- [x] **T039** — Second SharePoint pass over all **226 sub-sites** (found with `GetSubwebsFilteredForCurrentUser`): 1,232 unknown files → **118 new documents stored untouched** (111 legal texts incl. 48 Arabic versions; arrêté 2519-05; pharmacovigilance form), 222 extra `mirrors`, 807 skipped with reasons. Hub page **"Le centre de santé en pratique"** built from the lessons of the owner's internship report (report not stored, no names) · `(chat)`
- [x] **T040** — Long-term free backup: all files stay in the repo (none over 90 MB); `ia-snapshot.yml` zips the repo to archive.org every 3 months + asks the Wayback Machine to save the main pages; owner's rule "keep the original" written into CONTEXT, scripts (`--compress` opt-in, `add_bookmarks.py` refuses to write into `archive/`) and [`to-do.md`](to-do.md) · `(chat)`
- [x] **T037** — Whole sante.gov.ma file store read through the anonymous SharePoint REST API (`scripts/sharepoint_list.py`): 6,809 files → 572 new documents (107 legal texts, PNLAT registers, PCIME modules, Bulletin épidémiologique 1990–2003, 2023 rabies-centre lists, 2025 vaccination-centre lists…) + 153 extra addresses as `mirrors`; 1,150 reviewed files left out in `data/sharepoint_skipped.txt`; [`search.md`](search.md) documents every search method · `(chat)`
- [x] **T036** — **Guides2print** label (`guides2print: true`): 76 guides for the GP in a centre de santé, own page with page counts; new search: 4 new documents (TB algorithms final 2020, PNPCC 2010-2019 summary, 2 circulars), 2 extra official addresses · `(chat)`
- [x] **T035** — Machine-readable catalogue (`documents.json`, `documents.csv`, `llms.txt`, page Données); HCP population data (RGPH 2024 legal population PDF + Excel, national report 2026); Carte Sanitaire link · `(chat)`
- [x] **T034** — Label **Affiche** (`affiche: true`, documents made to be printed): 65 tagged, printer icon in lists, page "Affiches à imprimer"; 12 regional rabies-centre lists added from the Centres-Antirabique image map; 2016 vaccination manual de-duplicated · `(chat)`
- [x] **T033** — No duplicate files + keep all versions: `superseded_by` / `duplicate_of`, 10 duplicates merged, 9 old versions labelled with a link to the newest · `(chat)`
- [x] **T031** — Posters + web content: 20 CAPM alerts and 249 Sehati articles saved as PDF (`snapshot_pages.py`), CAPM vigilance forms/bulletins/fiches (23), alert posters (2) · `(chat)`

## ❌ Won't Do
- **T029** — Non-MSPS documents (OMS, HAS, CDC, RecoMédicales…) — why not: owner chose MSPS-only (2026-12-13) · `(chat)`
- **T023** — Import SMALMI 2025 congress poster, CDC saved web page, `.txt`/`.avif` leftovers from the zip — why not: not documents (listed in the import manifest as `skip`) · `(chat)`

## ❓ Questions for me
- Arabic versions of legal texts are titled with the official Arabic title + a French gloss (e.g. `مرسوم رقم 2.05.735 … (Décret n° 2-05-735 … — version arabe)`). Good, or would you rather have French-first titles?
- Guides2print: the selection (84) was made by Claude from titles and content — anything to add or remove? Should the regional rabies-centre lists be in it too (only the national map is)?
- Sehati also has the same articles in Arabic (`/ar/article/…`). Save those too, or is the French version enough?
- OK to add a GitHub Actions workflow that runs the Wayback harvest on GitHub's servers and commits the results to a branch?
