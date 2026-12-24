# search.md — how we found the documents

_Last updated: 2026-12-24. Linked from [CONTEXT.md](CONTEXT.md). Update this file after every search: what you tried, what it gave, what failed._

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
| 7 | Field sources and gap audit: what a GP actually uses | reading + `scripts/coverage.py` | gave the leads for arrêté 2519-05, the pharmacovigilance form and the hub page | (none: the documents found keep the `source` of the method that fetched them) |
| 8 | **Partner databases where the ministry deposits its own files** (WHO NCD CCS, WHO CPCD) | Playwright (grid search) + checksum/text de-duplication | **23** new + 22 other addresses of known files (2026-12-24) | `Base OMS NCD CCS (documents déposés par le Maroc)`, `Base OMS CPCD (politiques et plans nationaux)` |

---

## 1. Crawl the known pages (`crawl_sources.py`)

- **What:** every page in `relevant-website.txt` (sante.gov.ma Publications, Programmes, Réglementation, Centres antirabiques; CAPM; Sehati) is fetched, its `<a href>` **and `<area href>`** links (image maps) to files are collected, new URLs are merged by `make_catalogue.py` with a guessed theme and type.
- **Run:** `python3 scripts/crawl_sources.py` (sites not checked for 6 months) · `--all` · `--only capm` · `--dry-run`.
- **Yield:** the bulk of the catalogue: 255 legal texts, 249 Sehati articles (saved as PDF by `snapshot_pages.py`), the CAPM journal (53 issues), guides, surveys, bulletins.
- **Limit:** it only sees files that a page links. On sante.gov.ma most files are linked from nowhere (see method 2).
- **Last run:** 2026-12-19 (`--all --dry-run`): 7 new links → 2 legal texts added, 4 Sehati links were dead HTML pages, 1 broken href on the Fès-Meknès map.
- **Run of 2026-12-24** (`--all --dry-run`): 2 new links → the **Guide national de la lutte antituberculeuse, 2e édition 2025** (218 p., uploaded 22 Dec. 2026, Guides2print); the Fès-Meknès href is still broken (`https://documents/les%20centres/…`, a typo on the MSPS page; we hold the right file, `centres-antirabiques-fes-meknes`). Ignore it.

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
- **Third run, 2026-12-24:** 226 sub-sites, 3,681 document files, **2 not in the catalogue**: the 2025 TB guide (also found by method 1) and a copy of law 28-00 in `/Reglementation/dechets/` (same 56 pages → `mirrors`). sante.gov.ma is now fully read: from here on, this run only shows what was uploaded since the last one.
- **Dead ends (2026-12-19):** `/_api/web/webs` → 401 (use `GetSubwebsFilteredForCurrentUser`, above) · Arabic site `/sites/Ar/_api` → 401 (its pages are public: `sites/Ar/Publications/Pages/Dossiers.aspx` had 4 PDFs, all known) · `/_api/search/query` → 500 · `robots.txt`, `sitemap.xml` → 404.

## 3. Web search by an AI agent

- **How:** give the agent the list of `known_urls` (every `url` in the YAML). Ask for JSONL `{title,url,year,source,source_page,note}`, each URL checked with `curl -I` (200 + the right content type), `auth-` stripped, **MSPS authorship only**. Merge with `make_catalogue.py`, then `archive_files.py`.
- **Operators: what works with the agent's WebSearch (tested 2026-12-24).**

  | Operator | Effect | Use instead |
  |---|---|---|
  | `site:`, `inurl:`, `intitle:`, `filetype:` | **ignored** (the tool says so) | the `allowed_domains` parameter |
  | `"exact phrase"` | ignored; quoting the full ministry name even made results worse (French and Senegalese ministries) | 3–6 plain keywords |
  | `allowed_domains=["sante.gov.ma"]` | **the only real filter**: 10/10 results on the domain | one domain per search |
  | `blocked_domains=[…]` | works (removes a domain) | to drop has-sante.fr, ansm.sante.fr when they swamp a topic |

  - The query is read for its **meaning**, not matched word for word: short, specific keywords beat long strings. Search a concept's **neighbours** too: the HTA material is filed under "risque cardiovasculaire", diarrhoea under PCIME, anaemia under the Programme national de nutrition.
  - Without `allowed_domains`, a topic search ("guide transfusion", "AMMPS bonnes pratiques", "rage Institut Pasteur") brings back France, Belgium, Senegal, Lebanon: nothing Moroccan.
  - With a partner domain (`extranet.who.int`, `unicef.org`, `morocco.unfpa.org`, `applications.emro.who.int`) the same short query finds the ministry's files that sante.gov.ma does not have (method 8).
  - **Owner's browser + pasted links (2026-12-24):** the owner runs the query in their own Google and pastes the result page's links into the conversation; Claude keeps the file addresses and drops Google's own links (help, sign-in, maps, filters). `filetype:pdf OR filetype:docx site:santejeunes.ma/` (`OR` in capitals) gave 2 result pages and **12 files that the agent's WebSearch had not listed**. Google's operator reference: [Affiner les recherches Google](https://support.google.com/websearch/answer/2466433?hl=fr) (answer 181196, sometimes linked, is the accessibility page). Google's *Tools → any time* filter (`tbs=qdr:y`, `qdr:m`) shows what a site added in the last year or month.
  - The operators below still work in a normal browser (Google/Bing) for the owner: `guide site:sante.gov.ma/Documents/ filetype:pdf` · `* site:sante.gov.ma filetype:pdf` with `*` ∈ `guide`, `CAT`, `PEC`, `"prise en charge"`, `référentiel`, `protocole`, `"à l'usage des professionnels de la santé"` · by year `site:sante.gov.ma/Documents/2025/` · Arabic `دليل site:sante.gov.ma filetype:pdf`, `مذكرة وزارية`.
- **Useful places found this way:** `/Publications/Programmes/` fiches, the `/Documents/AAAA/MM/` folders, `/Medicaments/Guides/`, the DELM and DPRF pages.
- **Yield:** 102 documents in the first agent run (Dec. 2026), 4 more on 2026-12-19 (search for GP guides: TB algorithms final 2020, PNPCC 2010-2019 summary, 2 circulars). Most hits are now already known. Since method 2 exists, use web search mainly for **other MSPS sites**, **partner domains** (method 8) and files deleted from sante.gov.ma.
- **2026-12-24:** 6 gap searches on sante.gov.ma (anaemia, brucellosis/bilharzia, diarrhoea, growth charts, COPD/asthma, sterilisation): 60 results, 21 distinct files, **all 21 already in the catalogue**. sante.gov.ma is exhausted by method 2; web search on it now only confirms coverage.

## 4. The owner's own files

- `python3 scripts/import_local.py manifest.yml --root <folder>` (manifest format in `docs/contribuer.md`). It drops files byte-identical to a known one.
- 26 documents. Zips checked on 2026-12-17: 44 files, 43 already known (same sha256 or same pages and text), 1 new.

## 5. Internet Archive

- **Wayback Machine:** `python3 scripts/wayback_harvest.py` lists every file the Wayback Machine saved on the MSPS domains that the catalogue lacks → `data/wayback_candidates.jsonl`. **web.archive.org is blocked from Claude's cloud sandbox** (connection reset): run it on the owner's computer or in a GitHub Action. `archive_files.py` falls back to a Wayback `mirrors` copy when the official link is dead (this saved *Comptes nationaux de la santé 2010*).
- **archive.org search** (`archive.org/advancedsearch.php`, reachable from the sandbox): found the 2001 PAL guide.
- Files the owner must fetch by hand go into `manual-assistance.txt`.

## 6. Other official sites, by hand

- **HCP** (hcp.ma, population denominators; answers from the sandbox): 20 files. The downloads page `https://www.hcp.ma/downloads/RGPH-2024_t22752.html` lists every RGPH 2024 file (79): population légale, **population et ménages par douar** (the rural catchment area of a health centre, with the distance to the health centre), indicators by commune (Excel), note de synthèse, fiche démographie, elderly people, disability. Also the 2024-2060 projections, the 2009-2010 mortality table and the ENF 2025 family survey (fertility, contraception). Section pages (`Sante-et-personnes-a-besoins-specifiques_r589.html`, `Mortalite-et-esperance-de-vie_r559.html`, `Naissances-et-fecondite_r554.html`, `Vieillissement-de-la-population_r569.html`) link the articles; each article links its `/file/<n>/` or `/attachment/<n>/` files. Those links have no extension and come as `application/octet-stream`: `archive_files.py` now tells PDF, RTF and Excel/Word apart by content. Left out: economy (CEE), housing, transport, migration, regional notes, slides, and the 459 MB provincial atlas (too big for git, link only).
- **Carte Sanitaire** (cartesanitaire.sante.gov.ma): unreachable from the sandbox **and from GitHub's runners** (probe workflow, 2026-12-24): it seems to answer only from Morocco. Two pages came from the owner's saved copies (Playwright turns them into PDF, `snapshot: true`); the other 11 pages and their `ws/*.ashx` JSON were requested from the owner's PC session (method 9) on 2026-12-24.
  - **Its data, without the site (2026-12-24):**
    - **data.gov.ma** has the Ministry's own Carte sanitaire tables as Excel (licence ODbL): the list of the 3,248 primary-care facilities (ESSP) by region, province, commune and category, the 184 public hospitals, the private sector's national counts, for end 2025, 2024 and 2022 (hospitals also 2020), plus a 2011 list of health centres and a 2013 private-care table. 12 files added, theme statistiques. Find them with the CKAN API: `https://data.gov.ma/data/api/3/action/package_search?fq=organization:ministere-de-la-sante&rows=200` (8 datasets; the resource URLs download directly; resources are sometimes filed in the wrong dataset, so read each file's sheet). Nothing on staff, beds or equipment there.
    - **Common Crawl** holds the site's server-rendered *Fiches sur l'offre de soins* (staff by network, beds, heavy equipment, coverage ratios). `index.commoncrawl.org` gives no answer from here, but `data.commoncrawl.org` serves byte ranges: `python3 scripts/commoncrawl.py lookup hits.tsv 'ma,gov,sante,cartesanitaire)/' CC-MAIN-2023-14 …` (binary search in each crawl's `cluster.idx`, then the CDX block), then `… fetch hits.tsv outdir/` (the WARC record of each capture). Of 118 crawls (2015-2026): 397 records, nothing after 2023-09-28, no `.js` or `ws/*.ashx`. 7 pages added as PDF (`snapshot: true`, url = the identical Wayback capture): national fiches 2017, 2019, 2020, 2021; regional fiche Guelmim-Oued Noun 2022; provincial fiche Taroudant 2019; the 2021 *À propos* page with the official definitions of each kind of facility (CSR-1/2, CSU-1/2, CRSR, CDTMR, LSP, hospital categories). The dashboard pages are empty shells (figures loaded by JavaScript). Left out: a one-page 2012 map legend (no maps). Works for any site Wayback cannot give us.
    - **From the owner's PC (method 9), 2026-12-24:** the PC session opened the 13 dashboard pages of 2025, printed each to PDF (first screen only: the charts and tables are interactive) and saved the web services each page calls: `ws_situation`, `ws_chiffres_cles`, `ws_liste_region` / `ws_liste_province` / `ws_liste_etab` (GeoJSON), `ws_ds_reg_csv`, `ws_ds_prov_csv`, `ws_ds_cs_csv`, `ws_etab_ressp`, `ws_etab_plat_tech`, `ws_equip_biom`, `ws_rh_med_csv`, `ws_rh_paramed_csv`, `ws_prive_medecin_csv`, `ws_prive_clinique_csv`, `ws_indicateur_csv`. They hold the full 2025 tables (every facility with its staff by specialty, beds, operating theatres, radiology, heavy equipment; private doctors by specialty; ratios by region and province for 2019, 2020, 2021, 2024): counts only, no person's name. A second batch the same day added 9 pages and 6 tables (`ws_etab_csv`: all 3,773 public facilities geolocated; `ws_ds_com_csv`: commune → health centre; `ws_rh_administratif_csv`, `ws_rh_technique_csv`; `ws_moy_mob`: ambulances and SMUR; `ws_prive_csv`: private offices, pharmacies, labs by circonscription). Kept as served, in one zip: `carte-sanitaire-donnees-detaillees-2025` (46 files, 8.0 MB). The index and *À propos* prints were already in the catalogue (same figures).
    - Not obtainable even from Morocco (2026-12-24): the regional and provincial fiches. The page `agregat_2025.html` loads `../js/agregat/start.js`, which answers 404, and the fiche addresses in `agregat.min.js` (`/ftnrd?p_idniveau=4&p_idreg=…`, `/ftnrd?p_idniveau=3&p_iddel=…`) answer 404 too. The tables above hold the same figures; filter them by region or province.

- **The State's AI tools** (AI Marketplace of the Ministry of AI, Digital Transition and Administrative Reform, https://ai.mmsp.gov.ma/, read 2026-12-24; the page lists 10 tools and marks which are open in its own `availableServices` list):
  - **Open:** *Bulletin Officiel Search* (https://bo.ai.mmsp.gov.ma, AI search in the Bulletin officiel: use it to confirm a legal text's number, date and BO issue before adding it); *Idarati AI* (https://chatbot.idarati.ma, administrative procedures: a lead to the Ministry's procedures and their official forms).
  - **« Bientôt disponible »:** *Legal AI* (https://legal.ai.mmsp.gov.ma, general legal assistant: issue #33, the laws every GP must know), *Adala Search* (https://adala.ai.mmsp.gov.ma, semantic search in Adala), the public-service legal assistant and search (`chat.bdj` / `search.bdj.mmsp.gov.ma`), Sovereign OCR, Entrepreneur AI.
  - **How:** by hand, in a browser. These are web apps that call an API tied to a citizen session, not something to script from the sandbox. **An AI answer is a lead, never a source:** every text or form it names is checked against the official copy (BO, Adala, sante.gov.ma, idarati.ma) before it enters the catalogue. Ready prompts (French and Arabic) are in issues #33 (Legal AI) and #35 (AI tools, Idarati). Re-check the marketplace for Legal AI and Adala Search: issue #35.

---

## 7. Field sources: ask what the GP uses

- **Method:** read a real account of work in a centre de santé (here the owner's 3rd-year immersion internship report, CSU level 1, 2025; **not stored in the repo, and no names published**) and list every text, register, form and guide it cites. Then look each one up in the catalogue, and search for the missing ones with methods 2 and 3.
- **Yield (2026-12-19):** the hub page `docs/centre-de-sante.md`; arrêté **2519-05** (pregnancy follow-up: 4 prenatal visits, 3 after delivery) and the **pharmacovigilance form** found in the SharePoint libraries; arrêté 683-95 (notifiable diseases) made Guides2print. Not found anywhere: the blank SIS registers and monthly report forms (only PNLAT's are online), arrêté 2822-97.
- **Why it works:** it searches by *need* rather than by *site*, so it finds gaps that crawling never reveals. Repeat it with other field sources (a CS2 or hospital report, a résidanat programme).
- **Gap audit (2026-12-24): `python3 scripts/coverage.py`.** It counts the documents on 54 GP topics (accent-blind stems in titles and ids) and prints those with 0–1. `python3 scripts/coverage.py <url|words> …` says whether a lead is already known (url, mirrors or title words): run it **before** downloading anything.
  - Gaps on 2026-12-24: anaemia, bilharzia, COPD, brucellosis, whooping cough, growth, diarrhoea/dehydration, sickle cell/thalassaemia, sterilisation (0); depression, malnutrition (1).
  - **Limit:** it reads titles only. Several gaps are covered *inside* broader guides (diarrhoea and zinc in the PCIME guide, iron supplementation in the Programme national de nutrition, growth charts in the carnet de santé de l'enfant). A full-text index (the RAG issue) would close this blind spot.

## 8. Partner databases: where the ministry deposits its own files

Some MSPS documents exist **only** on a partner's server, because the ministry uploaded them there for a WHO survey or a plan review. Two WHO databases hold the most:

| Database | Link | How to list Morocco | File address |
|---|---|---|---|
| **WHO NCD Document Repository** (NCD Country Capacity Survey) | https://extranet.who.int/ncdccs/documents/Db | type `Morocco` in the grid's search box (Enter); then the same in the **Archives** tab (older survey rounds). In the French view (`db.aspx?lang=fr`) the country column says `Maroc`: search `Maroc` there | `https://extranet.who.int/ncdccs/Data/MAR_<section>_<file name>` (laws: `Morocco_Law_…`) |
| **WHO Country Planning Cycle Database** (CPCD: national policies, strategies, plans) | Morocco's page: https://extranet.who.int/cpcd/national-health-policy-strategy-and-plan/countries/mor/planning-cycles (tab *All plans* for the full list) | read the page: its file links are plain HTML (`curl` works) | `https://extranet.who.int/cpcd/sites/default/files/public_file_repository/MAR_Morocco_<title>_<year>.pdf` |

- **The NCD grid is an ASP.NET page** (DevExpress): `curl` only gets the first page (Afghanistan, Albania). Drive it with Playwright, as in this sketch:

  ```js
  await page.goto('https://extranet.who.int/ncdccs/documents/Db', { waitUntil: 'networkidle' });
  await page.fill('#ctl00_MainContent_ReportsGrid_DXSE_I', 'Morocco'); await page.press('#ctl00_MainContent_ReportsGrid_DXSE_I', 'Enter');
  // collect a[href*="/Data/"] with their row text, click the pager's next button, repeat
  ```
- **Two tabs, one URL.** *Actuel* (current) and *Archives* are switched by JavaScript: the address does not change, so a script must click the tab, wait for the callback, then search. Archives held 11 more Moroccan files (2015 and 2017 rounds) that the current tab does not show. Selecting Morocco on the map, or in the *Pays* list, filters the same way. (Found thanks to the owner, who looked at the page.)
- **Section codes in NCD file names:** `A3` laws · `B3` NCD strategy · `B4` cardiovascular · `B5` cancer · `B6` diabetes · `B8` oral health · `B9` eye health · `B12` addictions · `B14` nutrition · `B17` physical activity · `B18` tobacco · `D1` guidelines (`D1aia` cardiovascular, `D1aib` diabetes, `D1aic` cancer, `D1bia`/`D1bib` addiction). `s21`/`S23` = the survey round.
- **Run of 2026-12-24:** 48 Moroccan files →
  - 22 were other addresses of catalogue files → `mirrors`: 10 byte-identical, 6 the same text in another layout, 2 neighbouring versions (88 vs 80 p., ~70 % same text), 4 other copies of the same law or plan;
  - 4 left out: a 1977 customs-tax dahir (finance), a food-labelling decree (agriculture/ONSSA), a 2017-2021 salt/sugar/fat action plan marked **DRAFT**, WHO's own *NCD targets* sheet;
  - **22 added** (ALD 6 and the *guide MNT* were found by web search the same morning): RBPM **ALD 6** (type 2 diabetes, 2013), **ALD 9** (type 1 diabetes, 2011), **ALD 39** (cervical cancer 2014, breast cancer protocol 2015); the HTA diagnostic algorithm (2017); diabetes screening and insulin flowcharts; three HTA/cardiovascular-risk posters for professionals; the physical-activity guide for professionals (2021); the *guide MNT* for ESSP staff (2016); plans for diabetes (2013), cardiovascular diseases (2018), eye diseases (Santé 2025), oral health (2015-2025), tobacco, healthy lifestyle; tobacco law 46-02 (AR) and decrees 2-17-642 (FR + AR) and 2-21-235.
  - **Archives tab (11 files, read the same day):** 5 added (HTA follow-up and treatment-adjustment flowcharts, March 2017; cardiovascular strategic plan, horizon 2015; DELM/WHO orientation paper on alcohol; English version of the cancer plan 2010-2019); 3 copies → mirrors (PNPCC summary, the "finalised" diabetes plan, the oral-health strategy validated on 12 Nov. 2014 as `.xps`); 3 left out (two WHO target sheets, the same draft salt plan).
  - CPCD (Morocco's page, 5 files): the **Stratégie nationale de financement de la santé (April 2021)**, 37 p., 53 MB; the **English versions** of the TB 2024-2030 and HIV 2023 strategic plans (the French originals are in the catalogue; the TB one says it is a machine translation, revised); Plan santé 2025 = a file we hold; the *Nouveau modèle de développement* (royal commission, not MSPS) left out.
  - All of them carry the tag **Base OMS NCD CCS** (derived from the url or a mirror, `hooks/generate_pages.py`, `_oms_ncdccs`), and the export field `oms_ncdccs`.
- **De-duplication used** (scratch script, same rule as method 2): sha256 against `sha256`/`original_sha256`, then 4-word shingles, `|A∩B| / min(|A|,|B|)`, on the first 4 pages + the last page of every catalogue file (1,191 texts). ≥ 0.9 with the same page count = same document; 0.6–0.9 = another layout or version (look at both); low = read the first page. Scans and images: OCR (`tesseract -l fra/ara`) before deciding.
- **Lessons:**
  - **HTTP 200 is not a file.** WHO moved `countryplanningcycles/…/public_file_rep/` to `cpcd/…/public_file_repository/`; the old address answers 200 with an HTML page. Always check `file -b` (or the content type) before believing a download.
  - **A neighbour's URL reveals the new pattern.** The new CPCD path came from a search result about the Comoros, not about Morocco.
  - **The RBPM/ALD series has more to find.** MSPS and ANAM wrote RBPMs for the long-term illnesses (ALD, arrêté 2518-05). We now hold ALD 6, 9, 14, 39 (×2), nephrotic syndrome and glomerulonephritis. The other ALDs are on neither sante.gov.ma nor anam.ma: search WHO, the ANAM archive and Wayback for them.
- **Fondation Lalla Salma library (2026-12-24, from the owner's uploads):** https://www.contrelecancer.ma/fr/documents/ lists documents by category (registries, PNPCC, studies and guides, tobacco). Each document page links one file under `/site_media/uploaded_files/` (plain HTML, `curl` works). 27 files read: 12 added (registries 2004, 2008-2012, 2013-2017, 2018-2021; palliative-care guide 2018; IARC screening evaluation; tobacco-cessation clinics 2010; PNPCC study volumes 1-5), 7 mirrors (one file is named `pnpcc-2020-2029.pdf` but holds the 2010-2019 plan: always read the file, not its name), 8 left out (no ministry authorship). The owner's two uploads were byte-identical to the site's files, so they got the official address. A 22-page `Registre_2013-2017.pdf` is an excerpt of the full report: not added.
- **WHO NCD microdata repository (2026-12-24):** https://extranet.who.int/ncdsmicrodata/index.php/catalog?sk=morocco lists Morocco's 10 surveys run by the Ministry with WHO (STEPS 2017; GSHS 2006, 2010, 2016, Fès 2023; GYTS 2001, 2006, 2010, 2016; G-SHPPS Fès 2023). Each survey's *Related materials* page (plain HTML) links its files as `catalog/<n>/download/<k>`: no extension, served as `application/octet-stream`, so `archive_files.py` now names a backup from its first bytes. 42 files: 13 reports and fact sheets added; the STEPS report there is ours plus its annexes (283 p. vs 120) → mirror; questionnaires, codebooks and data tables left out. WHO's page `who.int/teams/noncommunicable-diseases/surveillance/data/morocco` loads its list by script (no links in its HTML, and a headless browser found none): use the microdata repository instead.
- **Other WHO and partner databases checked (2026-12-24):**

  | Database | Morocco | Result |
  |---|---|---|
  | WHO library of national AMR action plans (`who.int/teams/surveillance-prevention-control-AMR/…/library-of-national-action-plans`) | 1 plan | **added**: national strategic plan against AMR (Dec. 2018). The file link holds an HTML entity (`&#236;` = `ì`): decode it, then URL-encode it (`%C3%AC`) |
  | ICCP portal (`iccp-portal.org`, national cancer plans) | 4 files | **added**: Arabic version of the cancer plan 2020-2029; 2 copies → mirrors |
  | WHO MiNDbank (mental health policies and laws) | plan 2012-2016 listed by search engines | `extranet.who.int/mindbank/item/5067` → 404: the base seems offline; look for the plan elsewhere (*Lutte contre les troubles mentaux… et contre les toxicomanies, plan 2012-2016*) |
  | WHO GIFNA (formerly GINA: nutrition policies, `gifna.who.int/countries/MAR/policies`) | 25 policy records | Blazor app: `curl` gets an empty shell, a headless browser (wait ~20 s) renders the list; each record `…/policies/<n>` links its file. Most are in the catalogue already. **Read 2026-12-24:** led to ONSSA, below. Lead left: the *Plan d'action nutrition de la mère, du nouveau-né et de l'enfant 2016-2020* (record 24712, no file) and the 2025 school-catering *Référentiel 1* (santejeunes.ma: robot check, then 401 from here → PC session) |
  | ONSSA regulation pages (`onssa.gov.ma/reglementation/`, `/reglementation-transversale/`, `/produits-dorigine-vegetale/`) | 14 joint orders co-signed by the minister of Health | plain WordPress HTML; crawl the sub-pages and keep the PDFs whose title names *ministre de la santé*. **6 added** (salt iodisation 2029-96, 1486-09, 863-10; iron-folic-acid flour 441-19; nutrition labelling 281-16; medical surveillance of food handlers 983-13); 293-19 was in the catalogue already; the 7 others (pesticide and drug residues, contaminants, additives, cleaning products, perishable foods, approval codes) are technical food-safety rules, left out. Old `onssa.gov.ma/fr/images/…` addresses answer 503: use the `wp-content/uploads/Reglementation/…` ones |
  | CPCD Health Legislation Repository (`extranet.who.int/cpcd/health-legislation/`) | none | **dead end (2026-12-24):** Morocco's `…/countries/mor/legislation-repository` and `…/legislative-instruments` say *No results found*; the base lists 47 countries, Morocco not among them; the CPCD *Global repository* gives no Moroccan row either |
  | NITAG Resource Centre (vaccination advisory groups) | nothing Moroccan | — |

- **WHO maternal, newborn, child and adolescent policy repository (2026-12-24):** the files Morocco deposited (`platform.who.int/docs/default-source/mca-documents/…/mar-…`). List them through the site's Sitefinity API: `https://platform.who.int/api/default/documents?$filter=startswith(UrlName,'mar-')&$select=Title,UrlName,Url,LastModified,TotalSize&$top=100&$skip=0` (at most 100 per page; `Url` cannot be filtered, `UrlName` can). 74 Moroccan files: **22 added** (pregnancy follow-up manual 2021, family-planning decision tool 2011, DIU trainer's guide 2015, essential mother-newborn care 2018 and package 2019, PCIE 2015 modules and posters, parents' class 2019, nutrition recommendations for under-5s 2019, breast and cervical screening provider guide 2020, Espaces Santé Jeunes manual 2020, school-health strategy 2011, violence guide, IST syndromic algorithms 2012, full Plan Santé 2025, three circulars on free prenatal tests, delivery and HIV screening in pregnancy…), 23 → mirrors, the rest WHO-only or not ministry. The same API on `www.who.int` (`$filter=contains(Title,'Morocco')`) gave the WHO-AIMS mental-health report (2006) and 2 mirrors.
- **WHO EMRO library (2026-12-24):** files are numbered `https://applications.emro.who.int/dsaf/libcat/EMRDOC_<n>_<FR|EN|AR>.pdf`; n = 1–1500 scanned in three languages (4-byte range requests, 24 in parallel): files exist only below 251; Moroccan ones are 6, 12, 13, 94, 116, 117 (PCIME 2004, 2006, 2012 and the 2005 child-health situation analysis). The language suffix is not always right (94_EN is French).
- **Editions found this way (rule: `superseded_by` on the old one, Guides2print moves to the newest):** pregnancy follow-up 2011 → 2021; screening guide 2011 → 2020; healthy-child algorithm 2009 → 2012; PCIME algorithm 2009 and the 2004/2006/2012/2015 PCIME files → PCIE 2016 (`prise-en-charge-integree-de-lenfant`, year fixed from its imprint); the seven 2008 PCIME modules → 2015 modules; *Classe des mères* 2016 → *Classe des parents* 2019. Also fixed: the 2023 *Guide de planification familiale* is the *Critères de recevabilité PF 2019* (official file name), and the essential-medicines list is dated by its circular (22 Jan. 2020).
- **Seen but not added (no ministry name or logo in the file):** pregnancy decision trees, a pre-eclampsia guide, post-abortion recommendations, all deposited by Morocco with WHO. Look for an official copy.
- **Other partner hosts worth a search** (`allowed_domains`): `unicef.org` (`/morocco/media/<n>/file/…`: ENPSF 2018 copy, surveys), `morocco.unfpa.org` (mostly UNFPA's own reports and TDRs), `applications.emro.who.int` (WHO profiles, not ministry files), `andp.unescwa.org`, `extranet.who.int/uhcpartnership` (UHC Partnership: CSV export of WHO support to Morocco, which names ministry work in progress).

### AMMPS databases: HTML pages exported as data (2026-12-24)
The AMMPS site offers no file for its databases, but each one is plain server-rendered HTML, 20 rows a page (`?page=N`), and the « Voir détail » boxes (prices, AMM status, presentation, RCP link) are already in the page, so **one request per page** gets everything; robots.txt allows it. `scripts/ammps_export.py` does it politely (1.5 s between pages, retries) and writes JSON (with a `meta` block: source, date, pages, empty pages) plus a CSV for Excel. First run: *Liste marocaine des médicaments* 498 pages → 9,954 presentations; *Médicaments retirés* 73 pages → 869 (same number as the « Retiré du Marché » rows of the main list, a free cross-check); *Vaccins libérés* 9 pages → 179 lot certificates, all from 2023. The generics directory (RMMG) is one JS page: it stays with the owner's userscript (`scripts/userscripts/`). Re-run every few months: prices and status change.

## Watch list: guides announced but not yet published

Terms of reference (TDR) for consultants, posted by the ministry on tanmia.ma and by partners, announce guides **before** they exist. The TDRs themselves are out of scope (tenders); the guides they announce are leads. Check method 1–2 runs for these titles:

- PNLS: national HIV guide (2025) and a revision of the HIV treatment protocol;
- PNLAT: TB–diabetes guide; guide for community TB activities;
- Addictions: programme management guide (2026);
- WHO UHC Partnership (ongoing): an updated primary health care national strategy, with regional action plans (GST).
- Mental health (named in ministry documents, not found on 2026-12-24): national mental-health plan 2023-2030, suicide-prevention strategy 2023-2030, a plan for child and adolescent mental health, the mhGAP adaptation;
- A national STI guide (the newest ministry source is the 2012 DELM slides with the revised syndromic algorithms) and the revised HTA reference document announced in the NCD plan.

## Unreachable or useless (don't retry blindly)

| Target | Result (2026-12-19) |
|---|---|
| `drh.sante.gov.ma` (DRH circulars) | no answer from the sandbox |
| `web.archive.org` | connection reset from the sandbox (works from a normal computer) |
| `cartesanitaire.sante.gov.ma` | no answer from the sandbox, nor from GitHub's runners (Azure, 2026-12-24 probe): it seems to answer only Moroccan connections, so it is fetched from the owner's own computer |
| Subdomains found in certificate logs (crt.sh): `av.`, `dmpeservices.`, `surveil.sdgripal.sante.gov.ma` | no answer |
| Common Crawl index server `index.commoncrawl.org` | no answer: use `data.commoncrawl.org` with range requests instead (`scripts/commoncrawl.py`; HEAD requests get 403) |
| `inh.ma` | 403 only with curl's default User-Agent: send a browser User-Agent (`archive_files.py` does). Bulletins `?page_id=103`; documents `?page_id=148`: 15 files read on 2026-12-24, **12 added** (sampling manuals, TB microscopy, culture and drug-susceptibility manuals, water analyses, lab metrology, construction and supervision guides, glossary, emergency manual, strategic plan 2017-2021), 2 already in the catalogue, the internal quality manual left out |
| `pdf.usaid.gov`, `andp.unescwa.org`, UNICEF Morocco listing pages | 502 / 403 / 404 (UNICEF's `/morocco/etudes-et-rapports` works: 11 reports, none by the ministry) |
| `guides2print.com/.ma/.org/.net/.fr` | not a website (502): "Guides2print" is our own label, not a source |
| sante.gov.ma `robots.txt` / `sitemap.xml` / search API | 404 / 404 / 500 |
| Arabic site `sante.gov.ma/sites/Ar/_api` | 401; its Guides page is filled by JavaScript (1,576 links, all communiqués, no files) |
| Institutes' own sites (2026-12-24): `pasteur.ma`, `cnts.ma`, `ammps.sante.gov.ma`, `dmp.sante.gov.ma`, `ensp.ac.ma`, `ispits.sante.gov.ma`, `has.ma` | no answer from the sandbox |
| Faculty sites (2026-12-24): `fmp.um5.ac.ma`, `fmpo.ump.ma`, `www.uir.ac.ma`, `fms.um6p.ma`; `fmpl.uiz.ac.ma` 403 | no answer from the sandbox. From the owner's PC (method 9, same day): Rabat, Oujda and UIR open (Oujda's *formation continue* page and UIR's *Executive Education* page added to *Liens officiels*); Laâyoune 403 there too; `ww2.fmp-usmba.ac.ma` and `fmpt.uae.ac.ma` do not exist: use `www.fmp-usmba.ac.ma` and `fmpt.ac.ma/website/`, which answer from here. `fmpc.ac.ma`, `fmpm.uca.ma`, `fmpa.uiz.ac.ma`, `um6ss.ma`, `uiass.ma`, `um6p.ma`, `ueuromed.org`, `upm.ac.ma` answer |
| `santejeunes.ma` (Ministry youth-health site) | a bot check (« One moment, please… », HTTP 200 with a reload script) then 401, for the sandbox **and the owner's PC** (command line and automated Chrome, 2026-12-24); a 200 from it is that check page, not the file. **Common Crawl works around it** (`scripts/commoncrawl.py lookup … 'ma,santejeunes)/'` over 75 crawls): 4,224 captures, of which 11 PDFs (5 complete → added; 2 cut at the crawl's size limit; the rest bot-check pages: a capture's `mime-detected` must be `application/pdf`) and the 7 library pages (`/biblio-doc-adm/`, `/docs-reglementation/`, `/docs-strategie/`, `/docs-normalisation/`, `/doc-formation/`, `/docs-educatifs-didactiques/`, `/etudes-recherches/`; take a capture over ~15 kB, smaller ones are the bot check), which give the site's whole inventory. The files themselves sit behind a download button that Common Crawl did not follow: 39 left for a download by hand (`manual-assistance.txt`). Google's `filetype:pdf OR filetype:docx site:santejeunes.ma/` cannot be fetched by script; WebSearch with `allowed_domains` lists only part of it |
| `extranet.who.int/ncdccs/Data/` (directory listing) | 403: list files through the grid (method 8) |
| Old WHO CPCD links `extranet.who.int/countryplanningcycles/…/public_file_rep/…` | 200 but an HTML page: use `/cpcd/…/public_file_repository/` |

## 9. The owner's computer: sites that answer only from Morocco, and local folders

- **Why:** some Moroccan sites give no answer to the cloud sandbox nor to GitHub's runners (Carte Sanitaire, several faculty and CHU sites, drh.sante.gov.ma). From a Moroccan connection they open.
- **How (2026-12-24):** the owner runs a Claude session on their PC (Claude desktop app with Remote Control, Claude in Chrome). Once the owner has allowed this cloud session to reach it (a one-time card on a trusted device), send it a request with `send_message`: the exact URL, the document title, the file name, and what to save (PDF of the page once its figures have loaded — headless Chrome `--print-to-pdf --virtual-time-budget=20000` works — and the JSON of each `ws/*.ashx` call). It saves into one dedicated folder and zips it; the owner drags the zip into the cloud conversation. Its limits: opening pages and saving files; logging in, forms, installing software or pushing to GitHub need the owner's OK there.
- **Local folders:** the same session can inventory a folder of the owner's (here `OneDrive edu`): it keeps official documents only, drops every file whose sha256 is already a `sha256`/`original_sha256` of the public `data/documents.yml` (raw GitHub URL of the working branch), and copies the rest out with an inventory TSV (name, path, size, pages, sha256, title, why official). Then add them with `scripts/import_local.py` (method 4).
- **Result of the first OneDrive pass (2026-12-24):** 49,984 files listed, 56 candidates sent in 7 zips. Triage here, in this order: sha256 against the catalogue (0 identical), then text shingles (`dedupe/sim.py`; **set `OMP_THREAD_LIMIT=1` before any tesseract run**, or parallel OCR jobs slow to minutes per page), then the sha256 of each close match against `data/ia_items.tsv`. Outcome: 17 files were byte for byte the originals already on archive.org (duplicates); **4 were originals found nowhere else** (archive/ held a modified copy, archive.org only the GitHub copy): they replaced the modified copies; 13 new documents added (Ramadan diabetes circular 2026, RAA guide 2026, Ministry review n° 2, the first version of the neuro-cardiovascular emergency pathways, the Arabic GRH guide, laws 33-21, 08-12 AR, 65-00 AR, decrees 2-15-447 AR, 2-21-640/641 FR, 2-26-342, order 827-12); the rest skipped: duplicates in another layout (same law from the Ministry's legal database or another body's compilation), extracts, an unofficial retyped text, compilations, and 6 texts of other ministries (Higher Education orders, food-safety law 28-07). A file name can reveal a mislabelled mirror: the OneDrive copy of the emergency pathways was the March 2023 file listed as a « mirror » of the 2023-2024 edition, though it is the earlier version.
- `list_computer_folders` returned no folder (2026-12-24): a folder attach was not offered to the cloud session, so messages are the channel.

## Connectors

None is needed: `curl` and web search reach everything that is reachable. Cloud-browser connectors (e.g. TinyFish, Apify) might reach web.archive.org, but the owner's own computer does that for free.

## Checklist for the next search

1. `python3 scripts/crawl_sources.py --all --dry-run` (method 1).
2. `python3 scripts/sharepoint_list.py`, review `data/sharepoint_candidates.jsonl`, add what fits, append the rest to `data/sharepoint_skipped.txt` with a reason (method 2).
3. `python3 scripts/coverage.py` for the gaps, then a short web search with `allowed_domains` (no operators: method 3) for those gaps and for new MSPS sites or programmes.
3b. Re-read the WHO NCD grid for `Morocco` (method 8) and compare with the 48 files of 2026-12-24; check the watch list.
4. `python3 scripts/coverage.py <url>` for each lead, then de-duplicate (sha256, then page count + text) before adding; same text at another address → `mirrors`; new edition → `superseded_by` on the old one.
5. `archive_files.py` (stores the **original**, untouched: owner's rule, see `to-do.md`), `detect_lang.py` (needs `tesseract`), fill `pages`, `mkdocs build --strict`. Don't compress, and don't write bookmarks into `archive/`.
6. Sites that answer only from Morocco, and the owner's local folders: a request to the owner's PC session (method 9).
7. Add a dated line to this file, refresh CONTEXT.md §7.
