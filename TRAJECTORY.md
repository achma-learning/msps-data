# TRAJECTORY
_Last synced: 2026-12-12 @ bf6c022 (+ agent finds, upload import, bookmarks) · built from: my requests (chat) + README · GitHub issues: none open or closed_

## 🎯 Final Goal
A MkDocs-style wiki where I "gather and organise all MSPS files I found": every MSPS guide and PDF in one place, with the option to categorise them, a search page and an option to download. **We must keep a backup in the GitHub repo, so we have the data even if MSPS deletes a file.** Each page links to our GitHub copy and keeps a button for the MSPS online version. Files organised into folders/sub-folders with a clean root, links fixed (no `auth-`), PDFs given bookmarks when they lack them.

**Done when:**
- [ ] Every document from the sante.gov.ma "Publications" rubriques is in `data/documents.yml` with a working (non-`auth-`) link
- [x] Each document is browsable by theme, type and release year (tags 2024, 2025…), and findable by search
- [x] Every document has a backup in `archive/<theme>/` and a page with "Copie GitHub" + "Version en ligne MSPS" buttons (346/347; the missing one is dead upstream)
- [ ] The site is live on GitHub Pages and rebuilds on push
- [ ] Repo root holds only config + docs files (no loose PDFs)

## ✅ To Do

### Now
- [ ] **T010** — Merge PR #1 and switch GitHub Pages source to "GitHub Actions" — site isn't live, and "Copie GitHub" buttons point at `main` · `(chat, CONTEXT §7)`
- [ ] **T011** — Review auto-guessed `theme` / `type` and agent-written titles in `data/documents.yml` (agent flagged 8 reconstructed titles) — guesses, some will be off · `(CONTEXT §6)`

### Next
- [ ] **T018** — Recover *Comptes nationaux de la santé 2010* (official link 503) from another source · `(archive run)`
- [ ] **T013** — Scrape sections not covered yet: drh.sante.gov.ma (DRH circulars, unreachable from the agent), `/Reglementation/` (~100 legal texts, skipped on purpose — want them?), older Guides-Manuels folders · `(chat, agents)`
- [ ] **T019** — Check 4 suspected duplicates the agent left out: Guide urgences pédiatriques 2018 vs 2019, HVC guide alt URL, lèpre guide alt URL, `/Documents/GuideFinal.pdf` (unidentified) · `(agents)`
- [ ] **T014** — Link checker in CI: flag official URLs that die (the backup keeps the page useful) · `(chat)`
- [ ] **T015** — Bookmarks for the 227 PDFs without a readable table of contents (fonts-based headings, or OCR for scans) · `(README)`

### Later
- [ ] **T020** — If the repo grows past ~2 GB: move `archive/` to Git LFS or GitHub Release assets · start when: archive > 2 GB · `(GitHub limits)`
- [ ] **T017** — Migrate from Material for MkDocs to Zensical · start when: before 2027-05-05 EOL · `(build warning)`

## ✔️ Done (latest 10)
- [x] **T021** — Backup copy of every document in `archive/<theme>/` + "Copie GitHub" / "Voir sur GitHub" / "Version en ligne MSPS" buttons · `(ad43039, 9efcaff, bf6c022, chat)`
- [x] **T012** — AI agents searched for more MSPS guides → 102 new verified documents · `(chat)`
- [x] **T016** — Mirror PDFs locally (answered: yes, keep a backup in the repo) · `(chat)`
- [x] **T022** — Imported the owner's zip (28 new, 67 byte-identical to official copies skipped, junk/duplicates skipped) · `(chat)`
- [x] **T015a** — `scripts/add_bookmarks.py`: bookmarks for 85 PDFs from their own table of contents · `(README)`
- [x] **T008** — Search-operators page + section in CONTEXT.md · `(68a4cee, chat)`
- [x] **T004** — Tags by release year / type / theme + "Par année" page · `(68a4cee, chat)`
- [x] **T003** — `auth-` prefix stripped from every link + userscript link on the site · `(68a4cee, chat)`
- [x] **T006** — MSPS logo from `logos-officiels-maroc` · `(68a4cee, chat)`
- [x] **T009** — Root cleaned: PDFs live in `archive/<theme>/` · `(ad43039, README)`

## ❌ Won't Do
- **T023** — Import SMALMI 2025 congress poster, CDC saved web page, `.txt`/`.avif` leftovers from the zip — why not: not documents (listed in the import manifest as `skip`) · `(chat)`

## ❓ Questions for me
- Should legal texts (`/Reglementation/`: laws, décrets, arrêtés, ~100 files) be part of the wiki?
- Non-MSPS references you uploaded (HAS France, CDC, OMS, RecoMédicales) are kept and tagged with their publisher. Keep them, or MSPS-only?
