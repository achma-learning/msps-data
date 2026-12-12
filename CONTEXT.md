# msps-data — AI Context File
_Last synced: 2026-12-12 @ bf6c022 (+ agent finds, upload import, bookmarks)_

## 1. What This Is (Plain English)
- **In one sentence:** a searchable wiki that lists every guide, protocol, strategy, survey and bulletin published by Morocco's Ministry of Health (MSPS), sorted by theme, type and year, with a direct download link for each.
- **Why it exists:** the official site (sante.gov.ma) scatters PDFs across many SharePoint pages, and many of its links are broken (`auth-www.sante.gov.ma`). This puts them all in one clean place.
- **Backup rule (non-negotiable):** every document gets a copy **inside this GitHub repo** (`archive/<theme>/<id>.<ext>`), so we keep the data even if MSPS deletes the file. Each document page shows a **"Télécharger la copie GitHub"** button (our backup) **and** a **"Version en ligne MSPS"** button (official URL).
- **Who uses it:** the owner (medical student/doctor in Morocco) and, once on GitHub Pages, anyone — so links must stay correct and the site must say it is not official.
- **Vibe:** polished personal tool. Data-first: one YAML file drives everything.

## 2. How To Run It
- **Setup once:** `pip install -r requirements.txt` (Python 3.12+ works; tested on 3.13). For the archive scripts also: `pip install pymupdf pypdf` and `apt-get install ghostscript curl`.
- **Run dev:** `mkdocs serve` → open http://127.0.0.1:8000/msps-data/
- **Build / deploy:** `mkdocs build --strict` → `site/` (gitignored). Push to `main` → `.github/workflows/pages.yml` builds and deploys to GitHub Pages (Pages source must be set to "GitHub Actions" in repo settings — _not yet confirmed done_).
- **Back up new documents:** `python3 scripts/archive_files.py` (downloads every entry with `url` but no `file`, 6 in parallel, gs-compresses big PDFs) then `python3 scripts/add_bookmarks.py --write --catalogue`.
- **Import PDFs found elsewhere:** `python3 scripts/import_local.py manifest.yml --root <folder>` (format in `docs/contribuer.md`).
- **Required env vars:** none. Set `NO_MKDOCS_2_WARNING=1` to silence the Material end-of-life banner.

## 3. Tech Stack
- **Language + runtime:** Python 3 (scripts + MkDocs hook), a little vanilla JS.
- **Framework / key libraries:** MkDocs 1.6.1, mkdocs-material 9.8.2 (built-in `search` + `tags` plugins), PyYAML (`requirements.txt`). `pypdf` only for checking PDF bookmarks (not in requirements).
- **What kind of project:** static documentation site (MkDocs Material) generated from a data file.
- **External services:** sante.gov.ma (source of documents, mirrored into `archive/`), GitHub (backup storage, served via `github.com/<repo>/raw/main/archive/...`), GitHub Pages (site hosting), Greasyfork userscript 569861 (referenced, not bundled).

## 4. Code Map (The Important Files Only)
- `data/documents.yml` — **the single source of truth.** One entry per document: `id, title, year, theme, type, source, url, source_page`; backup fields `file` (repo path), `size`, `sha256`, `archived`, `compressed`, `bookmarks_added`, `archive_error`; optional `publisher` (default MSPS; non-MSPS shown + tagged), `pages`, `note`. Edit by hand freely.
- `archive/<theme>/<id>.<ext>` — **the backups.** Outside `docs/` on purpose (GitHub Pages caps sites at 1 GB; the archive is bigger). Pages link to the GitHub raw/blob URL instead.
- `scripts/archive_files.py` — downloads + verifies (`%PDF-` magic) + gs-compresses (kept only if ≥ 25 % smaller, 200 dpi) + writes `file/size/sha256/archived`. Idempotent.
- `scripts/import_local.py` — imports a folder of personal PDFs from a manifest (`attach_to` an official entry, or new entry, or `skip`). Skips sha256 duplicates.
- `scripts/add_bookmarks.py` — adds a PDF outline from the PDF's own "Sommaire/Table des matières" (offset auto-detected); skips PDFs whose TOC can't be read.
- `hooks/generate_pages.py` — MkDocs hook. At build time turns the YAML into virtual pages: `documents/<id>.md`, `themes/<theme>.md`, `annees.md`, `tous.md`. Nothing is written to disk. Holds the `THEMES` label/icon table.
- `scripts/extract_links.py` — reads a saved sante.gov.ma HTML page → JSONL of document links (strips `auth-`, resolves relative URLs, normalises %-encoding, guesses year).
- `scripts/make_catalogue.py` — merges JSONL into `data/documents.yml`; only appends new URLs, never overwrites; guesses `theme`/`type` by regex (`THEMES`, `TYPES`).
- `mkdocs.yml` — site config, nav, theme, plugins, `hooks:` entry.
- `docs/` — hand-written pages (`index.md`, `liens-officiels.md`, `recherche-avancee.md`, `contribuer.md`, `tags.md`), assets (logos, `javascripts/filter.js`, `stylesheets/extra.css`). No PDFs here (see `archive/`).

## 5. Rules For Editing This Code
- **Root stays clean** (owner's rule, README): PDFs go in `archive/<theme>/`, never at repo root, never in `docs/`.
- **Every document must have a backup in `archive/`** and its page must keep both buttons (GitHub copy + MSPS online). Never delete a backup because the official link died — that is exactly when it's needed.
- Files must stay < 95 MB (GitHub hard limit 100 MB). Push big batches in several commits/pushes (GitHub limit: 2 GB per push).
- Non-MSPS documents (ANAM, OMS, HAS, CDC…) are allowed when useful, but must have `publisher` set.
- **All official URLs without `auth-`.** `https://auth-www.sante.gov.ma/…` → `https://www.sante.gov.ma/…` (same fix as the userscript).
- **Don't add generated pages to git** — they come from the hook. Add documents via `data/documents.yml` only.
- `theme` values must be a key of `THEMES` in `hooks/generate_pages.py` (the build asserts this). If you add a theme, add it there **and** in `mkdocs.yml` nav **and** in `scripts/make_catalogue.py` THEMES.
- `id` is unique and becomes the page URL — never rename an existing id (breaks links).
- Keep `mkdocs build --strict` passing (CI uses it).
- Site language is French; keep UI text in French.
- `year` = publication year (the `/Documents/AAAA/` folder on sante.gov.ma), not the year in the title. `null` → shown as "Année inconnue".

## 6. Fragile Bits & Landmines
- **SharePoint HTML scraping:** the publication pages are huge SharePoint pages; links are found with a plain regex on `<a href>`. Pages like `Guideetprocedure.aspx` and `Bulletins/Pages/default.aspx` contain no document links (the bulletins live on `Publications/Pages/Bullten_Épidémiologique.aspx`).
- **Odd but real URLs:** `/Publications/Bullten_pidmiologique/…` is the site's actual folder name (typo is theirs). Some URLs contain `&` — keep them.
- **URL encoding:** `extract_links.py` does `quote(unquote(url))` so the same file isn't listed twice with different encodings. Removing this re-creates duplicates.
- **Auto-classification is a guess.** Regex order in `make_catalogue.py` matters (first match wins; `statistiques` is checked before `infectieux` on purpose so ENPSF surveys don't land in mère-enfant).
- **Backup links point to the `main` branch** (`REPO` in `hooks/generate_pages.py`). Before merge, GitHub-copy buttons 404 — normal.
- **Compression is lossy** (images → 200 dpi). Entries with `compressed: true` say so on their page; the untouched original is the MSPS link. If MSPS deletes it, the compressed copy is all we have — use `--no-compress` for documents where image quality matters (e.g. radiology atlases).
- **Bookmarks from TOC parsing** are right ~90 % of the time on spot checks (some land ±1 page). Scanned PDFs (no text layer) get none.
- **Material for MkDocs is EOL on 2027-05-05** (successor: Zensical). Pinned versions in `requirements.txt`.

## 7. Current State
- **Last shipped:** 347 documents in `data/documents.yml`, **346 backed up in `archive/` (1.1 GB)**:
  - 217 scraped from 5 sante.gov.ma publication pages;
  - 102 found by two AI search agents (programme fiches, circulaires, ANAM RBPM, diabetes ETP kit, MERS/Ebola/Mpox plans…);
  - 28 from the owner's zip upload (67 more were byte-identical to official files and skipped automatically).
  - 85 PDFs got bookmarks from their own table of contents.
  - Every page has "Copie GitHub" and "Version en ligne MSPS" buttons.
- **Only gap:** `comptes-nationaux-de-la-sante-2010` (official link returns 503, no backup).
- **Working on now:** PR #1 review/merge; then enable Pages.
- **Next up:** see `TRAJECTORY.md`.

## Finding more documents (search operators + agents)
AI agents can run these searches: give them `known_urls` (all `url` values in the YAML), ask for JSONL `{title,url,year,source,source_page,note}`, verified with `curl -I` (200 + application/pdf), `auth-` stripped. Merge with `scripts/make_catalogue.py`, then `archive_files.py`.
Use Google/Bing operators to find PDFs the site's menus don't list:
- `guide site:sante.gov.ma/Documents/ filetype:pdf`
- `* site:sante.gov.ma/ filetype:pdf` where `*` ∈ `guide`, `CAT`, `PEC`, `"prise en charge"`, `référentiel`, `protocole`, `"professionnels de santé"`, `"à l'usage des professionnels de la santé"`
- Narrow by year: `site:sante.gov.ma/Documents/2025/`
- Any `auth-www.sante.gov.ma` result → replace with `www.sante.gov.ma`. Then add via `scripts/extract_links.py` + `make_catalogue.py`, or by hand in `data/documents.yml`.

## 8. Update Protocol (Verbatim)
> **For the AI Assistant:** When asked to "Update CONTEXT.md":
> 1. Re-run Phase 0 — check for new or changed `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` / `.github/` files, merge what's new, and re-run Phase 3 so each of them still points to `CONTEXT.md`.
> 2. Re-scan the tree, manifests, and `.github/workflows/` for drift.
> 3. Read our recent conversation for new decisions, fragile bits discovered, or shifted goals.
> 4. Refresh the `_Last synced_` line with today's date and current commit SHA.
> 5. Rewrite — do not append. One clean source of truth. Preserve still-true content, revise the rest.
> 6. Keep §1 and §2 in plain English. Keep the file under ~200 lines.
