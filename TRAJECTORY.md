# TRAJECTORY
_Last synced: 2026-12-22 @ 9fde9ff (+ archive run status, throttling safeguards, bundle links, snapshot) · built from: owner requests + README + GitHub issues · GitHub issues: 1 open (#15), 1 closed (#20)_

## 🎯 Final Goal
A Fandom-style wiki for the **general practitioner in a centre de santé**: gather and organise MSPS guides, protocols, legal texts, posters, images and web pages (French mainly, also Arabic, rarely English), with searchable, cross-linked pages and downloads. Keep the originals in GitHub and an independent archive.org copy; each page links to the GitHub backup, official MSPS source and available archive copies. Derived compressed and interactive versions live in release assets, not git.

**Done when:**
- [ ] Every document from the sites in `relevant-website.txt` (sante.gov.ma Publications + Réglementation, CAPM, Sehati) is in `data/documents.yml` with a working (non-`auth-`) link
- [x] Each document is browsable by theme, type and release year (tags 2024, 2025…), and findable by search
- [x] Every document has a backup in `archive/<theme>/` and a page with the GitHub and official MSPS buttons (1696/1696)
- [ ] The site is live on GitHub Pages and rebuilds on push
- [ ] Repo root holds only config + docs files (no loose PDFs)

## ✅ To Do

### Now
- [ ] **T041** — Finish the 224 originals on archive.org (not git). 213/224 are recoverable; 192/1,696 uploads are recorded. The Dec. 22 run added 82, then hit spam/rate-limit rejection; the workflow now pauses and records failures. Contact archive.org support before clearing the pause marker. The 11 not found remain in `manual-assistance.txt` · `(chat, to-do.md §1)`
- [ ] **T030** — Run `scripts/wayback_harvest.py` where web.archive.org is reachable (own computer, or a GitHub Actions workflow — needs the owner's OK), review `data/wayback_candidates.jsonl`, import + archive · `(chat)`
- [ ] **T011** — Review auto-guessed `theme` / `type` and agent-written titles in `data/documents.yml` (agent flagged 8 reconstructed titles) — guesses, some will be off · `(CONTEXT §6)`

### Next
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
- [x] **T048** — Hardened archive workflows: upload cap and pacing; persistent archive.org account pause; sanitized failures; delayed transient and suppressed permanent-PDF retries; Wayback `blocked-user` pause with CDX checks continuing. Added compact/interactive release links to document pages and exports · `(Actions logs, 2026-12-22)`
- [x] **T046** — Internet Archive workflow has run; 192/1,696 originals uploaded so far. Account support is now needed before uploads resume · `(Actions, manual-assistance.txt)`
- [x] **T045** — Built [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1); document pages now link to the theme's compact and interactive ZIPs · `(Actions, hooks/generate_pages.py)`
- [x] **T042** — Uploaded the full repo snapshot to [archive.org](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20); issue #20 tracks this completed snapshot · `(Actions, manual-assistance.txt)`
- [x] **T010** — Merged PR #2; backup links point to `main` · `(GitHub)`
- [x] **T018** — Recovered *Comptes nationaux de la santé 2010* from its Wayback copy · `(data/documents.yml, archive/)`
- [x] **T047** — Second home for the originals: `ia_upload.py` (one archive.org item per document), `wayback_save.py` (capture of each official address), daily workflow, original/Wayback buttons and export fields · `(chat)`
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
