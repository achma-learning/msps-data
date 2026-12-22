# msps-data — AI Context File
_Last synced: 2026-12-22 @ 9fde9ff (+ live archive progress, archive.org rate-limit handling, bundle links, snapshot)_

## 1. What This Is (Plain English)
- **In one sentence:** a searchable wiki of every guide, protocol, strategy, survey, bulletin, legal text, poster, leaflet, safety alert and health article published by Morocco's Ministry of Health (MSPS) and its bodies (CAPM poison centre, Sehati portal), sorted by theme, type, year and language, with a download link for each.
- **Why it exists:** the official sites scatter PDFs across many SharePoint pages, and many links are broken (`auth-www.sante.gov.ma`). This puts them all in one clean place.
- **Goal:** save **all** relevant MSPS data, **even if it is not a PDF**: posters and images, and web pages (saved as PDF snapshots). Mostly French, also Arabic, rarely English.
- **Three versions (owner's decision):** original for printing, compressed copy for local backup, interactive copy with bookmarks + « Accueil » button + OCR for browsing. The compressed and interactive theme bundles are built from the originals and published as release assets. See [`to-do.md`](to-do.md).
- **Backup rule (non-negotiable):** every document gets a copy **inside this GitHub repo** (`archive/<theme>/<id>.<ext>`), so we keep the data even if MSPS deletes the file. Each document page shows a **"Télécharger la copie GitHub"** button (our backup) **and** a **"Version en ligne MSPS"** button (official URL), plus extra buttons for other copies (`mirrors`).
- **Scope:** **MSPS-only** (owner's decision, 2026-12-13). MSPS bodies count (CAPM, Sehati, DRH, DELM…). OMS/HAS/CDC/ANAM-type documents are not added.
- **Legal texts are in** (owner's decision): laws, décrets, arrêtés, circulaires from `/Reglementation/`, tagged **"Texte juridique"**.
- **Who uses it:** the owner (medical student/doctor in Morocco) and, once on GitHub Pages, anyone. So links must stay correct, and the site must say it is not official.
- **Design philosophy (owner, 2026-12-19): a Fandom-style wiki for MSPS data.** One page per document, dense cross-links (theme, type, year, versions, mirrors, tags), list pages anyone can browse, and it grows by small curated additions. **Target reader: the médecin généraliste in a centre de santé (ESSP).** When choosing what to add, label or show first, ask "does a GP at a health centre need this?" (the **Guides2print** label is that question made concrete).
- **Later, not now:** RAG search over the whole database (ask a question, get the passage + the document). Tracked in issue #15 (https://github.com/achma-learning/msps-data/issues/15). Don't build it until the owner says so; the exports (`documents.json`, `llms.txt`) and the text layers/OCR are the groundwork.
- **Vibe:** polished personal tool. Data-first: one YAML file drives everything.

## 2. How To Run It
- **Setup once:** `pip install -r requirements.txt` (Python 3.12+; tested on 3.13).
  - For the scripts also: `pip install pymupdf pypdf` and `apt-get install curl tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra catdoc` (`ghostscript` for `make_compact.py` and the opt-in `--compress`).
  - For the derived copies: `pip install pikepdf numpy ocrmypdf` (`make_compact.py`, `enhance_pdf.py`).
- **Run dev:** `mkdocs serve` → open http://127.0.0.1:8000/msps-data/
- **Build / deploy:** `mkdocs build --strict` → `site/` (gitignored).
  - Push to `main` → `.github/workflows/pages.yml` deploys to GitHub Pages.
  - Pages source must be "GitHub Actions" in repo settings (_not yet confirmed done_).
- **How we found the documents, and how to search again: [`search.md`](search.md)** (methods ranked by yield, dead ends, checklist). Read it before any new search, and add a dated line to it after.
- **Check the source sites for new documents** (every 6 months, or whenever the owner asks):
  - `python3 scripts/crawl_sources.py` re-crawls only sites whose `last_checked` in `relevant-website.txt` is more than 6 months old.
  - Add `--all` to force every site, `--only capm` for some of them, `--dry-run` to only list.
  - Then `python3 scripts/sharepoint_list.py` (every file of the sante.gov.ma SharePoint libraries that the catalogue lacks → `data/sharepoint_candidates.jsonl`; review it, see `search.md` §2).
  - Then run `python3 scripts/archive_files.py && python3 scripts/snapshot_pages.py && python3 scripts/detect_lang.py`. They keep the original file: no compression, no bookmarks written into `archive/`; see §5 and `to-do.md`.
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
- `scripts/archive_files.py` — downloads in parallel and checks the file's magic bytes. It stores the file **as downloaded**, then writes the backup fields. Idempotent. `--compress` (opt-in, lossy, 200 dpi) is not for `archive/`: the original must be kept.
- `scripts/snapshot_pages.py` — saves `snapshot: true` entries (CAPM alerts, Sehati articles) as PDF with headless Chromium (Playwright), menus hidden. `archive_files.py` skips these entries.
- `scripts/sharepoint_list.py` — lists every file in the sante.gov.ma document libraries through the anonymous SharePoint REST API (`/_api/web/GetList(...)/items`), keeps documents that are not a `url`/`mirrors` of the catalogue nor in `data/sharepoint_skipped.txt` (`url | reason`, the files reviewed and left out). The library `Title` field gives real titles (full official titles for legal texts). Step 0 finds every sub-site with `GetSubwebsFilteredForCurrentUser` (226 webs in Dec. 2026; `/_api/web/webs` answers 401); `--list-webs` prints them.
- `search.md` — the search methods, their yield, dead ends, and the checklist for the next search.
- `scripts/wayback_harvest.py` — Wayback CDX query for the MSPS domains → candidate list; `--import` merges the chosen ones with a Wayback mirror.
- `scripts/detect_lang.py` — fills `lang` from the share of Arabic vs Latin letters (text layer → OCR of pages 1–2 → title).
- `scripts/add_bookmarks.py` — builds a PDF outline from the PDF's own "Sommaire/Table des matières" (offset auto-detected). With `--catalogue` it refuses `--write` (archive files stay original). `enhance_pdf.py` reuses its TOC parser.
- `scripts/import_local.py` — imports personal PDFs from a manifest (`attach_to`, new entry, or `skip`). Skips sha256 duplicates.
- `scripts/extract_links.py` — one saved sante.gov.ma HTML page → JSONL (older manual path; `crawl_sources.py` does this now).
- `hooks/generate_pages.py` — MkDocs hook. At build time it turns the YAML into virtual pages (`documents/<id>.md`, `themes/<theme>.md`, `annees.md`, `tous.md`). It holds the `THEMES` and `LANGS` tables.
- `mkdocs.yml` — site config, nav, theme, plugins, `hooks:` entry.
- `docs/` — hand-written pages (`index.md`, `centre-de-sante.md`, `liens-officiels.md`, `recherche-avancee.md`, `contribuer.md`, `tags.md`) and assets. No PDFs here.
  - `centre-de-sante.md` = **"Le centre de santé en pratique"**: a hub page for the GP, by activity of a level-1 centre (vaccination, nutrition, PF, pregnancy, cancers, child, chronic diseases, TB, STI/HIV, notifiable diseases, medicines, SIS), linking the documents and stating the key rules (e.g. arrêté 2519-05: 4 prenatal visits). Links must use real ids (the strict build checks them).
- `scripts/make_compact.py` — **compressed copy** for a local backup: per file, the smallest of the original, a lossless pikepdf rewrite (pixel-identical, same text) and a 200-dpi Ghostscript rewrite kept only if ≥ 15 % smaller, same page count and min PSNR ≥ 32 dB on sampled pages. Writes `build/compact/<theme>/` + `compact-report[-<theme>].tsv`. `--theme`, `--only`.
- `scripts/enhance_pdf.py` — **interactive copy** for browsing and RAG: OCR of scans (`ocrmypdf --skip-text -l fra+ara`), then bookmarks by the first method that works (own outline unless weak → printed TOC with page offset checked by precision ≥ 0.6, else titles located in reading order → TOC without page numbers → legal headings Titre/Chapitre/Section/Article and الباب/الفصل/الفرع/المادة → large-font headings), a top bookmark "Accueil" (→ the TOC page, else p. 1), a « Accueil » FreeText button + GoTo link on every page (no Print flag: on screen only), bookmarks panel open. Writes `build/interactive/<theme>/<id>.pdf` + `interactive-report[-<theme>].tsv`. `--catalogue`, `--theme`, `--only`, `--no-ocr`, `--ocr-budget <min>`.
- `.github/workflows/bundles.yml` — on demand (Actions → "Build the backup and interactive bundles"): one release `bundles-<date>-<n>`, then per theme (matrix, sparse checkout) runs both scripts and uploads `compact-<theme>.zip`, `interactive-<theme>.zip` and the two reports as Release assets (< 2 GiB each; zip split at 1900 MB). OCR stops starting after 240 min so a job fits GitHub's 6 h limit.
- `build/` — local output of the two scripts, gitignored.
- `scripts/ia_upload.py` — **second home for the originals:** one archive.org item per document, `msps-maroc-<id>`. For the 224 modified backups it downloads the original again and accepts it by checksum or, when unavailable, page count; otherwise it uploads the GitHub copy. Uploads are capped at 25 attempts per run, with a 60-second pause after success. Spam/rate-limit rejection pauses all uploads; transient errors wait 7 days; known-invalid PDFs are not retried daily. Emails and configured keys are redacted in exception output. Writes `data/ia_items.tsv` and `data/ia_errors.tsv`.
- `scripts/wayback_save.py` — a Wayback capture of each document's official address: checks CDX first, else asks Save Page Now (SPN2, authenticated, up to 4 jobs). Ordinary failed addresses are retried after 7 days, at most 3 times. A `blocked-user` response is saved as an account-wide pause; later runs continue CDX checks but send no more capture requests until support resolves it. Set the `__account__` row status to `unblocked` to resume.
- `data/ia_items.tsv`, `data/ia_errors.tsv`, `data/wayback_saved.tsv` — workflow state, committed to `main` by the bot. The hook reads the success tables for the Internet Archive and Wayback buttons and export fields. Do not edit state by hand except to clear the documented account pause after support resolves it; remove an individual permanent-error row only after correcting that file.
- `scripts/commit_state.sh` — commits one or more state files to `main` from a workflow (takes the latest `main`, puts the saved state on top, retries the push).
- `.github/workflows/ia-originals.yml` — every day 02:41 UTC and on demand (input `limit`): sparse checkout jobs run the uploader and Wayback capture, commit state, then redeploy Pages. Upload job is capped at 25 attempts per run and uses `IA_ACCESS_KEY` / `IA_SECRET_KEY`.
- `.github/workflows/ia-snapshot.yml` — zips the repo to an archive.org item and asks the Wayback Machine to save the main pages (see §5).

## 5. Rules For Editing This Code
- **Three versions of each document (owner, 2026-12-19).**
  1. **Original, for printing:** the file in `archive/` is the original, byte for byte. Back up new files with `archive_files.py` (no `--compress`) and never run `add_bookmarks.py --write` or any rewrite on `archive/`.
  2. **Compressed original, for a local backup:** `make_compact.py` → Release asset `compact-<theme>.zip`.
  3. **Interactive copy, for smart browsing and later RAG:** `enhance_pdf.py` (bookmarks from the TOC, « Accueil » button on every page, OCR) → Release asset `interactive-<theme>.zip`.
  - Versions 2 and 3 are **never committed**: they are rebuilt from version 1, and rewriting a committed file only grows the repo (git keeps the old blob).
  - **The original has two homes (owner, 2026-12-19):** `archive/` (GitHub) and one Internet Archive item per document (`ia-originals.yml`). Two independent institutions fail for different reasons; together with the owner's local copy that is the 3-2-1 rule. One item per **document**, not per theme: a complaint disables a whole item.
  - **Archive.org throttling (2026-12-22):** the latest uploader run completed green but logged 332 spam/rate-limit rejections, 6 upload timeouts, and one PDF syntax rejection. The upload workflow now caps attempts, pauses on an account-level rejection, stores sanitized failure state and does not retry known-invalid PDFs daily. The uploader email was present in the remote error text; future exception output redacts email addresses and repository keys.
  - **Wayback account block (2026-12-22):** 982/1,671 official addresses already have captures; the remaining state includes 519 `blocked-user` and 170 HTTP 503 failures. SPN2 must not be retried while blocked. The workflow stores an account pause marker and still checks CDX when due; contact Internet Archive support before setting its status to `unblocked`.
  - **Current release:** [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1) contains the compact and interactive theme ZIPs; document pages link to their theme's two bundles.
  - **The 224 modified backups stay as they are in git; their originals go to the Internet Archive only.** Measured 2026-12-19: 213 can be downloaded again (115 equal to `original_sha256`, 98 same page count), together **1.85 GB**: committing them would take the repo from 2.3 to ~4.2 GB. The 11 not found are TODO lines in `manual-assistance.txt` (7 were uploaded by the owner and have no official address).
- **Root stays clean:** PDFs go in `archive/<theme>/`, never at the repo root, never in `docs/`.
- **Every document must have a backup in `archive/`** and keep both buttons. Never delete a backup because the official link died: that is exactly when it's needed.
- **Posters, images and web pages count** (owner, 2026-12-16): collect them too. Web pages get `snapshot: true`; never save raw HTML as a backup.
- **MSPS-only.** Before adding a document, check that MSPS or one of its bodies is the author. Set `publisher` for bodies other than the ministry itself: `CAPM (MSPS)`, `MSPS (Sehati)`.
- **Legal texts** get `legal: true`, theme `reglementation`, and a type from `LEGAL_TYPES`. The page shows the tag "Texte juridique".
- **Arabic version of a text = its own entry** (`lang: ar`), titled with the official Arabic title followed by a short French gloss: `مرسوم رقم 2.05.735 … (Décret n° 2-05-735 du 18 juillet 2005 … — version arabe)`, so a French search finds it. Same file under several names (`.doc` + `.pdf`, copies in several libraries) → one entry + `mirrors`. A repealed text gets `superseded_by` its replacement (loi 10-94 → 131-13) and a `note`.
- **No duplicate files (owner's rule, 2026-12-16).** Same document twice (same `original_sha256`, or same pages and text) → keep one entry, put the other URL in `mirrors`, delete the other file, and turn the other entry into `duplicate_of: <kept id>` (keeps `id, title, year, theme, type, source, url` only). Its page then just redirects to the kept one (links already shared keep working), it is left out of every list, and the scripts skip it. `import_local.py` already drops byte-identical uploads.
- **New version of a document → keep every version (owner's rule).** Add the new edition as its own entry and set `superseded_by: <new id>` on the previous one (chains allowed: 2014 → 2018 → 2023 → 2025). At build time the newest gets the tag **Dernière version** and a "Versions de ce document" table; every older one gets **Ancienne version**, a warning box with a link to the newest, and "(ancienne version)" after its title in all lists. Never delete an old version.
  - A version = the same document re-issued (new edition, corrected file, updated calendar). Not a version: yearly series (Santé en chiffres, comptes nationaux, toxicovigilance reports, bulletins), separate volumes (ENPSF), other formats of the same edition (A5 vs full) — those stay separate entries without `superseded_by`.
  - Same title in two entries is the hint: compare checksum, page count, creation/modification dates and text (a corrected file can differ on one page only, e.g. the child-TB guide, p. 50).
- **`affiche: true` = a document designed to be printed** (poster, leaflet, one-page sheet or flowchart to pin up or hand out). It adds the tag **Affiche**, a printer icon in every list, a "Format" row on the page, and the list page `affiches.md`. `make_catalogue.py` sets it on its own for the types "Affiche / Dépliant" and "Logigramme"; set it by hand on any other printable sheet (one-page CAT, protocol, calendar…). Not for: multi-page reports, regional lists/tables, web-page snapshots, legal texts.
- **`guides2print: true` = the GP's desk set (owner, 2026-12-19).** A guide a médecin généraliste in a centre de santé (ESSP) uses directly: consultation protocols and flowcharts, screening, vaccination, level-1 filières de soins matrices, CAPM conduites à tenir, notifiable diseases, death certificate, essential-medicines list. It adds the tag **Guides2print**, a stethoscope icon in lists, a "Usage" row, and the page `guides2print.md` (by theme, with page counts: fill `pages`). Not for: hospital/specialist guides, strategies, reports, admin texts, public posters. **Only the newest version carries it** (the build asserts this): when a new edition arrives, move the flag to it.
- **Image maps:** some sante.gov.ma pages link their files from a clickable map (`<area href>`, e.g. Centres-Antirabique.aspx). The crawler reads those too; check new titles, as the `title` attribute is sometimes wrong or the href broken.
- **Need the owner's help → `manual-assistance.txt`.** When a file can't be fetched from here (dead server, web.archive.org blocked, login wall), add a `TODO | <id or task> | <what> | <url(s)>` line there instead of giving up; its first line is the how-to-search guide (Wayback Machine / Internet Archive) for the owner. When the owner uploads the file, back it up, then change the line to `DONE <date>`. Never delete lines.
- **Internet Archive snapshot of the whole repo:** `.github/workflows/ia-snapshot.yml` zips the repo and uploads it to archive.org (item `msps-data-maroc-snapshot-<date>`) every 3 months (1 Jan/Apr/Jul/Oct) and on demand (Actions → Run workflow). It also asks the Wayback Machine to capture the wiki's main pages. It uses the repository secrets `IA_ACCESS_KEY` and `IA_SECRET_KEY` (owner's keys from archive.org/account/s3.php, added 2026-12-19; never write a key into a file). The GitHub proxy of Claude's sandbox refuses `/actions/` API paths, so the owner presses Run workflow. After each big batch, run it by hand. Note each snapshot's archive.org address as a `DONE` line in `manual-assistance.txt`. The manual way (README → "Second backup on the Internet Archive") still works.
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
  - SharePoint list views (`AllItems.aspx`) and `/_api/web/webs`, `/sites/Ar/_api` (401), `/_api/search/query` (500). The REST API per library works without login, and `GetSubwebsFilteredForCurrentUser` lists the sub-sites (`search.md` §2).
  - `web.archive.org` — every request (CDX index and downloads) is reset, from curl and from WebFetch. The network policy is unrestricted, so it is the far side. `archive.org` itself (item search, `/download/`, `/wayback/available`) works.
  - Search archive.org items: `https://archive.org/advancedsearch.php?q=...&output=json` (found the 2001 PAL guide).
- **Search engines:** the `site:` operator is ignored by the agent's WebSearch; `allowed_domains=["sante.gov.ma"]` works.
- **Odd but real URLs:** `/Publications/Bullten_pidmiologique/…` is the site's own spelling. Keep URLs containing `&`.
- **URL encoding:** `quote(unquote(url))` prevents the same file being listed twice. Don't remove it.
- **Auto-classification is a guess.** Regex order matters (first match wins). Sehati and CAPM entries were checked by hand; legal and agent entries were not.
- **Language detection** is a heuristic: about 18 image-only files fell back to the title's script.
- **SharePoint oddities:** sub-site paths have spaces and accents (`urllib.parse.quote` them); one file (`Decret_indemnite_garde.pdf`) was copied into 65 sub-site libraries by a site template; several Arabic AMO texts have a broken text layer (glyphs mapped to the wrong letters), so their titles come from OCR (`tesseract -l ara`, `OMP_THREAD_LIMIT=1`, else it times out).
- **Backup links point to `main`** (`REPO` in the hook). Before merge, the GitHub-copy buttons 404. That's normal.
- **224 older backups are not the original:** 139 were gs-compressed (lossy, `compressed: true`) and 115 had bookmarks written in (`bookmarks_added: true`). Git history holds the original of only 1; 118 keep `original_sha256`, 106 have no checksum of the original. Their originals are re-downloaded by `ia_upload.py` and stored on the Internet Archive, not in git (§5).
- **archive.org shows the uploading account's email** in each item's public metadata (`uploader`). Settled 2026-12-19: the owner's account uses an email without their name, and its keys are the secrets; never put the owner's email in a file or request.
- **Compression of these files saves little** (26-file sample, 2026-12-19): lossless rewrite = 96 % of the bytes, best of lossless and 200 dpi = 87 %; big scans even grow ×1.4–1.8 under Ghostscript. `/prepress` changed the text or pixels of 6 files in 26, so `make_compact.py` checks every lossy result by rendering. The interactive copy found bookmarks for 45 of 80 random PDFs (no OCR), 97 % on the right page; scans need the OCR (dahir 65-00: 173 bookmarks after OCR). Run tesseract with `OMP_THREAD_LIMIT=1`.
- **Bookmarks** are right ~90 % of the time. Scans and the CAPM journal mostly get none (no readable TOC).
- **Repo size:** the archive is **2.5 GB**; GitHub counts the repo at ~2.3 GB, below the recommended 5 GB. The owner's safest-free choice is plain git, never Git LFS. When it nears 4.5 GB, new document files go to the Internet Archive and Release assets only (TRAJECTORY T020). A push is capped at 2 GB, so large batches must be split.
- **tesseract must be installed** before `detect_lang.py`: without it, scans fall back to the title's script. `catdoc`/`xls2csv` read old `.doc`/`.xls` legal texts. Ghostscript is needed for `make_compact.py` and `--compress`.
- **Material for MkDocs is EOL on 2027-05-05** (successor: Zensical). Versions are pinned.

## 7. Current State
- **1696 documents (1707 entries, 11 merged duplicates), all backed up in `archive/` (2.5 GB; every file is in the repo, the largest under 90 MB)**; 40 are marked as old versions; 133 are labelled **Affiche**; 84 are labelled **Guides2print** (~4,700 pages); 469 legal texts; 475 extra addresses in `mirrors`. Languages: 1315 fr, 273 ar, 104 fr+ar, 4 en.
  - By method (details in `search.md`): ≈ 880 from the crawl of `relevant-website.txt`, 690 from the SharePoint REST API (572 + 118), 104 from AI web search, 26 owner uploads, 2 from the Internet Archive, 5 HCP/Carte Sanitaire.
  - 271 web pages saved as PDF: 249 Sehati articles and practical-info sheets, 20 CAPM alerts, 2 Carte Sanitaire pages.
  - 116 CAPM documents (53 issues of *Revue Toxicologie Maroc*, conduites à tenir, vigilance forms, alerts).
- **SharePoint batch (2026-12-19):** the whole sante.gov.ma file store (6,809 files) read via the REST API → 572 new: 107 legal texts (titles from the library `Title` field), PNLAT TB registers and forms, PCIME modules 1–7 + algorithms 2008–2009, *Bulletin épidémiologique* n° 1–56 (1990–2003), INH bulletins 1–7, ENPSF 2011/2018 reports, epidemic procedures (Ebola, H1N1, Zika, COVID, Mpox), Hajj leaflets 2023–2026, the 2026 death-certificate model, 2025 measles weekly reports. 6 new Guides2print (PCIE algorithms, micronutrients manual, death-certificate pocket sheet 2019 and model 2026, COVID ambulatory protocol 2021). The 1,150 files reviewed and left out are in `data/sharepoint_skipped.txt`.
- **Second SharePoint pass (2026-12-19), all 226 sub-sites** (the first pass saw 11): 3,678 files, 1,232 not in the catalogue → 807 left out (press reviews, tenders, H1N1 site lists, template copies…), 222 more addresses as `mirrors` (incl. the 31 *dossier santé publique* fiches), **118 new documents stored untouched**: 111 legal texts (48 Arabic versions of AMO, RAMED, organ and blood texts; arrêté **2519-05** on pregnancy follow-up FR + AR; training institutes; health professions; environment and water laws; circulars on hospital waste and blood transfusion), the CMPV pharmacovigilance form (Guides2print), Carte sanitaire definitions, an AMO FAQ for professionals, the 2008-2012 sector strategy (FR + AR), a 2009 flu bulletin. Arrêté 683-95 (notifiable diseases) is now Guides2print.
- **Field lessons (owner's internship report, 2025, not stored):** what a CS1 GP uses daily → the hub page `centre-de-sante.md`. Still missing from MSPS sites: the blank SIS registers and monthly report forms (only PNLAT's exist), arrêté 2822-97.
- **Version groups so far:** rabies-centre lists 2022 → 2023 (12 regions); vaccination-centre lists (Jan. 2025, several uploads); vaccination manual 2015 → 2016; ENPSF 2018 main report 2019 → 2nd edition; Santé en chiffres 2021 (two files); MERS poster → updated procedure; TB algorithms (undated → Jan 2020 final); vaccination calendar 2014 → 2018 → 2023 → 2025; certification guide 2019 → 2021; death-certificate form → A4 text version; paediatric emergency guide 2018 → 2019; child-TB guide July → Nov 2020; Global Fund procedures 2019 → 2021; COVID procedures Nov 2020 → Jan 2021; LNME 2017 → 2019.
- **Unchecked guesses:** the 2025 "Centre de santé de vaccination" lists are titled neutrally (purpose not confirmed); theme/type of SharePoint entries were set by hand from the first page, but titles of scans come from OCR.
- **Internet Archive progress (2026-12-22):** 192/1,696 originals uploaded (128 original, 52 redownloaded-pages, 11 redownloaded, 1 GitHub copy). The Dec. 22 run added 82, but hit an account spam block; stop-and-backoff handling is in the workflow, pending account support. Wayback: 982/1,671 captures; `manual-assistance.txt` records the support steps and the 11 originals still not found.
- **Completed external snapshots:** repo ZIP at [msps-data-maroc-snapshot-2026-12-20](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20); compact/interactive release at [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1). Issue #20 is closed; issue #15 keeps RAG deferred.
- **Next up:** contact Internet Archive support about the account-level upload and Save Page Now blocks; only clear the workflow's pause markers once resolved. Continue the original uploads and Wayback work afterward; see [`manual-assistance.txt`](manual-assistance.txt) and `TRAJECTORY.md`.

## Finding more documents
→ **[`search.md`](search.md)**: the six methods (crawl, SharePoint REST API, agent web search, owner files, Internet Archive, other official sites) with their yield, the search operators, the unreachable targets and the checklist. Every new source site still goes into `relevant-website.txt`.

## 8. Update Protocol (Verbatim)
> **For the AI Assistant:** When asked to "Update CONTEXT.md":
> 1. Re-run Phase 0 — check for new or changed `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` / `.github/` files, merge what's new, and re-run Phase 3 so each of them still points to `CONTEXT.md`.
> 2. Re-scan the tree, manifests, and `.github/workflows/` for drift.
> 3. Read our recent conversation for new decisions, fragile bits discovered, or shifted goals.
> 4. Refresh the `_Last synced_` line with today's date and current commit SHA.
> 5. Rewrite — do not append. One clean source of truth. Preserve still-true content, revise the rest.
> 6. Keep §1 and §2 in plain English. Keep the file under ~200 lines.
