# TRAJECTORY
_Last synced: 2026-12-23 @ 86e2c01 (+ adaptive archive.org pacing, second daily run) · built from: my requests (chat) + README + GitHub issues + Actions logs · GitHub issues: 1 open (#15), 1 closed (#20)_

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
- [ ] **T057** — Carte Sanitaire: done from here on 24 Dec. — 12 Ministry spreadsheets from data.gov.ma (ESSP, hospitals, private sector, 2011-2025) and 7 old fiches from Common Crawl (`scripts/commoncrawl.py`). Left for the owner's PC session (`manual-assistance.txt`): the 2025 national, regional and provincial fiches, the 11 dashboard pages, the `ws/*.ashx` JSON · `(chat, PC session)`
- [ ] **T058** — Owner's « OneDrive edu » folder: official documents not yet in the catalogue (sha256 check), requested from the owner's PC session on 2026-12-24 → `import_local.py` · `(chat, PC session)`
- [ ] **T041** — Every original on the Internet Archive: 270 items on 23 Dec. 2026, ≈ 1,430 to go; two runs a day at the pace archive.org's anti-spam check allows (found by the uploader itself) ≈ one to two weeks, nothing to press. Check the summary lines (gap, blocks) and tune the defaults. Originals of the 224 modified backups first: 215 found again, 9 still missing (`manual-assistance.txt`) · `(chat, Actions logs)`
- [ ] **T049** — Owner: write to info@archive.org (draft in `manual-assistance.txt`) so the account is trusted (faster uploads) and Save Page Now unblocked (519 addresses wait for a capture); move the account to a lasting nameless e-mail · `(Actions logs)`
- [ ] **T030** — Run `scripts/wayback_harvest.py` where web.archive.org is reachable (own computer, or a GitHub Actions workflow — needs the owner's OK), review `data/wayback_candidates.jsonl`, import + archive · `(chat)`
- [ ] **T011** — Review auto-guessed `theme` / `type` and agent-written titles in `data/documents.yml` (agent flagged 8 reconstructed titles) — guesses, some will be off · `(CONTEXT §6)`

### Next
- [ ] **T052** — The rest of the RBPM/ALD series (MSPS + ANAM, arrêté 2518-05): we hold ALD 6, 9, 14, 39 ×2, nephrotic syndrome, glomerulonephritis. Look for the others on WHO's NCD base, the ANAM site and archive, Wayback (`search.md` §8) · `(search loop)`
- [ ] **T053** — Gap topics with 0–1 documents (`python3 scripts/coverage.py`: anaemia, COPD, brucellosis, growth, diarrhoea, sterilisation…): check the broader guides that cover them inside, then search partner hosts with `allowed_domains` · `(search loop)`
- [ ] **T056** — Fondation Lalla Salma library, left out for want of ministry authorship: nurses' oncology guide (INO, 2021), symposium recommendations 2017, Fagerström/Horn/Lagrue tests, childhood leukaemia booklet. Owner to decide whether partner-only documents belong in the wiki · `(owner)`
- [ ] **T065** — SOMIPEV (paediatric infectious diseases society), 26 files sent by the owner on 2026-12-24 (paediatric antibiotic guide 2017/2019/2023, vaccination schedules 2016-2025, catch-up vaccination, bronchiolitis, diarrhoea, UTI, meningitis, pneumonia, bone and joint infections, childhood TB 2025, school infectious-disease sheets 2023, hepatitis A, bacteria guide). None is a Ministry publication (Ministry only cited, or present at the meeting): left out under the MSPS-only rule. Very useful to GPs: owner to decide whether learned-society guidelines become an exception like HCP. Files kept out of the repo; the inventory is in the owner's PC transfer · `(owner decision)`
- [ ] **T055** — Other WHO bases: MiNDbank (offline? find the 2012-2016 mental-health plan elsewhere); GIFNA leads: the mother-newborn-child nutrition action plan 2016-2020 (no file on GIFNA) and the school-catering *Référentiel 1* 2025 (santejeunes.ma: bot check for every script; 5 files recovered from Common Crawl; it and 38 other santejeunes documents wait for a download by hand, `manual-assistance.txt`). CPCD legislation: dead end; GIFNA and ONSSA read on 24 Dec. (`search.md` §8) · `(search loop)`
- [ ] **T062** — Official copies of three pregnancy files Morocco deposited with WHO without a ministry name or logo (decision trees, pre-eclampsia guide, post-abortion recommendations); third-party hosts with ministry files (circonscription sanitaire management manual, hospital hygiene manual 2010, community participation guide 2013): find each on an official site. INH's documents page: done 24 Dec. (12 added) · `(search loop)`
- [ ] **T063** — AMMPS databases (ammps.gov.ma, reachable from the sandbox): export the *Liste marocaine des médicaments* (498 pages, prices), *Médicaments retirés* (73 p.) and *Vaccins libérés* (9 p.) the way the generics directory was exported (`scripts/userscripts/ammps-rmmg-scraper.user.js`); re-export the generics directory when its final edition replaces the January 2026 draft. The essential-medicines lists (adults, children) are « en construction » on AMMPS · `(owner's browser, scripts)`
- [ ] **T064** — Carte Sanitaire 2025 regional and provincial fiches: `agregat_2025.html` and the `ftnrd` addresses answer 404 even from Morocco (2026-12-24). Try again in 2027; the 2025 tables hold the same figures · `(PC session)`
- [ ] **T054** — Watch list of announced guides (PNLS HIV guide 2025, TB–diabetes, community TB, addiction programme management 2026, primary-care strategy): look for them at each crawl/SharePoint run (`search.md`, watch list) · `(search loop)`
- [ ] **T013b** — drh.sante.gov.ma (DRH circulars): unreachable from the sandbox — ask the owner's PC session (search.md method 9) · `(chat, agents)`
- [ ] **T024** — Review auto-guessed types of the 253 legal texts (many "Texte juridique") · `(crawl)`
- [ ] **T025** — Re-crawl `relevant-website.txt` sources on 2027-06-13 (6-month rule) or when asked: `python3 scripts/crawl_sources.py` · `(chat)`
- [ ] **T014** — Link checker in CI: flag official URLs that die (the backup keeps the page useful) · `(chat)`
- [ ] **T015** — Bookmarks for the PDFs without (mostly scanned legal texts and CAPM issues) a readable table of contents (fonts-based headings, or OCR for scans), written into the interactive copy, never into `archive/` · `(README, to-do.md §2)`

### Later
- [ ] **T020** — Let new documents live on the Internet Archive only (no file in `archive/`; buttons point to the item) · start when: the repo nears 4.5 GB (2.3 GB on 2026-12-19) · decided 2026-12-19: plain git until then, never Git LFS · `(chat, GitHub limits)`
- [ ] **T038** — RAG search over the database (ask a question → passage + document), Fandom-style wiki for the GP stays the core · start when: the owner says so (not now) · `(chat, #15)`
- [ ] **T017** — Migrate from Material for MkDocs to Zensical · start when: before 2027-05-05 EOL · `(build warning)`

## ✔️ Done (latest 10)
- [x] **T059** — Links page §5, 2026-12-24: the 21 faculties of medicine (13 public, 8 private/non-profit) with two links each (site, DU/DIU/formation continue page), and the DU/DIU a GP needs, in the order of the GPs' needs; Rabat and Oujda confirmed from search only (no answer here), sent to the owner's PC session to check · `(agent)`
- [x] **T061** — Tag **formation-continue** (owner's name): field `formation_continue: true` on 13 training documents (PCIME 1-7, vaccination training manual, contraceptive logistics module, cholera module, food-safety trainer's guide, diabetes ETP courseware, death-certificate system manual); the links page carries the same tag · `(chat)`
- [x] **T060** — HCP, 2026-12-24: 17 census and survey files (douars with distance to the health centre, indicators by commune, RGPH 2024 note and demography sheet, projections 2024-2060, elderly, disability, mortality table, ENF 2025), FR and AR apart; `archive_files.py` now sniffs RTF and Office files; Carte Sanitaire found unreachable from GitHub's runners too · `(agent)`
- [x] **T051** — Search loop, 2026-12-24: sante.gov.ma fully read (crawl + 3rd SharePoint pass → 2 new: national TB guide 2025, law 28-00 copy); WebSearch operators tested (only `allowed_domains` filters); **WHO databases** as a new method: NCD Document Repository (48 Moroccan files → 22 new, 22 mirrors, 4 out of scope) + CPCD (financing strategy 2021); 33 documents added in all (Archives tab of the NCD base, CPCD Morocco page, WHO AMR library, ICCP portal included), 14 Guides2print; both WHO links on the Liens officiels page; tag **Base OMS NCD CCS**; `scripts/coverage.py` gap audit · `(chat, WebSearch, Playwright)`
- [x] **T019** — `/Documents/GuideFinal.pdf` identified: the oral-health guide, already in the catalogue · `(search loop)`
- [x] **T050** — Pacing re-measured from the reliable `ok` timestamps (the old `FAIL` lines were unflushed): blocks of ~46 min after bursts of 5–23, short blips, speed as the trigger, so a fixed 330 s pace was too slow (~53 a run, below the old loop's 70–82). `ia_upload.py` now finds the pace itself (90 s start, −3 s per success down to 60 s, ×2 once per block), retries after 3 / 44 / 15 min (~2 refused requests per block instead of 50–80), stops after 120 min blocked; `ok` lines show the gap. `--memory 1.25` (never faster again than 1.25 × the gap that caused a block). Second daily run (15:17 UTC). 16 tests · `(chat, Actions logs)`
- [x] **T048** — Archive runs read from the Actions logs (20–23 Dec.): green jobs, 259 uploads in 4 days but ~320 refusals a day from archive.org's rolling limit, ~5 timeouts a day that were stored anyway, 1 PDF refused as malformed, Save Page Now `blocked-user`. `ia_upload.py` paced (330 s, 45-min wait and retry of the same file, stop after 4 refusals, S3 load check), timeout → item checked before re-upload, item already holding the file → recorded, malformed PDF → zipped, errors in `data/ia_errors.tsv` with e-mail and keys hidden, order modified → Guides2print → rest; `wayback_save.py` stops capture requests when the account is refused but keeps CDX lookups and retries weekly; theme-bundle button + `compact_url`/`interactive_url`; 12 tests. Supersedes PR #21 (its permanent account pause would have stopped all uploads until someone deleted a row) · `(chat, Actions logs, PR #21)`
- [x] **T045** — First bundles release [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1): 48 assets, 12 themes; compressed 2.64 → 2.27 GB; interactive: 899/1,660 PDFs with bookmarks (19,240), 363 OCR'd · `(Actions)`
- [x] **T042** — Whole-repo snapshot [msps-data-maroc-snapshot-2026-12-20](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20) (2.25 GB); issue #20 closed · `(Actions)`
- [x] **T046** — Owner ran the archive workflow (5-document test 19 Dec., then daily) · `(Actions)`

## ❌ Won't Do
- **T029** — Non-MSPS documents (OMS, HAS, CDC, RecoMédicales…) — why not: owner chose MSPS-only (2026-12-13) · `(chat)`
- **T023** — Import SMALMI 2025 congress poster, CDC saved web page, `.txt`/`.avif` leftovers from the zip — why not: not documents (listed in the import manifest as `skip`) · `(chat)`

## ❓ Questions for me
- Arabic versions of legal texts are titled with the official Arabic title + a French gloss (e.g. `مرسوم رقم 2.05.735 … (Décret n° 2-05-735 … — version arabe)`). Good, or would you rather have French-first titles?
- Guides2print: the selection (84) was made by Claude from titles and content — anything to add or remove? Should the regional rabies-centre lists be in it too (only the national map is)?
- Sehati also has the same articles in Arabic (`/ar/article/…`). Save those too, or is the French version enough?
- OK to add a GitHub Actions workflow that runs the Wayback harvest on GitHub's servers and commits the results to a branch?
