# TRAJECTORY
_Last synced: 2026-12-13 @ 77d0ebd (+ legal texts, CAPM, Sehati, revue, lang) · built from: my requests (chat) + README · GitHub issues: none open or closed_

## 🎯 Final Goal
A MkDocs-style wiki where I "gather and organise all MSPS files I found" — goal: **save all MSPS guides and guidelines** (French mainly, also Arabic, rarely English; MSPS-only; legal texts included): every MSPS guide and PDF in one place, with the option to categorise them, a search page and an option to download. **We must keep a backup in the GitHub repo, so we have the data even if MSPS deletes a file.** Each page links to our GitHub copy and keeps a button for the MSPS online version. Files organised into folders/sub-folders with a clean root, links fixed (no `auth-`), PDFs given bookmarks when they lack them.

**Done when:**
- [ ] Every document from the sites in `relevant-website.txt` (sante.gov.ma Publications + Réglementation, CAPM, Sehati) is in `data/documents.yml` with a working (non-`auth-`) link
- [x] Each document is browsable by theme, type and release year (tags 2024, 2025…), and findable by search
- [x] Every document has a backup in `archive/<theme>/` and a page with "Copie GitHub" + "Version en ligne MSPS" buttons (691/693; the 2 missing are dead upstream)
- [ ] The site is live on GitHub Pages and rebuilds on push
- [ ] Repo root holds only config + docs files (no loose PDFs)

## ✅ To Do

### Now
- [ ] **T010** — Merge PR #1 and switch GitHub Pages source to "GitHub Actions" — site isn't live, and "Copie GitHub" buttons point at `main` · `(chat, CONTEXT §7)`
- [ ] **T011** — Review auto-guessed `theme` / `type` and agent-written titles in `data/documents.yml` (agent flagged 8 reconstructed titles) — guesses, some will be off · `(CONTEXT §6)`

### Next
- [ ] **T018** — Download *Comptes nationaux de la santé 2010* by hand from its Wayback copy (linked on its page; the sandbox proxy blocks archive.org) · `(archive run)`
- [ ] **T013b** — drh.sante.gov.ma (DRH circulars): unreachable from the sandbox — try from another network · `(chat, agents)`
- [ ] **T019** — Check 2 suspected duplicates left: Guide urgences pédiatriques 2018 vs 2019, `/Documents/GuideFinal.pdf` (unidentified) · `(agents)`
- [ ] **T024** — Review auto-guessed types of the 253 legal texts (many "Texte juridique") · `(crawl)`
- [ ] **T025** — Re-crawl `relevant-website.txt` sources on 2027-06-13 (6-month rule) or when asked: `python3 scripts/crawl_sources.py` · `(chat)`
- [ ] **T014** — Link checker in CI: flag official URLs that die (the backup keeps the page useful) · `(chat)`
- [ ] **T015** — Bookmarks for the ~550 PDFs without (mostly scanned legal texts and CAPM issues) a readable table of contents (fonts-based headings, or OCR for scans) · `(README)`

### Later
- [ ] **T020** — If the repo grows past ~2 GB: move `archive/` to Git LFS or GitHub Release assets · start when: archive > 2 GB · `(GitHub limits)`
- [ ] **T017** — Migrate from Material for MkDocs to Zensical · start when: before 2027-05-05 EOL · `(build warning)`

## ✔️ Done (latest 10)
- [x] **T013** — Legal texts (253, tagged "Texte juridique"), CAPM conduites/manuels + *Revue Toxicologie Maroc* N°1→55 (53 issues), Sehati posters/leaflets (30) added and backed up · `(chat)`
- [x] **T026** — `relevant-website.txt` + `scripts/crawl_sources.py`: source list with 6-month refresh rule · `(chat)`
- [x] **T027** — `lang` field (fr/ar/fr+ar/en) on every document, with OCR for scans · `(chat)`
- [x] **T028** — MSPS-only: 8 OMS/HAS/CDC/RecoMédicales documents removed · `(chat)`
- [x] **T021** — Backup copy of every document in `archive/<theme>/` + "Copie GitHub" / "Voir sur GitHub" / "Version en ligne MSPS" buttons · `(ad43039, 9efcaff, bf6c022, chat)`
- [x] **T012** — AI agents searched for more MSPS guides → 102 new verified documents · `(chat)`
- [x] **T016** — Mirror PDFs locally (answered: yes, keep a backup in the repo) · `(chat)`
- [x] **T022** — Imported the owner's zip (28 new, 67 byte-identical to official copies skipped, junk/duplicates skipped) · `(chat)`
- [x] **T015a** — `scripts/add_bookmarks.py`: bookmarks for 85 PDFs from their own table of contents · `(README)`
- [x] **T008** — Search-operators page + section in CONTEXT.md · `(68a4cee, chat)`

## ❌ Won't Do
- **T029** — Non-MSPS documents (OMS, HAS, CDC, RecoMédicales…) — why not: owner chose MSPS-only (2026-12-13) · `(chat)`
- **T023** — Import SMALMI 2025 congress poster, CDC saved web page, `.txt`/`.avif` leftovers from the zip — why not: not documents (listed in the import manifest as `skip`) · `(chat)`

## ❓ Questions for me
- Sehati and CAPM pages also host short campaign posters (images). Keep collecting those, or guides/documents only?
