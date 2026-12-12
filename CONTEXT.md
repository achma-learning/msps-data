# msps-data — AI Context File
_Last synced: 2026-12-12 @ f46935c (+ uncommitted wiki build on `claude/beautiful-mendel-ynnggf`)_

## 1. What This Is (Plain English)
- **In one sentence:** a searchable wiki that lists every guide, protocol, strategy, survey and bulletin published by Morocco's Ministry of Health (MSPS), sorted by theme, type and year, with a direct download link for each.
- **Why it exists:** the official site (sante.gov.ma) scatters PDFs across many SharePoint pages, and many of its links are broken (`auth-www.sante.gov.ma`). This puts them all in one clean place.
- **Who uses it:** the owner (medical student/doctor in Morocco) and, once on GitHub Pages, anyone — so links must stay correct and the site must say it is not official.
- **Vibe:** polished personal tool. Data-first: one YAML file drives everything.

## 2. How To Run It
- **Setup once:** `pip install -r requirements.txt` (Python 3.12+ works; tested on 3.13).
- **Run dev:** `mkdocs serve` → open http://127.0.0.1:8000/msps-data/
- **Build / deploy:** `mkdocs build --strict` → `site/` (gitignored). Push to `main` → `.github/workflows/pages.yml` builds and deploys to GitHub Pages (Pages source must be set to "GitHub Actions" in repo settings — _not yet confirmed done_).
- **Required env vars:** none. Set `NO_MKDOCS_2_WARNING=1` to silence the Material end-of-life banner.

## 3. Tech Stack
- **Language + runtime:** Python 3 (scripts + MkDocs hook), a little vanilla JS.
- **Framework / key libraries:** MkDocs 1.6.1, mkdocs-material 9.8.2 (built-in `search` + `tags` plugins), PyYAML (`requirements.txt`). `pypdf` only for checking PDF bookmarks (not in requirements).
- **What kind of project:** static documentation site (MkDocs Material) generated from a data file.
- **External services:** sante.gov.ma (source of documents — we link, we don't mirror), GitHub Pages (hosting), Greasyfork userscript 569861 (referenced, not bundled).

## 4. Code Map (The Important Files Only)
- `data/documents.yml` — **the single source of truth.** One entry per document: `id, title, year, theme, type, source, url, source_page` (+ optional `file, pages, note` for local PDFs). Edit by hand freely.
- `hooks/generate_pages.py` — MkDocs hook. At build time turns the YAML into virtual pages: `documents/<id>.md`, `themes/<theme>.md`, `annees.md`, `tous.md`. Nothing is written to disk. Holds the `THEMES` label/icon table.
- `scripts/extract_links.py` — reads a saved sante.gov.ma HTML page → JSONL of document links (strips `auth-`, resolves relative URLs, normalises %-encoding, guesses year).
- `scripts/make_catalogue.py` — merges JSONL into `data/documents.yml`; only appends new URLs, never overwrites; guesses `theme`/`type` by regex (`THEMES`, `TYPES`).
- `mkdocs.yml` — site config, nav, theme, plugins, `hooks:` entry.
- `docs/` — hand-written pages (`index.md`, `liens-officiels.md`, `recherche-avancee.md`, `contribuer.md`, `tags.md`), assets (logos, `javascripts/filter.js`, `stylesheets/extra.css`), local PDFs under `docs/files/<theme>/`.
- `docs/files/ressources-humaines/guide-des-actes-drh-2012.pdf` — the one locally stored PDF (97 p., already has bookmarks).

## 5. Rules For Editing This Code
- **Root stays clean** (owner's rule, README): PDFs go in `docs/files/<theme>/`, never at repo root.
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
- **PDF preview** on local doc pages uses `<object>` with `../../files/...` (because `use_directory_urls`). Headless browsers show the fallback text; real browsers render it.
- **Material for MkDocs is EOL on 2027-05-05** (successor: Zensical). Pinned versions in `requirements.txt`.

## 7. Current State
- **Last shipped:** MkDocs Material wiki with 218 documents (217 official links scraped from 5 sante.gov.ma publication pages on 2026-12-12 + 1 local PDF), year/type/theme tags, filterable "Tous les documents" table, MSPS logos (from the `logos-officiels-maroc` skill), official-links page (from linktr.ee/msps_gov_ma), web-search-operators page, GitHub Pages workflow.
- **Working on now:** first PR of the wiki.
- **Next up:** see `TRAJECTORY.md`.

## Finding more documents (search operators)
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
