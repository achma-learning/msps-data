# msps-data — AI Context File
_Last synced: 2026-12-19 @ 96f1f5c (+ Guides2print label, new documents from the Dec. 2026 search)_

## 1. What This Is (Plain English)
- **In one sentence:** a searchable wiki of every guide, protocol, strategy, survey, bulletin, legal text, poster, leaflet, safety alert and health article published by Morocco's Ministry of Health (MSPS) and its bodies (CAPM poison centre, Sehati portal), sorted by theme, type, year and language, with a download link for each.
- **Why it exists:** the official sites scatter PDFs across many SharePoint pages, and many links are broken (`auth-www.sante.gov.ma`). This puts them all in one clean place.
- **Goal:** save **all** relevant MSPS data, **even if it is not a PDF**: posters and images, and web pages (saved as PDF snapshots). Mostly French, also Arabic, rarely English.
- **Backup rule (non-negotiable):** every document gets a copy **inside this GitHub repo** (`archive/<theme>/<id>.<ext>`), so we keep the data even if MSPS deletes the file. Each document page shows a **"Télécharger la copie GitHub"** button (our backup) **and** a **"Version en ligne MSPS"** button (official URL), plus extra buttons for other copies (`mirrors`).
- **Scope:** **MSPS-only** (owner's decision, 2026-12-13). MSPS bodies count (CAPM, Sehati, DRH, DELM…). OMS/HAS/CDC/ANAM-type documents are not added.
- **Legal texts are in** (owner's decision): laws, décrets, arrêtés, circulaires from `/Reglementation/`, tagged **"Texte juridique"**.
- **Who uses it:** the owner (medical student/doctor in Morocco) and, once on GitHub Pages, anyone. So links must stay correct, and the site must say it is not official.
- **Vibe:** polished personal tool. Data-first: one YAML file drives everything.

## 2. How To Run It
- **Setup once:** `pip install -r requirements.txt` (Python 3.12+; tested on 3.13).
  - For the scripts also: `pip install pymupdf pypdf` and `apt-get install ghostscript curl tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra`.
- **Run dev:** `mkdocs serve` → open http://127.0.0.1:8000/msps-data/
- **Build / deploy:** `mkdocs build --strict` → `site/` (gitignored).
  - Push to `main` → `.github/workflows/pages.yml` deploys to GitHub Pages.
  - Pages source must be "GitHub Actions" in repo settings (_not yet confirmed done_).
- **Check the source sites for new documents** (every 6 months, or whenever the owner asks):
  - `python3 scripts/crawl_sources.py` re-crawls only sites whose `last_checked` in `relevant-website.txt` is more than 6 months old.
  - Add `--all` to force every site, `--only capm` for some of them, `--dry-run` to only list.
  - Then run `python3 scripts/archive_files.py && python3 scripts/snapshot_pages.py && python3 scripts/detect_lang.py && python3 scripts/add_bookmarks.py --write --catalogue`.
  - Then refresh §7 of this file.
- **Internet Archive (Wayback Machine):** `python3 scripts/wayback_harvest.py` lists every file the Wayback Machine saved on the MSPS domains that the catalogue lacks → `data/wayback_candidates.jsonl` (with a keep/maybe/junk guess). Review it, then `--import data/wayback_candidates.jsonl --verdict keep`. `archive_files.py` falls back to the Wayback copy (`mirrors`) when the official link is dead. **web.archive.org is blocked from Claude's cloud sandbox**: run it on your own computer or on GitHub's servers.
- **Import PDFs found elsewhere:** `python3 scripts/import_local.py manifest.yml --root <folder>` (format in `docs/contribuer.md`).
- **Required env vars:** none. Set `NO_MKDOCS_2_WARNING=1` to silence the Material end-of-life banner.

## 3. Tech Stack
- **Language + runtime:** Python 3 (scripts + MkDocs hook), a little vanilla JS.
- **Framework / key libraries:**
  - MkDocs 1.6.1 and mkdocs-material 9.8.2 (built-in `search` + `tags` plugins), PyYAML (`requirements.txt`).
  - The scripts also use pymupdf, ghostscript and tesseract (not needed to build the site).
- **What kind of project:** static documentation site generated from a data file.
- **External services:**
  - Document sources: sante.gov.ma, capm-sante.ma, sehati.gov.ma.
  - GitHub: backup storage (`github.com/<repo>/raw/main/archive/...`) and Pages hosting.
  - Greasyfork userscript 569861: linked, not bundled.

## 4. Code Map (The Important Files Only)
- `data/documents.yml` — **the single source of truth.** One entry per document.
  - Core fields: `id, title, year, theme, type, source, url, source_page`.
  - Backup fields: `file`, `size`, `sha256`, `original_sha256`, `archived`, `compressed`, `bookmarks_added`, `archive_error`.
  - Version fields: `superseded_by: <id>` on an older edition; `duplicate_of: <id>` on a merged duplicate (see §5).
  - Optional fields: `lang` (fr/ar/fr+ar/en), `legal: true`, `publisher` (default MSPS; shown + tagged when set), `mirrors` (list of `{url,label}` → extra buttons; Wayback mirrors are also a download fallback), `snapshot: true` (the url is a web page; the backup is a PDF capture), `from_wayback` (the backup came from the Internet Archive), `affiche: true` (made to be printed — see §5), `guides2print: true` (GP's desk set — see §5), `note`, `pages`.
  - Edit by hand freely.
- `relevant-website.txt` — **the list of source sites** (one per line: `URL | name | crawl=yes/no | follow=<sub-page regex> | source=… | extra=… | last_checked=…`). Add new sites here.
- `manual-assistance.txt` — **files the owner must fetch by hand** (first line = Wayback / Internet Archive search guide; then TODO/DONE lines). See §5.
- `archive/<theme>/<id>.<ext>` — **the backups.** Outside `docs/` on purpose: GitHub Pages caps sites at 1 GB and the archive is bigger. Pages link to the GitHub raw/blob URL instead.
- `scripts/crawl_sources.py` — reads `relevant-website.txt`, visits due sites (+ sub-pages matching `follow=`), extracts document links (pdf/doc/xls/ppt/png/jpg), skips known URLs, merges via `make_catalogue.py`, updates `last_checked`.
  - Title modes: `titles=capm` and `titles=sehati`.
  - Options: `legal`, `publisher=…`, `pages=<regex>` (web pages matching it are catalogued with `snapshot: true`).
- `scripts/make_catalogue.py` — merges JSONL into the YAML. It only appends new URLs and never overwrites. It guesses `theme`/`type` by regex (`THEMES`, `TYPES`, `LEGAL_TYPES`); `legal` → theme `reglementation`.
- `scripts/archive_files.py` — downloads in parallel and checks the file's magic bytes. It gs-compresses PDFs over 3 MB (kept only if ≥ 25 % smaller, 200 dpi, falls back to the original on a gs timeout) and writes the backup fields. Idempotent.
- `scripts/snapshot_pages.py` — saves `snapshot: true` entries (CAPM alerts, Sehati articles) as PDF with headless Chromium (Playwright), menus hidden. `archive_files.py` skips these entries.
- `scripts/wayback_harvest.py` — Wayback CDX query for the MSPS domains → candidate list; `--import` merges the chosen ones with a Wayback mirror.
- `scripts/detect_lang.py` — fills `lang` from the share of Arabic vs Latin letters (text layer → OCR of pages 1–2 → title).
- `scripts/add_bookmarks.py` — adds a PDF outline from the PDF's own "Sommaire/Table des matières" (offset auto-detected).
- `scripts/import_local.py` — imports personal PDFs from a manifest (`attach_to`, new entry, or `skip`). Skips sha256 duplicates.
- `scripts/extract_links.py` — one saved sante.gov.ma HTML page → JSONL (older manual path; `crawl_sources.py` does this now).
- `hooks/generate_pages.py` — MkDocs hook. At build time it turns the YAML into virtual pages (`documents/<id>.md`, `themes/<theme>.md`, `annees.md`, `tous.md`). It holds the `THEMES` and `LANGS` tables.
- `mkdocs.yml` — site config, nav, theme, plugins, `hooks:` entry.
- `docs/` — hand-written pages (`index.md`, `liens-officiels.md`, `recherche-avancee.md`, `contribuer.md`, `tags.md`) and assets. No PDFs here.

## 5. Rules For Editing This Code
- **Root stays clean:** PDFs go in `archive/<theme>/`, never at the repo root, never in `docs/`.
- **Every document must have a backup in `archive/`** and keep both buttons. Never delete a backup because the official link died: that is exactly when it's needed.
- **Posters, images and web pages count** (owner, 2026-12-16): collect them too. Web pages get `snapshot: true`; never save raw HTML as a backup.
- **MSPS-only.** Before adding a document, check that MSPS or one of its bodies is the author. Set `publisher` for bodies other than the ministry itself: `CAPM (MSPS)`, `MSPS (Sehati)`.
- **Legal texts** get `legal: true`, theme `reglementation`, and a type from `LEGAL_TYPES`. The page shows the tag "Texte juridique".
- **No duplicate files (owner's rule, 2026-12-16).** Same document twice (same `original_sha256`, or same pages and text) → keep one entry, put the other URL in `mirrors`, delete the other file, and turn the other entry into `duplicate_of: <kept id>` (keeps `id, title, year, theme, type, source, url` only). Its page then just redirects to the kept one (links already shared keep working), it is left out of every list, and the scripts skip it. `import_local.py` already drops byte-identical uploads.
- **New version of a document → keep every version (owner's rule).** Add the new edition as its own entry and set `superseded_by: <new id>` on the previous one (chains allowed: 2014 → 2018 → 2023 → 2025). At build time the newest gets the tag **Dernière version** and a "Versions de ce document" table; every older one gets **Ancienne version**, a warning box with a link to the newest, and "(ancienne version)" after its title in all lists. Never delete an old version.
  - A version = the same document re-issued (new edition, corrected file, updated calendar). Not a version: yearly series (Santé en chiffres, comptes nationaux, toxicovigilance reports, bulletins), separate volumes (ENPSF), other formats of the same edition (A5 vs full) — those stay separate entries without `superseded_by`.
  - Same title in two entries is the hint: compare checksum, page count, creation/modification dates and text (a corrected file can differ on one page only, e.g. the child-TB guide, p. 50).
- **`affiche: true` = a document designed to be printed** (poster, leaflet, one-page sheet or flowchart to pin up or hand out). It adds the tag **Affiche**, a printer icon in every list, a "Format" row on the page, and the list page `affiches.md`. `make_catalogue.py` sets it on its own for the types "Affiche / Dépliant" and "Logigramme"; set it by hand on any other printable sheet (one-page CAT, protocol, calendar…). Not for: multi-page reports, regional lists/tables, web-page snapshots, legal texts.
- **`guides2print: true` = the GP's desk set (owner, 2026-12-19).** A guide a médecin généraliste in a centre de santé (ESSP) uses directly: consultation protocols and flowcharts, screening, vaccination, level-1 filières de soins matrices, CAPM conduites à tenir, notifiable diseases, death certificate, essential-medicines list. It adds the tag **Guides2print**, a stethoscope icon in lists, a "Usage" row, and the page `guides2print.md` (by theme, with page counts: fill `pages`). Not for: hospital/specialist guides, strategies, reports, admin texts, public posters. **Only the newest version carries it** (the build asserts this): when a new edition arrives, move the flag to it.
- **Image maps:** some sante.gov.ma pages link their files from a clickable map (`<area href>`, e.g. Centres-Antirabique.aspx). The crawler reads those too; check new titles, as the `title` attribute is sometimes wrong or the href broken.
- **Need the owner's help → `manual-assistance.txt`.** When a file can't be fetched from here (dead server, web.archive.org blocked, login wall), add a `TODO | <id or task> | <what> | <url(s)>` line there instead of giving up; its first line is the how-to-search guide (Wayback Machine / Internet Archive) for the owner. When the owner uploads the file, back it up, then change the line to `DONE <date>`. Never delete lines.
- **Internet Archive snapshot of the whole repo:** every 3 months, and after each big batch, add a `TODO | ia-snapshot-YYYY-MM | …` line to `manual-assistance.txt` and remind the owner (steps in README.md → "Second backup on the Internet Archive"). The last one is the newest `ia-snapshot` line there.
- **Scope exception: official population data (HCP).** The owner asked for HCP data (hcp.ma) because health indicators need population denominators. HCP documents get `publisher: HCP`, theme `statistiques`. Add only data useful for health (census, projections, demography), not all of hcp.ma. HCP files are `/file/<n>/` links with no extension: if `archive_files.py` saves one as `.bin`, check it with `file` and rename it (e.g. `.xlsx`), then fix `file:` in the YAML.
- **Carte Sanitaire (cartesanitaire.sante.gov.ma):** unreachable from the sandbox. It is a JavaScript dashboard: pages `dashboard/pages2/<name>_2025.html` (year in the name), figures loaded from web services `ws/*.ashx`. The owner saves pages (Ctrl+S zip or Ctrl+P PDF); turn a saved page into a PDF with Playwright **offline, JavaScript off** (`java_script_enabled=False`, `offline=True`, `wait_until="commit"` — "load" hangs), catalogue it with `snapshot: true` and the page's real URL. The list of pages to save is in `manual-assistance.txt`.
- **Machine-readable exports:** the hook also writes `documents.json`, `catalogue/<theme>.json`, `documents.csv` and `llms.txt` at the site root (page `donnees.md` documents the fields). Add a field to `EXPORT_FIELDS` + `_record()` in `hooks/generate_pages.py` when a new catalogue field matters to readers.
- Files must stay < 95 MB (GitHub hard limit 100 MB). Push big batches in several pushes (GitHub limit: 2 GB per push).
- **All official URLs without `auth-`.** `https://auth-www.sante.gov.ma/…` → `https://www.sante.gov.ma/…`.
- Don't add generated pages to git: they come from the hook.
- `theme` must be a key of `THEMES` in `hooks/generate_pages.py` (the build asserts this). A new theme goes there **and** in `mkdocs.yml` nav **and** in `make_catalogue.py`.
- `id` is unique and becomes the page URL. Never rename an existing id.
- Keep `mkdocs build --strict` passing (CI uses it). The site UI is in French.
- `year` = publication year: the `/Documents/AAAA/` folder, or the journal issue year (`N°55-2023` → 2023). Not the year the document talks about. `null` → "Année inconnue".
- New source site → add a line to `relevant-website.txt`, run the crawler, then update §7.

## 6. Fragile Bits & Landmines
- **HTML scraping:** links are found by regex on `<a href>`. The page layouts:
  - sante.gov.ma = SharePoint. `Guideetprocedure.aspx` and `Bulletins/Pages/default.aspx` have no document links; the bulletins live on `Publications/Pages/Bullten_Épidémiologique.aspx`.
  - `/Reglementation/` has sub-pages (`follow=` regex).
  - capm-sante.ma alerts (`/alerte/details/N`) are web pages, some with an attached PDF poster. Vigilance pages (`/pv-*`, `/vsn`, `/labo-*`, `/dossiercos`) hold forms, bulletins (BIP) and fiches; `/vsn` also hosts WHO manuals (excluded).
  - sehati.gov.ma articles (`/article/…`, `/InfosPratique/show/…`) are found from `/theme/*` and `/infos_pratiques`; `/ar/` has the same files as the French support page.
  - capm-sante.ma: files are named by number (`/uploads/documents/97.pdf`), so titles come from `div.TitreConduite`/`div.TitreRevue`. The journal `/revue/1…7` lists issue numbers in `div.dateRevue`. New `/revue/N` pages are followed automatically.
  - sehati.gov.ma/support: titles in `div.name`; files at `/uploads/<name>`.
- **Unreachable from the agent sandbox:**
  - `drh.sante.gov.ma` (no response).
  - SharePoint list views (401).
  - `web.archive.org` — every request (CDX index and downloads) is reset, from curl and from WebFetch. The network policy is unrestricted, so it is the far side. `archive.org` itself (item search, `/download/`, `/wayback/available`) works.
  - Search archive.org items: `https://archive.org/advancedsearch.php?q=...&output=json` (found the 2001 PAL guide).
- **Search engines:** the `site:` operator is ignored by the agent's WebSearch; `allowed_domains=["sante.gov.ma"]` works.
- **Odd but real URLs:** `/Publications/Bullten_pidmiologique/…` is the site's own spelling. Keep URLs containing `&`.
- **URL encoding:** `quote(unquote(url))` prevents the same file being listed twice. Don't remove it.
- **Auto-classification is a guess.** Regex order matters (first match wins). Sehati and CAPM entries were checked by hand; legal and agent entries were not.
- **Language detection** is a heuristic: about 18 image-only files fell back to the title's script.
- **Backup links point to `main`** (`REPO` in the hook). Before merge, the GitHub-copy buttons 404. That's normal.
- **Compression is lossy** (200 dpi). Use `--no-compress` where image quality matters.
- **Bookmarks** are right ~90 % of the time. Scans and the CAPM journal mostly get none (no readable TOC).
- **Repo size:** the archive is 1.4 GB. Past ~2 GB, consider Git LFS or Release assets (TRAJECTORY T020).
- **Material for MkDocs is EOL on 2027-05-05** (successor: Zensical). Versions are pinned.

## 7. Current State
- **1006 documents, all 1006 backed up in `archive/` (1.4 GB)** after merging 11 duplicates; 11 entries are marked as old versions; 65 are labelled **Affiche** (to print); 76 are labelled **Guides2print** (GP's desk set, ~4,500 pages). Languages: 876 fr, 83 ar, 45 fr+ar, 2 en.
  - 12 regional lists of rabies reference centres (2022), from the image map on `Pages/Centres-Antirabique.aspx`, next to the national rabies-centres map (2025).
  - 269 web pages saved as PDF: 249 Sehati health articles and practical-info sheets, 20 CAPM safety alerts (+2 alert posters).
  - 254 legal texts (`/Reglementation/` + sub-pages, + 1 CAPM circular).
  - 217 from the sante.gov.ma Publications pages; 102 found by AI search agents.
  - 116 CAPM: 53 issues of *Revue Toxicologie Maroc*, conduites à tenir, manuels, vigilance forms and bulletins, lab fiches, alerts.
  - 30 Sehati posters/leaflets/FAQ; 24 from the owner's uploads (incl. the 2017 essential-medicines list, the death-certificate form, its instructions leaflet, the 2019 certification guide, and the CAPM analysis catalogue recovered from the Wayback Machine); 1 from archive.org.
- **No gap left:** `comptes-nationaux-de-la-sante-2010` (official server dead, 503) was recovered by hand from the Wayback Machine (2018 capture) and uploaded by the owner.
- **Search of 2026-12-19:** crawl of every site + web search for GP guides on sante.gov.ma. New: TB algorithms & POS final version (13 Jan 2020, p. 16 corrected; supersedes the undated file), PNPCC 2010-2019 summary, 2 circulars from 2016 (ENSP entrance exam, Spanish scholarships). Same documents at another address went into `mirrors`/`url` (HCV guide under `/ActivitesImages/`, the 2018 paediatric emergency guide). Left out: terms of reference (TDR) for consultancies. The 4 Sehati `/uploads/` mirrors of the leprosy, human rights/HIV, HCV and COVID-nutrition guides now return an HTML page, not the PDF (our backups are from sante.gov.ma).
- **Version groups so far:** TB algorithms (undated → Jan 2020 final); vaccination calendar 2014 → 2018 → 2023 → 2025; certification guide 2019 → 2021; death-certificate form → A4 text version; paediatric emergency guide 2018 → 2019; child-TB guide July 2020 → Nov 2020 (rectified); Global Fund procedures 2019 → 2021; COVID procedures Nov 2020 → Jan 2021; essential-medicines list (LNME) 2017 → 2019.
- **Working on now:** merged PRs #1–#10; the Carte Sanitaire key figures go in the next PR.
- **Owner uploads checked 2026-12-17:** `by sante.gov.ma.zip` (10 documents) and `sehati.gov.ma.zip` (34 documents). All but two were already catalogued: same sha256, or same page count and text (our copy is the gs-compressed one). New: `nomenclature-nationale-medicaments-essentiels-2017` (404 on sante.gov.ma). Skipped: `courbe de croissance cdc.pdf` (US CDC, out of scope).
- **Next up:** the site-wide Wayback lists in `manual-assistance.txt` (owner uploads them, or run `wayback_harvest.py` where web.archive.org is reachable); see `TRAJECTORY.md`.

## Finding more documents (search operators + agents)
**How to use agents:**
- Give AI agents `known_urls` (all `url` values in the YAML).
- Ask for JSONL `{title,url,year,source,source_page,note}`, verified with `curl -I` (200 + right content type), `auth-` stripped, **MSPS authorship only**.
- Merge with `make_catalogue.py`, then run `archive_files.py`.

**Search operators** (Google/Bing; in agent WebSearch use `allowed_domains` instead of `site:`):
- `guide site:sante.gov.ma/Documents/ filetype:pdf`
- `* site:sante.gov.ma/ filetype:pdf` where `*` ∈ `guide`, `CAT`, `PEC`, `"prise en charge"`, `référentiel`, `protocole`, `"professionnels de santé"`, `"à l'usage des professionnels de la santé"`
- Narrow by year: `site:sante.gov.ma/Documents/2025/`
- Arabic: `دليل site:sante.gov.ma filetype:pdf`, `مذكرة وزارية`

**What earlier agents found useful:**
- the `/Publications/Programmes/` fiches;
- `/Documents/AAAA/MM/` folders;
- `/Medicaments/Guides/`;
- the DELM and DPRF pages.

Every new source site goes into `relevant-website.txt`.

## 8. Update Protocol (Verbatim)
> **For the AI Assistant:** When asked to "Update CONTEXT.md":
> 1. Re-run Phase 0 — check for new or changed `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` / `.github/` files, merge what's new, and re-run Phase 3 so each of them still points to `CONTEXT.md`.
> 2. Re-scan the tree, manifests, and `.github/workflows/` for drift.
> 3. Read our recent conversation for new decisions, fragile bits discovered, or shifted goals.
> 4. Refresh the `_Last synced_` line with today's date and current commit SHA.
> 5. Rewrite — do not append. One clean source of truth. Preserve still-true content, revise the rest.
> 6. Keep §1 and §2 in plain English. Keep the file under ~200 lines.
