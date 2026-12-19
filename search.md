# search.md — how we found the documents

_Last updated: 2026-12-19. Linked from [CONTEXT.md](CONTEXT.md). Update this file after every search: what you tried, what it gave, what failed._

The catalogue (`data/documents.yml`) was built with the methods below, ranked by yield. The **`source`** field of each entry says which method found it, so these counts can be recomputed at any time:

```bash
python3 -c "import yaml,collections; d=yaml.safe_load(open('data/documents.yml'))['documents']; print(collections.Counter(x['source'] for x in d).most_common())"
```

| # | Method | Tool | Documents found | `source` value(s) |
|---|---|---|---|---|
| 1 | Crawl the pages listed in `relevant-website.txt` | `scripts/crawl_sources.py` | ≈ 880 | `Réglementation`, `Sehati — articles`, `Guides & Manuels`, `Etudes & Enquêtes`, `CAPM — …`, `Surveillance Epidémiologique`, `Centres antirabiques`, … |
| 2 | Read the whole sante.gov.ma file store through its SharePoint REST API | `scripts/sharepoint_list.py` | **572** new + 153 other addresses of known files (2026-12-19) | `Bibliothèque SharePoint sante.gov.ma (API)` |
| 3 | Web search by an AI agent (search operators) | agent WebSearch | 104 | `Recherche web (agent IA)` |
| 4 | The owner's own files | `scripts/import_local.py` | 26 | `Fichier personnel` |
| 5 | Internet Archive (Wayback Machine, archive.org) | `scripts/wayback_harvest.py`, by hand | 2 | `Internet Archive (archive.org)`, `from_wayback:` field |
| 6 | Other official sites, by hand (HCP, Carte Sanitaire) | browser + Playwright | 5 | `HCP — Population & démographie`, `Carte Sanitaire` |

---

## 1. Crawl the known pages (`crawl_sources.py`)

- **What:** every page in `relevant-website.txt` (sante.gov.ma Publications, Programmes, Réglementation, Centres antirabiques; CAPM; Sehati) is fetched, its `<a href>` **and `<area href>`** links (image maps) to files are collected, new URLs are merged by `make_catalogue.py` with a guessed theme and type.
- **Run:** `python3 scripts/crawl_sources.py` (sites not checked for 6 months) · `--all` · `--only capm` · `--dry-run`.
- **Yield:** the bulk of the catalogue: 255 legal texts, 249 Sehati articles (saved as PDF by `snapshot_pages.py`), the CAPM journal (53 issues), guides, surveys, bulletins.
- **Limit:** it only sees files that a page links. On sante.gov.ma most files are linked from nowhere (see method 2).
- **Last run:** 2026-12-19 (`--all --dry-run`): 7 new links → 2 legal texts added, 4 Sehati links were dead HTML pages, 1 broken href on the Fès-Meknès map.

## 2. The SharePoint REST API of sante.gov.ma (`sharepoint_list.py`) — best yield per hour

sante.gov.ma runs on SharePoint 2013, and its REST API answers **without login**. It lists every document library and every file in it, linked from a page or not.

```text
GET https://www.sante.gov.ma/<web>/_api/web/lists                       → the libraries of a sub-site
GET https://www.sante.gov.ma/<web>/_api/web/GetList('<library root>')/items?$select=FileRef,Title,Created&$top=500
    → 500 files per page, next page in "odata.nextLink"
Header: Accept: application/json;odata=nometadata
```

- **Run:** `python3 scripts/sharepoint_list.py` → `data/sharepoint_candidates.jsonl` (files that are neither a `url` nor a `mirrors` entry of the catalogue, nor in `data/sharepoint_skipped.txt`).
- **The `Title` field is gold:** the site editors typed a description there. For legal texts it is the full official title ("Arrêté du ministre de la santé n° 2518-05 du 5 septembre 2005 fixant la liste des maladies graves…"), far better than the file name `2518-05.pdf`.
- **Run of 2026-12-19:** 11 sub-sites, 50 libraries, **6,809 files** (2,367 PDF; the rest mostly images). 2,455 were documents, of which 578 were already in the catalogue and **1,877 were not**. Review funnel:
  1. 546 left out by file name/path: tenders, terms of reference (TDR), CVs, speeches, press releases, programmes of events, recruitment, waters/cosmetics/pesticides administration.
  2. 553 more left out after reading the names and paths by hand (same reasons).
  3. 777 downloaded (2.1 GB). Exact duplicates removed: by checksum (sha256) and by text fingerprint (page count + text of the first 3 pages and the last page). 693 unique files were left.
  4. 693 read one by one (first page, text or OCR for 199 scans): 52 out of scope (WHO/CNOPS documents, recruitment, events, tenders), 69 the same document as another file (same text in another layout, Hajj leaflets re-uploaded each year…: 19 of a catalogue entry, 50 of a new one) turned into `mirrors`. With the 84 exact duplicates, that is **153 extra addresses** recorded as `mirrors`.
  5. **572 added**: 107 legal texts (AMO, ordres professionnels, staff statutes, medicine prices), 27 PNLAT TB registers and forms, PCIME modules 1–7 and algorithms (2008–2009), Bulletin épidémiologique n° 1–56 (1990–2003), INH bulletins 1–7, Santé en chiffres copies, ENPSF 2018 and 2011 reports, Ebola/H1N1/Zika/COVID/Mpox procedures, the 2023 rabies-centre lists (they supersede the 2022 ones), the January 2025 vaccination-centre lists, 2025 weekly measles reports, Hajj leaflets 2023–2026, the 2026 death-certificate model and order.
  6. The **1,150 files left out** are listed in `data/sharepoint_skipped.txt` (`url | reason`: 544 automatic name filter, 553 manual name review, 53 read and out of scope), so the next run only proposes what is really new.
- **Dead ends (2026-12-19):** `/_api/web/webs` → 401 (sub-sites must be listed by hand: `WEBS` in the script) · Arabic site `/sites/Ar/_api` → 401 (its pages are public: `sites/Ar/Publications/Pages/Dossiers.aspx` had 4 PDFs, all known) · `/_api/search/query` → 500 · `robots.txt`, `sitemap.xml` → 404.

## 3. Web search by an AI agent

- **How:** give the agent the list of `known_urls` (every `url` in the YAML). Ask for JSONL `{title,url,year,source,source_page,note}`, each URL checked with `curl -I` (200 + the right content type), `auth-` stripped, **MSPS authorship only**. Merge with `make_catalogue.py`, then `archive_files.py`.
- **Operators** (Google/Bing; the agent's WebSearch ignores `site:`, use `allowed_domains=["sante.gov.ma"]` instead):
  - `guide site:sante.gov.ma/Documents/ filetype:pdf`
  - `* site:sante.gov.ma filetype:pdf`, with `*` ∈ `guide`, `CAT`, `PEC`, `"prise en charge"`, `référentiel`, `protocole`, `"professionnels de santé"`, `"à l'usage des professionnels de la santé"`
  - by year: `site:sante.gov.ma/Documents/2025/`
  - Arabic: `دليل site:sante.gov.ma filetype:pdf`, `مذكرة وزارية`
- **Useful places found this way:** `/Publications/Programmes/` fiches, the `/Documents/AAAA/MM/` folders, `/Medicaments/Guides/`, the DELM and DPRF pages.
- **Yield:** 102 documents in the first agent run (Dec. 2026), 4 more on 2026-12-19 (search for GP guides: TB algorithms final 2020, PNPCC 2010-2019 summary, 2 circulars). Most hits are now already known. Since method 2 exists, use web search mainly for **other MSPS sites** and for files deleted from sante.gov.ma.

## 4. The owner's own files

- `python3 scripts/import_local.py manifest.yml --root <folder>` (manifest format in `docs/contribuer.md`). It drops files byte-identical to a known one.
- 26 documents. Zips checked on 2026-12-17: 44 files, 43 already known (same sha256 or same pages and text), 1 new.

## 5. Internet Archive

- **Wayback Machine:** `python3 scripts/wayback_harvest.py` lists every file the Wayback Machine saved on the MSPS domains that the catalogue lacks → `data/wayback_candidates.jsonl`. **web.archive.org is blocked from Claude's cloud sandbox** (connection reset): run it on the owner's computer or in a GitHub Action. `archive_files.py` falls back to a Wayback `mirrors` copy when the official link is dead (this saved *Comptes nationaux de la santé 2010*).
- **archive.org search** (`archive.org/advancedsearch.php`, reachable from the sandbox): found the 2001 PAL guide.
- Files the owner must fetch by hand go into `manual-assistance.txt`.

## 6. Other official sites, by hand

- **HCP** (hcp.ma, population denominators): 3 files (RGPH 2024). `/file/<n>/` links have no extension: check with `file`.
- **Carte Sanitaire** (cartesanitaire.sante.gov.ma): unreachable from the sandbox; the owner saves the pages, Playwright turns them into PDF (`snapshot: true`). 2 pages so far.

---

## Unreachable or useless (don't retry blindly)

| Target | Result (2026-12-19) |
|---|---|
| `drh.sante.gov.ma` (DRH circulars) | no answer from the sandbox |
| `web.archive.org` | connection reset from the sandbox (works from a normal computer) |
| `cartesanitaire.sante.gov.ma` | no answer from the sandbox |
| Subdomains found in certificate logs (crt.sh): `av.`, `dmpeservices.`, `surveil.sdgripal.sante.gov.ma` | no answer |
| Common Crawl index | no answer |
| `guides2print.com/.ma/.org/.net/.fr` | not a website (502): "Guides2print" is our own label, not a source |
| sante.gov.ma `robots.txt` / `sitemap.xml` / search API | 404 / 404 / 500 |

## Connectors

None is needed: `curl` and web search reach everything that is reachable. Cloud-browser connectors (e.g. TinyFish, Apify) might reach web.archive.org, but the owner's own computer does that for free.

## Checklist for the next search

1. `python3 scripts/crawl_sources.py --all --dry-run` (method 1).
2. `python3 scripts/sharepoint_list.py`, review `data/sharepoint_candidates.jsonl`, add what fits, append the rest to `data/sharepoint_skipped.txt` with a reason (method 2).
3. A short web search for new MSPS sites or programmes (method 3).
4. De-duplicate (sha256, then page count + text) before adding; same text at another address → `mirrors`; new edition → `superseded_by` on the old one.
5. `archive_files.py` (needs `gs`: without Ghostscript nothing is compressed), `detect_lang.py` (needs `tesseract`), `add_bookmarks.py --write --catalogue`, fill `pages`, `mkdocs build --strict`.
6. Add a dated line to this file, refresh CONTEXT.md §7.
