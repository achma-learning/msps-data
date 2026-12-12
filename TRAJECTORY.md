# TRAJECTORY
_Last synced: 2026-12-12 @ f46935c · built from: my requests (chat) + README · GitHub issues: none open or closed_

## 🎯 Final Goal
A MkDocs-style wiki where I "gather and organise all MSPS files I found": every MSPS guide and PDF in one place, with the option to categorise them, a search page and an option to download. Files organised into folders/sub-folders with a clean root, links fixed (no `auth-`), and PDFs given bookmarks when they lack them.

**Done when:**
- [ ] Every document from the sante.gov.ma "Publications" rubriques is in `data/documents.yml` with a working (non-`auth-`) link
- [ ] Each document is browsable by theme, type and release year (tags 2024, 2025…), and findable by search
- [ ] The site is live on GitHub Pages and rebuilds on push
- [ ] Locally stored PDFs live in `docs/files/<theme>/` and all have bookmarks
- [ ] Repo root holds only config + docs files (no loose PDFs)

## ✅ To Do

### Now
- [ ] **T010** — Merge the first wiki PR and switch GitHub Pages source to "GitHub Actions" — the site isn't live until then · `(chat, CONTEXT §7)`
- [ ] **T011** — Review auto-guessed `theme` / `type` in `data/documents.yml` — regex guesses, some will be off · `(CONTEXT §6)`

### Next
- [ ] **T012** — Search the web with operators (`guide site:sante.gov.ma/Documents/ filetype:pdf`, CAT, PEC, référentiel, "à l'usage des professionnels de la santé") and add the PDFs the menus don't list · `(chat)`
- [ ] **T013** — Scrape the other sante.gov.ma sections not covered yet (Médicaments guides, regions, sub-pages of Bulletins) · `(chat)`
- [ ] **T014** — Add a link checker (CI job flagging dead sante.gov.ma URLs) — the site moves files often · `(chat: "remove auth- … it's just a bug")`
- [ ] **T015** — Add bookmarks to every new local PDF that lacks them · `(README)`
  - [ ] script: build outline from the PDF's own table of contents (pypdf)

### Later
- [ ] **T016** — Mirror important PDFs locally (download + store in `docs/files/<theme>/`) · start when: answered in Questions below · `(README: "rassemble all msps guide, pdfs")`
- [ ] **T017** — Migrate from Material for MkDocs to Zensical · start when: before 2027-05-05 EOL · `(build warning)`

## ✔️ Done (latest 10)
- [x] **T001** — MkDocs Material wiki generated from `data/documents.yml` (hook, no generated files in git) · `(this PR)`
- [x] **T002** — Scraped 217 documents from Guides & Manuels, Documents Stratégiques, Études & Enquêtes, Bulletin épidémiologique, Rapports · `(this PR, chat)`
- [x] **T003** — `auth-` prefix stripped from every link + warning and userscript link on the site · `(this PR, chat)`
- [x] **T004** — Tags by release year / type / theme + "Par année" page · `(this PR, chat)`
- [x] **T005** — Search: Material search + live-filter table on "Tous les documents" · `(this PR, README)`
- [x] **T006** — MSPS logo (emblem + horizontal) from `logos-officiels-maroc` · `(this PR, chat)`
- [x] **T007** — Official links page from linktr.ee/msps_gov_ma · `(this PR, chat)`
- [x] **T008** — Search-operators page + section in CONTEXT.md · `(this PR, chat)`
- [x] **T009** — Root cleaned: `Guide_des_Actes_optimise.pdf` → `docs/files/ressources-humaines/` (already had bookmarks) · `(this PR, README)`

## ❌ Won't Do
_Nothing rejected yet._

## ❓ Questions for me
- **Mirror or link?** Right now the wiki links to the official PDFs (217 links, ~1 local file). Storing them all in git means hundreds of MB. Do you want local copies (T016), maybe only for key guides, or links only?
- `Guideetprocedure.aspx` showed no document links when scraped — is there a specific list there you see in your browser?
