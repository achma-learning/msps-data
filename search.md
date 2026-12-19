# search.md — how we found the documents

_Last updated: 2026-12-19. Linked from [CONTEXT.md](CONTEXT.md). Update this file after every search: what you tried, what it gave, what failed._

The catalogue (`data/documents.yml`) was built with the methods below, ranked by yield. The **`source`** field of each entry says which method found it, so these counts can be recomputed at any time:

```bash
python3 -c "import yaml,collections; d=yaml.safe_load(open('data/documents.yml'))['documents']; print(collections.Counter(x['source'] for x in d).most_common())"
```

| # | Method | Tool | Documents found | `source` value(s) |
|---|---|---|---|---|
| 1 | Crawl the pages listed in `relevant-website.txt` | `scripts/crawl_sources.py` | ≈ 880 | `Réglementation`, `Sehati — articles`, `Guides & Manuels`, `Etudes & Enquêtes`, `CAPM — …`, `Surveillance Epidémiologique`, `Centres antirabiques`, … |
| 2 | Read the whole sante.gov.ma file store through its SharePoint REST API | `scripts/sharepoint_list.py` | **690** new (572 + 118) + 375 other addresses of known files (2026-12-19) | `Bibliothèque SharePoint sante.gov.ma (API)` |
| 3 | Web search by an AI agent (search operators) | agent WebSearch | 104 | `Recherche web (agent IA)` |
| 4 | The owner's own files | `scripts/import_local.py` | 26 | `Fichier personnel` |
| 5 | Internet Archive (Wayback Machine, archive.org) | `scripts/wayback_harvest.py`, by hand | 2 | `Internet Archive (archive.org)`, `from_wayback:` field |
| 6 | Other official sites, by hand (HCP, Carte Sanitaire) | browser + Playwright | 5 | `HCP — Population & démographie`, `Carte Sanitaire` |
| 7 | Field sources: what a GP actually uses (internship report, 2025) | reading + targeted search | gave the leads for arrêté 2519-05, the pharmacovigilance form and the hub page | (none: the documents found keep the `source` of the method that fetched them) |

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
GET https://www.sante.gov.ma/<web>/_api/web/GetSubwebsFilteredForCurrentUser(nWebTemplateFilter=-1,nConfigurationFilter=0)?$select=ServerRelativeUrl
    → the sub-sites of <web> (walk it from "" down: 226 webs)
GET https://www.sante.gov.ma/<web>/_api/web/lists                       → the libraries of a sub-site
GET https://www.sante.gov.ma/<web>/_api/web/GetList('<library root>')/items?$select=FileRef,Title,Created&$top=500
    → 500 files per page, next page in "odata.nextLink"
Header: Accept: application/json;odata=nometadata
```

- **Run:** `python3 scripts/sharepoint_list.py` (`--list-webs` only prints the sub-sites) → `data/sharepoint_candidates.jsonl` (files that are neither a `url` nor a `mirrors` entry of the catalogue, nor in `data/sharepoint_skipped.txt`).
- **The `Title` field is gold:** the site editors typed a description there. For legal texts it is the full official title ("Arrêté du ministre de la santé n° 2518-05 du 5 septembre 2005 fixant la liste des maladies graves…"), far better than the file name `2518-05.pdf`.
- **Run of 2026-12-19:** 11 sub-sites, 50 libraries, **6,809 files** (2,367 PDF; the rest mostly images). 2,455 were documents, of which 578 were already in the catalogue and **1,877 were not**. Review funnel:
  1. 546 left out by file name/path: tenders, terms of reference (TDR), CVs, speeches, press releases, programmes of events, recruitment, waters/cosmetics/pesticides administration.
  2. 553 more left out after reading the names and paths by hand (same reasons).
  3. 777 downloaded (2.1 GB). Exact duplicates removed: by checksum (sha256) and by text fingerprint (page count + text of the first 3 pages and the last page). 693 unique files were left.
  4. 693 read one by one (first page, text or OCR for 199 scans): 52 out of scope (WHO/CNOPS documents, recruitment, events, tenders), 69 the same document as another file (same text in another layout, Hajj leaflets re-uploaded each year…: 19 of a catalogue entry, 50 of a new one) turned into `mirrors`. With the 84 exact duplicates, that is **153 extra addresses** recorded as `mirrors`.
  5. **572 added**: 107 legal texts (AMO, ordres professionnels, staff statutes, medicine prices), 27 PNLAT TB registers and forms, PCIME modules 1–7 and algorithms (2008–2009), Bulletin épidémiologique n° 1–56 (1990–2003), INH bulletins 1–7, Santé en chiffres copies, ENPSF 2018 and 2011 reports, Ebola/H1N1/Zika/COVID/Mpox procedures, the 2023 rabies-centre lists (they supersede the 2022 ones), the January 2025 vaccination-centre lists, 2025 weekly measles reports, Hajj leaflets 2023–2026, the 2026 death-certificate model and order.
  6. The **1,150 files left out** are listed in `data/sharepoint_skipped.txt` (`url | reason`: 544 automatic name filter, 553 manual name review, 53 read and out of scope), so the next run only proposes what is really new.
- **Second run, 2026-12-19, all 226 sub-sites.** The first run only knew 11 sub-sites (typed by hand). `GetSubwebsFilteredForCurrentUser` answers without login where `/_api/web/webs` gives 401, so the script now walks the whole tree (paths with spaces and accents must be URL-quoted). Funnel:
  1. 3,678 document files; **1,232 not in the catalogue**.
  2. 800 left out by name/path: press reviews (392), tenders (182), the 2009 H1N1 provincial vaccination-site lists (68), one decree copied into 65 sub-site libraries by a site template, NGO calls for projects, minister's speeches and activities, industry registration procedures.
  3. 432 downloaded (160 MB), 285 unique by sha256. 87 were byte-identical to a catalogue file (all 31 *dossier santé publique* programme fiches among them) → `mirrors`.
  4. The other files were matched by text (4-word shingles, `|A∩B| / min(|A|,|B|)`, only when both texts have ≥ 40 shingles, else near-empty `.doc` files score 1.0) and by law number (a scan and a typed copy of the same text share few shingles): 92 more copies of catalogue entries, 28 copies of new ones.
  5. Read by hand: 19 more were copies of catalogue texts (same number; annotated or `.doc` editions), 7 left out (contacts, staff lists, an internal note, a Global Fund call, a finance-ministry circular); **118 added, stored untouched** (owner's rule): 111 legal texts (48 Arabic versions: AMO decrees and arrêtés, RAMED, organ and blood donation; arrêté 2519-05 FR + AR; training institutes; health professions 1953–1996; environment and water laws; hospital-waste and transfusion circulars), the pharmacovigilance form, Carte sanitaire definitions and abbreviations, an AMO FAQ for professionals, the 2008-2012 sector strategy FR + AR, a 2009 flu bulletin.
  6. 222 more addresses as `mirrors`; 807 lines added to `data/sharepoint_skipped.txt`.
  - Text tools: `.doc` → `catdoc`; `.xls` → `xls2csv`; scans and Arabic files with a broken text layer → `tesseract -l ara` / `fra` with `OMP_THREAD_LIMIT=1` (in parallel it times out).
- **Dead ends (2026-12-19):** `/_api/web/webs` → 401 (use `GetSubwebsFilteredForCurrentUser`, above) · Arabic site `/sites/Ar/_api` → 401 (its pages are public: `sites/Ar/Publications/Pages/Dossiers.aspx` had 4 PDFs, all known) · `/_api/search/query` → 500 · `robots.txt`, `sitemap.xml` → 404.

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

## 7. Field sources: ask what the GP uses

- **Method:** read a real account of work in a centre de santé (here the owner's 3rd-year immersion internship report, CSU level 1, 2025; **not stored in the repo, and no names published**) and list every text, register, form and guide it cites. Then look each one up in the catalogue, and search for the missing ones with methods 2 and 3.
- **Yield (2026-12-19):** the hub page `docs/centre-de-sante.md`; arrêté **2519-05** (pregnancy follow-up: 4 prenatal visits, 3 after delivery) and the **pharmacovigilance form** found in the SharePoint libraries; arrêté 683-95 (notifiable diseases) made Guides2print. Not found anywhere: the blank SIS registers and monthly report forms (only PNLAT's are online), arrêté 2822-97.
- **Why it works:** it searches by *need* rather than by *site*, so it finds gaps that crawling never reveals. Repeat it with other field sources (a CS2 or hospital report, a résidanat programme).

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
3. A short web search for new MSPS sites or programmes (method 3), and for the gaps listed in method 7.
4. De-duplicate (sha256, then page count + text) before adding; same text at another address → `mirrors`; new edition → `superseded_by` on the old one.
5. `archive_files.py` (stores the **original**, untouched: owner's rule, see `to-do.md`), `detect_lang.py` (needs `tesseract`), fill `pages`, `mkdocs build --strict`. Don't compress, and don't write bookmarks into `archive/`.
6. Add a dated line to this file, refresh CONTEXT.md §7.
