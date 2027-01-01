# search.md — how we found the documents

_Last updated: 2027-01-01. Linked from [CONTEXT.md](CONTEXT.md). Update this file after every search: what you tried, what it gave, what failed._

The catalogue (`data/documents.yml`) was built with the methods below, ranked by yield. The **`source`** field of each entry says which method found it, so these counts can be recomputed at any time:

```bash
python3 -c "import yaml,collections; d=yaml.safe_load(open('data/documents.yml'))['documents']; print(collections.Counter(x['source'] for x in d).most_common())"
```

| # | Method | Tool | Documents found | `source` value(s) |
|---|---|---|---|---|
| 1 | Crawl the pages listed in `relevant-website.txt` | `scripts/crawl_sources.py` | ≈ 883 | `Réglementation`, `Sehati — articles`, `Guides & Manuels`, `Etudes & Enquêtes`, `CAPM — …`, `Surveillance Epidémiologique`, `Centres antirabiques`, … |
| 2 | Read the whole sante.gov.ma file store through its SharePoint REST API | `scripts/sharepoint_list.py` | **690** new (572 + 118) + 375 other addresses of known files (2026-12-19) | `Bibliothèque SharePoint sante.gov.ma (API)` |
| 3 | Web search by an AI agent (search operators) | agent WebSearch | 106 | `Recherche web (agent IA)` |
| 4 | The owner's own files | `scripts/import_local.py` | 26 | `Fichier personnel` |
| 5 | Internet Archive (Wayback Machine, archive.org) | `scripts/wayback_harvest.py` and the owner's PC session (inbox branch, PR #39, PR #43) | 2 + **23** (2026-12-25) + 16 still online, found through the Wayback list + **236** (PR #43, 2026-12-26) | `Internet Archive (archive.org)`, `santejeunes.ma (copie Wayback Machine)`, `from_wayback:` field |
| 6 | Other official sites, by hand (HCP, Carte Sanitaire, DRH, data.gov.ma) | browser + Playwright; the owner's PC for the Carte Sanitaire web services and drh.sante.gov.ma | 5 + **96** Carte Sanitaire 2025 fiches + **64** DRH files (2026-12-26) + **33** health files of other bodies on data.gov.ma (2026-12-30) | `HCP — Population & démographie`, `Carte Sanitaire`, `DRH — Circulaires`, `DRH — Publications`, `DRH — Bibliothèque`, `DRH — Annonces et CAP` |
| 7 | Field sources and gap audit: what a GP actually uses | reading + `scripts/coverage.py` | gave the leads for arrêté 2519-05, the pharmacovigilance form and the hub page | (none: the documents found keep the `source` of the method that fetched them) |
| 8 | **Partner databases where the ministry deposits its own files** (WHO NCD CCS, WHO CPCD) | Playwright (grid search) + checksum/text de-duplication | **23** new + 22 other addresses of known files (2026-12-24) | `Base OMS NCD CCS (documents déposés par le Maroc)`, `Base OMS CPCD (politiques et plans nationaux)` |
| 9 | The owner's computer, for sites that answer only from Morocco | Remote Control, then an inbox branch | counted in methods 4, 5 and 6 | (that of the method) |

## Research guide: start here (2027-01-01)

**What the wiki is for.** A second brain for health in Morocco: a place where an AI agent, or later a RAG, finds the right official document. So the work has two phases. **Explore in full depth now** (find, check and file everything relevant), **exploit later** (the owner's word for what gets built on the data: a smart search, the wiki as a guide and documentation, then an AI assistant, issue #15; not before the owner says so). A document that is not here, or that is here without its year, version and source, cannot be used later.

**Which methods brought us data.** Volume and usefulness are not the same thing. The last column counts the documents a GP keeps on the desk (*Guides2print*, 112 on 1 January 2027):

| Method | Documents | of which for the GP's desk | What to expect |
|---|---|---|---|
| Reading *Guides & Manuels* | 99 | **40** | the best page of all; new guides appear there first |
| Databases where the Ministry deposits files (WHO: NCD, MNCAH) | 49 | **16** | one in three is a working tool, often found nowhere else |
| Web search by an agent | 106 | **18** | good for leads and for sites we do not know yet |
| The owner's own files | 36 | **9** | what professionals really pass around; originals lost elsewhere |
| The SharePoint file list of sante.gov.ma | **691** | 5 | the archive: laws, registers, bulletins, old reports |
| Wayback Machine and Common Crawl (dead or emptied sites) | about 270 | 4 | the history; needs the owner's PC |
| The Ministry's law pages | 255 | 5 | the legal base |
| Adala and Bulletin Officiel Search | 42 | 0 | the newest laws and decrees, in Arabic first; needs the owner's PC |

**What made the difference, in order:**

1. **Read the list behind the page.** An API or a file list (SharePoint, CKAN, a site's own web service) shows what no page links. It gave the most files for the least work.
2. **Start from a need, not from a site.** Ask what a GP uses today, then look for it (method 7, `coverage.py`).
3. **Look where the Ministry deposits, not only where it publishes:** WHO, UNICEF, Adala, data.gov.ma.
4. **Search a family of words, in French and in Arabic** (next section).
5. **Change the door, not the lock.** A site that refuses one tool often answers another: WebFetch, a GitHub job, the owner's PC, an old copy. A robot check is a stop, not a door.
6. **Compare before you collect.** `coverage.py <address>` first: most finds are already here.
7. **Read before you file.** File names lie: the number, year and title come from the document itself.

**How to run an exploration:** choose the words (`search_words.py`) → ask the lists, then the web, in both languages → check each lead (`coverage.py`) → download, checksum, read → catalogue → write here what worked and what did not. **Stop** when two different methods only bring back what we already have.

**For an AI agent that uses the wiki:** start with `llms.txt` and `documents.json` on the site (page *Données*), take the newest edition (`version`, `latest_version`), prefer `guides2print` for a clinical question and `legal` for a right or a duty, widen the question with `data/search-words.yml`, and cite the document's page and its year.

## Limits and open problems at a glance (2026-12-30)

- **The wiki's own search box (2027-01-01):** it reads titles, notes and tags, not the PDFs, and knows no synonyms. No result there does not mean the wiki lacks the document: use `scripts/coverage.py` and the words of `data/search-words.yml`.

Read this before a new search. Details are in the sections named.

**Why a site gives no answer.** Look at the error first: there are two different walls. (Exact error texts and fixes: [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md).)

- **The session's own network settings:** `CONNECT tunnel failed, response 403`, "this session's network settings don't allow this host". The site is not the cause. The settings changed between sessions: on 2026-12-19 every host was allowed; on 2026-12-30 sante.gov.ma, archive.org, web.archive.org and others were refused. The owner can allow a host in the project's cloud environment. Until then: WebFetch, a GitHub Action, or the owner's computer.
- **The site itself:** connection reset, timeout, 401, or a robot check (« One moment, please… », status 200). We don't work around it. Morocco-only sites go through the owner's computer (method 9).

**Mistakes that looked like success:**

- A new source can visit one page only and report nothing new: `follow=` is compared with the link as written on the page, so a site that writes full addresses needs an optional host in the pattern. Check "page(s) visited" in the log after adding a source.
- A green job can hide a total refusal (archive.org from 24 to 31 December; that job now turns red): read the summary line.
- A list or an API answer with a round number of rows may be cut (Wayback lists need `limit=100000`).
- « Fully read » is true for one day only: 3 files appeared the day after a full read.
- A new file in `archive/` must be added to git before the unit tests, or `test_every_document_has_its_backup` fails.
- A one-off job gets its own workflow: never replace the weekly one, even on a branch.

**Still open:**

| Problem | Who or what can settle it | Item |
|---|---|---|
| archive.org refuses every upload since 24 December (283 of 2,405 documents there) | The owner's message to archive.org (issue #50) | T041, T049 |
| ALCS (alcs.ma): refused by the cloud session's network settings; WebFetch reads its pages, the owner's PC downloads its files. Reports 2018 and 2020 answer 404. Its journal articles stay links (publishers' copyright) | Links only here; snapshot of 2027-01-01 in the private `drh-sante-docs`. Worth a new snapshot when a yearly report appears | T082 |
| ENSP and ISPITS don't load, even in the owner's browser | 11 documents recovered from Common Crawl (2026-12-30); the Wayback Machine refuses the owner's PC. The teaching standards (CNP 2014) are still missing. The owner decides whether signed student theses belong here | T077 |
| santejeunes.ma: 21 files behind a robot check | The owner browsing alone, or the site's team | T073 |
| Plan d'action 2005-2007: only a cut copy exists | Another copy, from a library or a colleague | T072 |
| Scans without a text layer can't be searched | OCR in the derived copies, never in `archive/` | T074 |
| Themes, types and some titles were guessed | Review by hand | T011, T024 |
| Doctors' grades: no page yet, although the figures are checked | [Issue #3 of the userscript](https://github.com/achma-learning/drh.sante---userscript/issues/3), part 1 | T079 |

**OCR lessons from the DRH archive (6,000 pages, Arabic and French), useful for T074:** the ordinary Tesseract models drop whole Arabic lines, so use the « best » ones (`tessdata_best`). Words are good, digits are not: never quote a number from OCR without looking at the page. The hidden text of a scanned PDF is often gibberish: test it before keeping it.

---

## Which words to search (2027-01-01)

The list is in one file, [`data/search-words.yml`](data/search-words.yml): 13 themes (santé, sanitaire, médical, professionnels de santé, métiers, établissements, médicaments, assurance maladie, maladies, indicateurs, documents, textes, emploi) and 58 topics of a GP, each in **French and Arabic**. `coverage.py` and `datagov_search.py` read it, so a word added there serves every search.

```bash
python3 scripts/search_words.py                         # the themes and topics
python3 scripts/search_words.py professionnels asthme   # their words, and ready links for Google and BO Search
python3 scripts/search_words.py --check                 # how much of the catalogue the words find, and what they miss
```

**The method, in this order:**

1. **Take one theme or topic, not one word.** « Santé » (or `صحة`) is in the title of only 27 % of our own documents. Search the family: *santé, sanitaire, médical, soins, professionnels de santé, prise en charge*.
2. **Say it in the two languages.** The Arabic search is not a translation of the French one, it returns other files: laws and orders are often published in Arabic only.
3. **Use the words of the Moroccan administration:** ESSP, centre de santé, groupement sanitaire territorial, formation sanitaire, AMO, circulaire, « à l'usage des professionnels de la santé ».
4. **Cross two families:** a subject with a kind of document (*tuberculose + guide*, *infirmiers + décret*, `مهنيو الصحة` + `مرسوم`).
5. **Then the neighbours:** if a topic gives nothing, search the wider subject that holds it (`neighbours` in the list): anaemia is in the national nutrition programme, whooping cough in vaccination.
6. **Name the country, or the site.** Outside an `allowed_domains` search, add « Maroc » or « المغرب »: without it, France, Belgium and Senegal answer.

**How to write it, by engine:**

| Engine | How |
|---|---|
| Google, in a browser | words joined by `OR`, quotes around a phrase, `site:` at the end |
| The agent's WebSearch | one short query per word (3 to 6 words), `allowed_domains`; no operators (method 3) |
| Bulletin Officiel Search | Arabic, 1 or 2 words per term, up to 12 terms |
| data.gov.ma, Wayback lists, SharePoint lists | beginnings of words (`stems`), accents ignored |

**Traps:**

- « Sanitaire » is also plumbing, « croissance » the economy, « scolaire » school transport. The list marks these words (`broad`, `ambiguous`): use them on a health site, or with « santé ».
- A short beginning drifts: `ist` used to count every « min**ist**re » and « l**ist**e » (502 documents for sexually transmitted infections; the real figure is 13), and `السل` (tuberculosis) also begins `السلع` (goods). Up to 4 letters in French, 2 in Arabic, the scripts take the whole word only.
- Plural and case change the Arabic word: `مهنيو الصحة` and `مهنيي الصحة`, `طبيب` and `أطباء`. Search both.

**Measured on 1 January 2027**, on the titles of the 2,430 entries of the catalogue:

| | Before | Now |
|---|---|---|
| Titles found by the health words | 67 % | 83 %, and 86 % with the words kept for health sites |
| GP topics with 0 or 1 document | 10 of 54 | 6 of 58: anaemia, bilharzia, COPD, brucellosis, whooping cough, haemoglobinopathies |

Most of the rest has no health word in its title (population census, civil-service texts, food advice): only reading a site's whole list finds those (methods 1 and 2). Run on the 760 titles of data.gov.ma read on 30 December, the new words brought nothing to add (see below).

**Searches run the same day (13, French and Arabic):**

- On sante.gov.ma, « professionnels de santé » + « guide » + « prise en charge » gave ten results, guides for most, among them the December 2026 hepatitis B guide. `مهنيو الصحة` there gives press releases.
- `المجموعات الصحية الترابية` + `مرسوم` + `مهنيو الصحة`, without any site filter, gave only official legal texts. The same subject in French gave mostly newspapers.
- **5 texts the wiki lacked**, on the territorial health groups (GST) and the minister's powers: fetched and catalogued the same day (T084).
- Brucellosis and haemoglobinopathies: still no dedicated ministry document found. Anaemia: the 2008 review of micronutrient deficiencies (found on UNICEF's evaluation site) covers it, with the national nutrition programme.

**The lists read with the new words (1 January 2027, through the owner's PC):**

| List | What it gave | Lesson |
|---|---|---|
| **Adala** (section 43 of its library and the sections near it) | 585 lines, 386 different files, 382 unknown here by address; **28 texts kept** (GST, agencies, medicines, devices, disability), 1 mirror | The best list for decrees and « version à jour » texts. Most of the rest is pensions, social support and farming. Health texts also sit in other sections (education). The list's date column is not reliable: read the BO number in the footnote of the PDF |
| **Bulletin Officiel Search** | 32 searches with 16 terms since 2024, 101 headings | Newest issue indexed: n° 7503 (27 April 2026); for later texts use Adala. Short terms work; a three-word term ignored the period |
| **data.gov.ma** | 41 datasets match, 23 files not in the catalogue, **none relevant** | The reading of 30 December was complete. The portal answered 503 on 1 January (maintenance page) |
| **Web** | the 2008 micronutrient review; a UNICEF copy identical to a guide we hold | UNICEF's evaluation site holds old ministry reports |

**Left out, on purpose:** BO issues 7332, 7452, 7470 and 7475 (nurses' and interns' statutes, start dates of the GST): whole issues that also name people, so links only on `docs/lois-sante.md`. If Adala publishes these decrees one by one, take those copies. Also out: price revisions, equivalence of diplomas, orders on mutual societies.

---

## 1. Crawl the known pages (`crawl_sources.py`)

- **What:** every page in `relevant-website.txt` (sante.gov.ma Publications, Programmes, Réglementation, Centres antirabiques; CAPM; Sehati) is fetched, its `<a href>` **and `<area href>`** links (image maps) to files are collected, new URLs are merged by `make_catalogue.py` with a guessed theme and type.
- **Run:** `python3 scripts/crawl_sources.py` (sites not checked for 6 months) · `--all` · `--only capm` · `--dry-run`.
- **Yield:** the bulk of the catalogue: 255 legal texts, 249 Sehati articles (saved as PDF by `snapshot_pages.py`), the CAPM journal (53 issues), guides, surveys, bulletins.
- **Limit:** it only sees files that a page links. On sante.gov.ma most files are linked from nowhere (see method 2).
- **Last run:** 2026-12-19 (`--all --dry-run`): 7 new links → 2 legal texts added, 4 Sehati links were dead HTML pages, 1 broken href on the Fès-Meknès map.
- **Run of 2026-12-24** (`--all --dry-run`): 2 new links → the **Guide national de la lutte antituberculeuse, 2e édition 2025** (218 p., uploaded 22 Dec. 2026, Guides2print); the Fès-Meknès href is still broken (`https://documents/les%20centres/…`, a typo on the MSPS page; we hold the right file, `centres-antirabiques-fes-meknes`). Ignored by the script since 2026-12-26.
- **Run of 2026-12-26:** 3 new files, all put online on 25 December, one day after a full read: PrEP guide, hepatitis B guide (Guides & Manuels), ENPSF-MICS 2025-2026 summary (Études & Enquêtes). All 17 sources answered GitHub's servers, sehati.gov.ma and capm-sante.ma included. CAPM's vaccine page also links 3 WHO manuals (recognised by their titles, not opened): out of scope, listed in `data/sharepoint_skipped.txt`. **Lesson: « fully read » is true for one day only**, so the check is now weekly (`new-documents.yml` → one issue).
- **First scheduled weekly check, 2026-12-28** (issue #52): 1 new file, the flu and respiratory infections bulletin of week 51 (14 to 20 December 2026). The CAPM pages did not answer that day.
- **Robot checks:** sehati.gov.ma and capm-sante.ma sometimes answer « One moment, please… » with status 200. The script used to read that page and find nothing; it now names the pages to look at again. Don't try to get past the check: run it later, or open the page in a browser with MSPS helper.
- **Behind the page:** the library of *Guides & Manuels* holds 73 documents; the page links 32 of them (2026-12-26). Method 2 sees the rest.
- **In the browser: MSPS helper** (`docs/assets/msps-helper.user.js`, guide on *Chercher sur le web*) compares any ministry page, or a Google result page, with the catalogue on the spot. Each version is also a GitHub Release (`msps-helper-v<version>`).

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

### 5b. Wayback through the owner's PC: the inbox-branch workflow (PR #39, 2026-12-25) — best yield for dead sites

The owner's PC session (method 9) reaches web.archive.org. It did the whole Wayback job in one pass and handed it over as a **pull request on an inbox branch** (`inbox/<date>-pc/`, never merged into main): the files, a `manifest.json` (file, size, sha256, original address, capture date, title it read) and a `README.md` (what each file is, what was left out and why, what is still missing). That beats zips dragged into the chat: the transfer is checked by sha256, and the README is a written trail.

1. **Complete lists.** The CDX query must say `limit=100000`: with `limit=5000` the sante.gov.ma PDF list (16,593 rows) stops at 5,000 without a warning. `wayback_harvest.py` now asks for one page of 100,000 rows and follows `resumeKey` if there is more. Lists of 25 Dec.: sante.gov.ma PDF 16,593 and JPEG 3,690, capm-sante.ma 79, sehati.gov.ma 81, santejeunes.ma 32.
2. **Raw files.** Download `https://web.archive.org/web/<timestamp>id_/<original address>`: the `id_` form gives the file as captured, with no Wayback toolbar or rewriting, so its sha256 is the original's (n° 36 of *Revue Toxicologie Maroc* came back that way, byte for byte the file CAPM serves again).
3. **Check here, file by file.** sha256 and size against the manifest, `%PDF-` header; then the title and the **year from the document itself** (cover, stamp, signature date, file creation date), not from the site's list or the README: circular 13440 is from 2009 (stamp), not 2019; the youth mental-health plan dates from Nov. 2017, not 2020; the GSHS report on santejeunes is the 2016 survey.
4. **Near-identical editions: compare page by page.** The ESJ manual « version finale » (2024 upload) and the WHO copy of 2020 have the same text except page 25 (the WHO copy repeats units 1–4 of table 1 instead of units 5–8): keep both, the final one supersedes the other, the note says why. Same title, different decades (PNSSU guide 2011 vs recueil 2023, text similarity 0.04): two documents, `superseded_by` on the old one.
5. **Leave out:** invitations to past events (a 2021 webinar flyer with the speakers' photos and names), copies of known files, out-of-scope texts (WHO tobacco convention), the BO already held. In PR #43 (279 files): 23 arrêtés of delegation of signature and procurement approval and 2 designations (named officials, internal acts), 2 CNSS-pension decrees, 4 veterinary-law texts, a Finance-ministry nomenclature, a consultant's terms of reference, a map legend without maps, and **2 BO pages that were not the text the list named** (read the page: the list's title came from the file name).
6. **Same document, other address (PR #43):** compare the text, not only the hash. The same obstetric register is served for the health centre and the maternity (`reg_cs_obs`, `reg_hop_obs`); two BO scans of the same pages; a Word-export draft of a guide whose final version is held → one entry, the other file's addresses as `mirrors`. A shared template (the 2004 and 2007 offre-de-soins fiches) is not a duplicate: one entry per province.
7. **Scans: read every page before keeping a legal file.** 95 of the 279 files had no text layer: OCR (Tesseract fra+ara) of the first pages, then up to 8 pages for the 77 legal scans, gave the number, date and subject, and showed the personal data (named officials in delegations) that sent a file out.
8. **Triage of a big candidate list** (10,584 rows from `wayback_candidates.jsonl` → 297 in `wayback-wanted.tsv`): drop images, nominal staff lists and junk folders first (HR: `RH/MA`, `Rectrutement`, `eap`, `Docs_Mutation`, `Docs_Avancement`, `annonces`; competitions, results, tenders, elections, pilgrimage, ISPITS, software manuals), then anything whose file name, size or title (Jaccard ≥ 0.8) matches the catalogue; legal texts by folder and topic (AMO, practice of medicine, nomenclature, narcotics: yes; tariffs, delegations, procurement, staff statutes: no); then rank A (GP first), B (useful), C (history and data). **Try the official address before asking for the Wayback copy:** 24 of the 32 sehati.gov.ma candidates were still served (16 new documents, 8 other addresses of known files).
9. **The `verdict` lesson:** a keyword test must look at the path, not the whole address. `KEEP` contained « sante », so every `*.sante.gov.ma` file was « keep » (fixed 2026-12-25, `verdict_of()`, test in `tests/test_wayback_harvest.py`).
10. **Two folders the lists revealed:** the **SMI-PF information system** (`smipf.sante.gov.ma/smipf/faces/pdf/`: user manual, procedures `proc_pni`, `proc_cpn_cpon`, `proc_pf`, `proc_pcie`…, health-centre registers `reg_cs_*`, monthly reports `rm_*`), exactly the blank SIS registers the GP needs; and the **Carte Sanitaire PDF fiches** of 2010-2012 (`cartesanitaire.sante.gov.ma/offresoins/Fichiers/provincial/offre_rurale/<code>.pdf`, also `offre_urbaine`). Both sites give no answer today: only the Wayback copies are left.

## 6. Other official sites, by hand

- **HCP** (hcp.ma, population denominators; answers from the sandbox): 20 files. The downloads page `https://www.hcp.ma/downloads/RGPH-2024_t22752.html` lists every RGPH 2024 file (79): population légale, **population et ménages par douar** (the rural catchment area of a health centre, with the distance to the health centre), indicators by commune (Excel), note de synthèse, fiche démographie, elderly people, disability. Also the 2024-2060 projections, the 2009-2010 mortality table and the ENF 2025 family survey (fertility, contraception). Section pages (`Sante-et-personnes-a-besoins-specifiques_r589.html`, `Mortalite-et-esperance-de-vie_r559.html`, `Naissances-et-fecondite_r554.html`, `Vieillissement-de-la-population_r569.html`) link the articles; each article links its `/file/<n>/` or `/attachment/<n>/` files. Those links have no extension and come as `application/octet-stream`: `archive_files.py` now tells PDF, RTF and Excel/Word apart by content. Left out: economy (CEE), housing, transport, migration, regional notes, slides, and the 459 MB provincial atlas (too big for git, link only).
- **Carte Sanitaire** (cartesanitaire.sante.gov.ma): unreachable from the sandbox **and from GitHub's runners** (probe workflow, 2026-12-24): it seems to answer only from Morocco. Two pages came from the owner's saved copies (Playwright turns them into PDF, `snapshot: true`); the other 11 pages and their `ws/*.ashx` JSON were requested from the owner's PC session (method 9) on 2026-12-24.
  - **Its data, without the site (2026-12-24):**
    - **data.gov.ma** has the Ministry's own Carte sanitaire tables as Excel (licence ODbL): the list of the 3,248 primary-care facilities (ESSP) by region, province, commune and category, the 184 public hospitals, the private sector's national counts, for end 2025, 2024 and 2022 (hospitals also 2020), plus a 2011 list of health centres and a 2013 private-care table. 12 files added, theme statistiques. Find them with the CKAN API: `https://data.gov.ma/data/api/3/action/package_search?fq=organization:ministere-de-la-sante&rows=200` (8 datasets; the resource URLs download directly; resources are sometimes filed in the wrong dataset, so read each file's sheet). Nothing on staff, beds or equipment there.
    - **data.gov.ma, the whole portal (2026-12-30):** the Ministry's page shows only a part. The [health group](https://data.gov.ma/data/fr/group/sante) (18 datasets) adds ACAPS, CNOPS and CNSS, and the rest is found by words. 760 datasets read, 41 match, 33 documents added.
      - **Read the lists:** `https://data.gov.ma/data/api/3/action/package_search?rows=100&start=0` (then 100, 200…), saved as `list-0.json`…, then `python3 scripts/datagov_search.py list-*.json` (French and Arabic word beginnings; `--words` for your own). It marks each file held, left out or NEW.
      - **Ways in:** on that day the cloud session's own network settings refused the portal (403 from the proxy). WebFetch read the API, not the `?organization=` pages (robots.txt); the files came through the owner's PC (method 9).
      - **Traps:** files filed in the wrong dataset (read the sheet, not the title); titles that announce fewer years than the file holds; « sanitaire » finds plumbing prices, so it is not in the default words; `datagovma.webhi.net` is the portal's old address, same files; two AMO files that differ only by one sheet.
      - **Left out:** pensions, family allowances, complementary mutual funds, State staff (469,622 civil servants, no health breakdown). Recruitment contests (emploi-public.ma, 2012 to September 2025) go to `drh-sante-docs`.
      - **Once a year:** run it again; ACAPS and the social indicators are updated yearly.
    - **Common Crawl** holds the site's server-rendered *Fiches sur l'offre de soins* (staff by network, beds, heavy equipment, coverage ratios). `index.commoncrawl.org` gives no answer from here, but `data.commoncrawl.org` serves byte ranges: `python3 scripts/commoncrawl.py lookup hits.tsv 'ma,gov,sante,cartesanitaire)/' CC-MAIN-2023-14 …` (binary search in each crawl's `cluster.idx`, then the CDX block), then `… fetch hits.tsv outdir/` (the WARC record of each capture). Of 118 crawls (2015-2026): 397 records, nothing after 2023-09-28, no `.js` or `ws/*.ashx`. 7 pages added as PDF (`snapshot: true`, url = the identical Wayback capture): national fiches 2017, 2019, 2020, 2021; regional fiche Guelmim-Oued Noun 2022; provincial fiche Taroudant 2019; the 2021 *À propos* page with the official definitions of each kind of facility (CSR-1/2, CSU-1/2, CRSR, CDTMR, LSP, hospital categories). The dashboard pages are empty shells (figures loaded by JavaScript). Left out: a one-page 2012 map legend (no maps). Works for any site Wayback cannot give us.
    - **From the owner's PC (method 9), 2026-12-24:** the PC session opened the 13 dashboard pages of 2025, printed each to PDF (first screen only: the charts and tables are interactive) and saved the web services each page calls: `ws_situation`, `ws_chiffres_cles`, `ws_liste_region` / `ws_liste_province` / `ws_liste_etab` (GeoJSON), `ws_ds_reg_csv`, `ws_ds_prov_csv`, `ws_ds_cs_csv`, `ws_etab_ressp`, `ws_etab_plat_tech`, `ws_equip_biom`, `ws_rh_med_csv`, `ws_rh_paramed_csv`, `ws_prive_medecin_csv`, `ws_prive_clinique_csv`, `ws_indicateur_csv`. They hold the full 2025 tables (every facility with its staff by specialty, beds, operating theatres, radiology, heavy equipment; private doctors by specialty; ratios by region and province for 2019, 2020, 2021, 2024): counts only, no person's name. A second batch the same day added 9 pages and 6 tables (`ws_etab_csv`: all 3,773 public facilities geolocated; `ws_ds_com_csv`: commune → health centre; `ws_rh_administratif_csv`, `ws_rh_technique_csv`; `ws_moy_mob`: ambulances and SMUR; `ws_prive_csv`: private offices, pharmacies, labs by circonscription). Kept as served, in one zip: `carte-sanitaire-donnees-detaillees-2025` (46 files, 8.0 MB). The index and *À propos* prints were already in the catalogue (same figures).
    - **The fiches, found again (2026-12-26):** the old `/ftnrd` addresses answer 404, but the page « Fiches signalétiques » (`dashboard/pages2/agregat_2025.html`) now calls `/ws/ws_fiches.ashx?p_idniveau=5` (national), `=4&p_idreg=1…12` (region), `=3&p_idreg=<r>&p_iddel=<province code>` (province). It answers JSON (18 tables: place, year, découpage, ESSP, hospitals, emergencies, médico-social, private sector, public staff, equipment, ratios) only to the site's own page (« Action non autorisée ! » to a direct request), and the page builds « Fiche technique.pdf » in the browser with jsPDF. The PC session saved the 95 answers as one JSON and the national PDF. The wiki then rebuilt the 94 other PDFs with the site's plan, rows and totals (public staff = RH + UR1 + RISUM + REMS; the JSON's `TOTAL` field is inconsistent and is ignored), checked on the national fiche (pdftotext: 703 words of 703, same order), and a banner on each rebuilt PDF says so. Redo once a year: ask the PC session for the 95 answers and the national PDF, then run the rebuild (HTML from the JSON → Playwright, A4).

- **The State's AI tools** (AI Marketplace of the Ministry of AI, Digital Transition and Administrative Reform, https://ai.mmsp.gov.ma/, read 2026-12-24; the page lists 10 tools and marks which are open in its own `availableServices` list):
  - **Open:** *Bulletin Officiel Search* (https://bo.ai.mmsp.gov.ma, AI search in the Bulletin officiel: use it to confirm a legal text's number, date and BO issue before adding it); *Idarati AI* (https://chatbot.idarati.ma, titled « Assistant Citoyen »; administrative procedures: a lead to the Ministry's procedures and their official forms). It refuses long prompts: ask one short question at a time (issue #35). Its own footer says its answers may contain errors. A first answer (5 Ministry procedures, no links, one wrong cross-reference) is sorted in issue #35.
  - **« Bientôt disponible »:** *Legal AI* (https://legal.ai.mmsp.gov.ma, general legal assistant: issue #33, the laws every GP must know), *Adala Search* (https://adala.ai.mmsp.gov.ma, semantic search in Adala), the public-service legal assistant and search (`chat.bdj` / `search.bdj.mmsp.gov.ma`), Sovereign OCR, Entrepreneur AI.
  - **How:** by hand, in a browser. These are web apps that call an API tied to a citizen session, not something to script from the sandbox. **An AI answer is a lead, never a source:** every text or form it names is checked against the official copy (BO, Adala, sante.gov.ma, idarati.ma) before it enters the catalogue. Ready prompts (French and Arabic) are in issues #33 (Legal AI) and #35 (AI tools, Idarati). Re-check the marketplace for Legal AI and Adala Search: issue #35.

- **Bulletin Officiel Search: how it works (read from the app's code and checked with real queries, 2026-12-24).** Script: `scripts/bo_search.py`; tests: `tests/test_bo_search.py`. The GP-facing guide is on *Chercher sur le web* (`docs/recherche-avancee.md`).
  - **Corpus:** `GET /api/usecases/bulletinOfficiel` returns the index's own description. It holds only the **Arabic edition**: 7,742 issue files (`BO_<n>_Ar.pdf`, `-bis` included), 392,211 pages, 4.5 M chunks. Its filterable fields are `date` (range) and `source` (in). The newest page found was BO 7503 of 27 April 2026. Each result is one page: id `BO_7503_Ar#p3`, metadata `date`, `date_hijri`, `source`, `page_number`, `total_pages`, plus the page `text`.
  - **Link format** (the app reads it in `gc()` and writes it in `pv()`, in this order): `q` repeated (blank values are dropped), `filters` as JSON, `sort=recent` (anything else means relevance), `page` (only when it is above 1), `searched=1`. The client refuses more than **12 terms** or a term over **256 characters**.
  - **Operators:**
    - Several `q` are joined by **OR**. Checked: `medecin` gives 544 pages, `sante` 1,965, both together 2,447, so 62 pages hold both by inclusion–exclusion.
    - `filters.text` is the generic « Contient tous les mots » filter. It is sent as `mandatories`: **AND**. Checked: `medecin` with `sante` required gives 55 pages, in the API and in the page (Playwright). That is not exactly the 62 from inclusion–exclusion, so the two operators do not match text in quite the same way.
    - A term of up to 2 words (`lexical_max_words: 2`) is an **exact lexical phrase**: `certificat deces` gives 0 pages, `شهادة الوفاة` 49. A term of 3 words or more goes to the **semantic engine**: `certificat de deces` gave 11 off-topic pages, and a 504 the first time.
    - Accents and the hamza are ignored: `médecin` = `medecin`, `الاطباء` = `الأطباء`.
  - **Dates:** `{"mode":"custom","from":"YYYY-MM-DD","to":"YYYY-MM-DD"}`, or `{"preset":"last12Months"|"last5Years"|"allDates"}`; the app turns a preset into from/to before sending. `filters.source` takes a list of file names; suggestions come from `GET /api/usecases/bulletinOfficiel/suggest?field=source&q=4200`.
  - **Reading an issue page by page:** with no `q` and only `filters.source`, the search returns every page of those issues, in page order. Checked: `BO_1_Ar.pdf` gives 7 pages (dated 1913-02-01); `BO_1000`, `1004` and `1006` together give 146 pages (owner's links, 2026-12-24). According to the owner, the index runs from `BO_1_Ar.pdf` to `BO_7503_Ar.pdf`. The 7,742 files include the `-bis` issues. The full list of files is not fetched: the suggestion API returns at most 50 names per request, so it would take about 160 requests. `bo_search.py url --source BO_2429_Ar.pdf` builds the link; `bo_search.py decode '<link>'` shows what a copied link holds.
  - **API:** `POST /api/search` with body `{usecase:"bulletinOfficiel", keywords, filters:{date:{from,to}, source:[…]}, mandatories, limit:20, offset, sort_by:"recent"}`. The page itself sends a random `X-Citizen-Session` header, with no login and no bot check. `GET …/documents/<id>/pdf` returns a signed address for the whole issue, valid 30 minutes (`X-Amz-Expires=1800`). Use the API sparingly: it is a public service. About 30 spaced queries were enough here, and one connection reset after a burst.
  - **What it found for issue #33:** dahir 1-58-295 on mental illness in BO 2429 of 15 May 1959 (`الأمراض العقلية`, 1959, 8 pages); loi 09-08 in BO 5711 of 23 February 2009 (`المعطيات الشخصية`, 2009). Both are now in the catalogue (2026-12-25).
  - **Hunting missing texts (2026-12-25), method that worked:** 36 topics a GP or the Ministry needs (MDO, compulsory vaccination, death certificate, narcotics, mental health, statutes, fees, school health…), each as 1–2-word Arabic phrases (lexical, exact), some with a required word (`text`), 2 pages of results each, sorted by relevance. From each result page keep only **headings** (`رقم <n> صادر|بتاريخ|مؤرخ`, with a `(?<!ال)` lookbehind so « المرسوم رقم » quoted in a preamble is not taken for a new text), and only a heading whose own span holds the searched phrase (normalised like the app: NFKD, no diacritics, one alef, one ya, ta marbuta = ha). A hit in the middle of a text has no heading on its page: walk back **at most 2 pages** to find it (v1 walked back without limit: 115 requests for 10 topics). Then compare each number with the catalogue (titles, `url`, `mirrors`) and sort the rest by hand. Page 0 of an issue is its **table of contents**: a good place to read titles, but its index text can merge two lines (it gave « 2.22.238 of 8 June 2022 » for the death-certificate decree; the 2025 arrêtés and the catalogue's own file both say **2-22-218 of 31 May 2022**): check a number on the text's own page before writing it. Page paths: `/api/usecases/bulletinOfficiel/documents/<id>` (not `/api/documents/…`); do not retry a 4xx.
  - **Getting the State's copy of an issue:** `GET …/documents/BO_<n>_Ar%23p1/pdf` gives `{url:"/s3/BO_<n>_Ar.pdf?X-Amz-…", filename, total_pages}`; fetch it on `https://bo.ai.mmsp.gov.ma` within 30 minutes. Check `%PDF-` and that `pdfinfo` gives `total_pages`. The catalogue keeps the **whole issue** byte for byte, with the link that opens it in BO Search as `url` and the text's PDF page in `note`. The text layer of these PDFs is often unusable (fonts with no Unicode map: `pdftotext` gives mojibake for BO 5711): find the page with a `source`-filtered search instead, which reads the index's OCR text.
  - **Lesson:** an app with no documented search syntax often documents itself. Its bundle (`/assets/index-*.js`) holds the config it ships, here a YAML per use case, and the code that reads its URL. Its API often describes its own index (`/usecases/<name>`). Read both, then confirm each operator with two or three queries whose counts can be checked against each other.

---

- **SOMIPEV (somipev.ma, 2026-12-25).** The live site answers automated clients with a bot check (« One moment, please… »): do not try to get past it. **Common Crawl** has the section pages: `scripts/commoncrawl.py lookup hits.tsv 'ma,somipev)/' CC-MAIN-2026-51` found 31 captures, among them `/guidelines/` and `/ouvrages/` (2026-12-04; `/recommandations/` was not captured: the owner opened it in a browser and sent its HTML, 2026-12-25; `wp-content/uploads` gives 0, the site serves its files from `somibos`). Their HTML lists every file with its address `https://somipev.ma/somibos/download/<cat>/<section>/<id>/<slug>.pdf` (68 = recommandations, 69 = guidelines, 71 = ouvrages; the pages are built by the WordPress plugin *WP File Download*, one category per page), which became the entries' `url`; that is how the 2027 guide (id 8014), the 2027 calendar (8016) and a new **2027 paediatric antibiotic guide** (8015) were found. **Do not trust the size the page shows** (« Taille »): every file reads about 48 or 107 KB, while the files the owner downloaded weigh 0.1 to 13 MB (meningitis 2021: 13.5 MB shown as 48.56 KB). The PDFs themselves are too big for a crawl capture. **The download links redirect to public Google Drive files** (owner, 2026-12-25): with the file ID read in a browser, `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t` gives the original from the sandbox (`confirm=t` skips the « too large to scan for viruses » page). Check it against the size, sha256 and page count the owner read; the 4 files of 25 Dec. matched exactly. Older crawls (CC-MAIN-2025-18, 2024-33, 2023-50) answered 403 that day.

- **DRH** (drh.sante.gov.ma, the Ministry's human-resources directorate; 2026-12-26): answers only from Morocco, so the owner's PC session fetched it in three inbox folders on one branch (PR #48, never merged): the 51 files of `Pages/Circulaires.aspx`, the 6 of `Pages/Publications-DRH.aspx`, then a sweep of the pages the owner listed (home, E-GRH, Bibliothèque, CAP, annonces, concours, EAP, mobilité, emplois supérieurs) with an `inventory.tsv` of all 2,799 file addresses and what was done with each.
  - **What was kept:** circulars on absences and medical certificates, sick leave and the health council, work accidents, salary deductions, leave of absence, retirement, transfers, placements, continuing education, social dialogue, CAP elections, and the yearly Hajj and royal-decoration calls (chained with `superseded_by`); 3 publications; the CAP 2021 guide; communiqués; 3 decrees from the DRH library, which are **extracts of the BO** (3 pages of BO n° 6342, 12 March 2015): the decree they hold is named in the title, the neighbouring texts on the same pages are not catalogued. The site's copy of the *Guide des Actes* is the Word export of 2012 (1.4 MB): the wiki held a Ghostscript recompression with added bookmarks, now replaced.
  - **What was left out:** result and name lists (1,879 addresses), exam announcements (1,097), exam circulars (86) and forms: not fetched: the owner judged them not relevant to the GP (2026-12-26, TRAJECTORY T075, Won't Do) and keeps them in a separate repo, [`drh.sante---userscript`](https://github.com/achma-learning/drh.sante---userscript); 4 whole BO issues (names of private persons); the Constitution and a Fonction publique order (out of scope); `data/sharepoint_skipped.txt` lists the 6 left-out files.
  - **Lessons:** dates come from the stamp, not the list (n° 54/2015 is dated 13 July, the site says 13 April; the « 2025 » decorations circular is stamped 12 January 2026). Some PDFs have a garbled text layer: OCR every page (`OMP_THREAD_LIMIT=1`, 4 jobs of one page each: 290 pages in about two minutes). The same file sits at 2–3 addresses (`/Circulaires/`, `/Documents/<year>/…`, SharePoint `?csf=1&e=…` links): one entry, the others in `mirrors`, query string removed.

## 7. Field sources: ask what the GP uses

- **Method:** read a real account of work in a centre de santé (here the owner's 3rd-year immersion internship report, CSU level 1, 2025; **not stored in the repo, and no names published**) and list every text, register, form and guide it cites. Then look each one up in the catalogue, and search for the missing ones with methods 2 and 3.
- **Yield (2026-12-19):** the hub page `docs/centre-de-sante.md`; arrêté **2519-05** (pregnancy follow-up: 4 prenatal visits, 3 after delivery) and the **pharmacovigilance form** found in the SharePoint libraries; arrêté 683-95 (notifiable diseases) made Guides2print. Not found anywhere: the blank SIS registers and monthly report forms (only PNLAT's are online), arrêté 2822-97.
- **Why it works:** it searches by *need* rather than by *site*, so it finds gaps that crawling never reveals. Repeat it with other field sources (a CS2 or hospital report, a résidanat programme).
- **Gap audit (2026-12-24): `python3 scripts/coverage.py`.** It counts the documents on the GP topics of `data/search-words.yml` (58 since 2027-01-01, French and Arabic stems in titles and ids) and prints those with 0–1. `python3 scripts/coverage.py <url|words> …` says whether a lead is already known (url, mirrors or title words): run it **before** downloading anything.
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

### The ministry's directorates and AMMPS's own documents (2026-12-30)
- **Start pages:** `Pages/Organigramme.aspx`, `Pages/Direction-centrales.aspx`, `Pages/ADM_Centrale/<DELM|DP|DHSA|DMP|DRH|DEM|DRC|DPRF>.aspx`, `Pages/ADM_Centrale/Etablissements-publics.aspx`. Only DRH and DMP (→ AMMPS) link to a site of their own.
- **AMMPS publishes files outside its databases:** `/notes-information-vigilances` (7 notes, a PDF each), `/note-information` (175 notes over 15 pages, mostly for industry), `/alertes-et-rappels` (25 recalls, web pages without files), `/pages/notifier-un-effet-indesirable` (6 Word forms), `/reglementation/circulaires` (10 circulars, 3 already held), `/lignes_directrices` (38 guidelines for industry; only the good pharmacy practice one was taken). The first five answer GitHub's runners and the agent's WebFetch, not the sandbox's `curl`.
- **Two ways in when the sandbox is refused:** WebFetch reads sante.gov.ma and www.ammps.gov.ma; a GitHub Action downloads the files.
- **Gave no answer to WebFetch or GitHub's runners:** `ispits.sante.gov.ma`, `dmp.sante.gov.ma`, `ammps.sante.gov.ma`, `application.sante.gov.ma`, `vigiup.ammps.gov.ma`; `ensp.sante.gov.ma` only as an old stored copy of its home page. `cnts.sante.gov.ma` and `inh.sante.gov.ma` no longer exist in DNS; `inh.ma` answers 503 (suspended). `cnom-medecins.ma`: a stored copy mixes unrelated texts, so it is not linked.
- **ENSP and ISPITS through web archives (2026-12-30, T077):** neither site opens any more, even in the owner's browser. The Wayback Machine answered « 429 Too Many Requests » (suspected bot traffic) to all 4 requests from the owner's PC: do not insist. **Common Crawl** (`scripts/commoncrawl.py lookup`, `ma,gov,sante,ensp)/` and `ma,gov,sante,ispits)/`, 26 crawls of 2014-2026, run on the owner's PC after the owner's yes; the cloud session's network settings refuse it) holds 323 ENSP and 821 ISPITS captures, all from October 2016 to September 2023.
  - **Already held:** decrees 2-12-904 (ENSP) and 2-13-658 (ISPITS), order 3082-14, the ISPITS internal rules of 2015.
  - **Found:** 10 complete PDFs and 41 pages, kept on the owner's PC. 28 files without any person's name came on the branch `inbox/2026-12-30-ensp-ispits` (never merged), after the owner's written yes. **11 kept:** 4 ENSP tracks (2020), 5 ISPITS tracks (2021), the ISPITS licence table (2023), the FEMHealth sheet. The other 15 pages are menus, a registration form, admission steps, or older versions of the same tracks.
  - **Saved page to PDF:** open the saved HTML in Chromium with scripts and network off, hide everything but the main block (`#DeltaPlaceHolderMain` for SharePoint, `article` for Drupal), and remove the page's own styles, or a SharePoint page prints blank. Bullets in Wingdings come out as `ü` and `¨`: put back ✓ and ❑. `addStyleTag` hangs with scripts off: add the style with `evaluate`.
  - **Left out:** 281 ISPITS and 22 ENSP competition and admission files, 4 student theses, tenders, documents naming people. Three PDFs are cut at 1 MB by Common Crawl (order 2351.16, ISPITS circular 2020-2021, a newsletter).
  - **Not found:** the national teaching standards (CNP 2014), Bulletins officiels 6504 and 6601, the ENSP 2020 research and cooperation reports, 8 module sheets of 2016. About 100 other crawls were not searched.
- **Lead:** a ministerial circular of 17 December 2026 (47 urgent measures for hospitals, « circulaire 82 » in the press) is not on sante.gov.ma's pages; look for the official copy.
- **Whole library from GitHub:** Actions → *New documents on the ministry's sites* → Run workflow → tick `library`. It runs `sharepoint_list.py` (13 minutes) and prints the candidates in the log and summary. First run, 2026-12-30: 226 sub-sites, 3,686 document files, **1 new document** (flu bulletin of week 51, at two addresses): the directorates have nothing else on sante.gov.ma that the wiki lacks.

### Health laws (2026-12-31, T081)
- **What worked:** WebSearch with `allowed_domains=["adala.justice.gov.ma"]`, in Arabic as well as in French, gives direct PDF addresses; WebFetch reads many of them (dahir, BO number and date, repeal clauses) but keeps no file. `www.ammps.gov.ma/reglementation/lois` lists 13 laws with their PDFs, including law 27-26 of 2026.
- **Laws of the health professions (2027-01-01, T104), through the owner's PC:** Adala has most of them in Arabic, one file per law, often « محينة ». The SGG keeps consolidated texts at `sgg.gov.ma/Portals/1/textesconsolides/<number>.pdf` (131_13 worked) and each bulletin at `sgg.gov.ma/BO/AR/…/BO_<n>_Ar.pdf`.
  - **« محينة » does not mean « in force »:** Adala's 08-12 of 10 August 2026 already includes law 045-26, which waits for the text of article 38 of law 08-12 (none up to BO 7573, 28 December 2026). Look for that text at the next check.
  - **« Consolidated » does not mean « complete »:** the SGG's 131-13 (November 2023) leaves out article 21 of law 08-22. Law 045-26 in French: not found.
- **Adala's title « صيغة محينة » means an updated version** and gives its date: the 65-00 code there includes law 54-23 (29 January 2026). Its health section is `adala.justice.gov.ma/resources/43`; it did not answer WebFetch.
- **Files (2027-01-01, with the owner's yes):** a one-off GitHub job on `inbox/2027-01-01-lois-sante` (never merged) downloaded from AMMPS and ONSSA; adala.justice.gov.ma and www.sgg.gov.ma time out from GitHub's servers. The owner's PC got all 7 Adala files on the first try.
- **Refused:** adala, sgg, ammps to curl (network settings); most Bulletin officiel PDFs on sgg.gov.ma to WebFetch (robots.txt unreadable). BO n° 7178 opened once from a stored copy.
- **The owner's nurse-exam folder** (about 165 files): 2 documents kept (law 09-21 in French, 2023 catch-up schedules), at least 6 already here; the rest is course notes, private exam summaries, past papers and draft bills whose final text is here. An internal steering-committee deck (February 2025) was left out: it was not published.
- **Not found (2027-01-01, T095): an official French text of laws 07-22, 08-22, 09-22 and 11-22.** Most likely not published yet. Searched by number and by title, through the owner's PC:
  - **SGG's full-text search, http://www.sgg.gov.ma/legimaroc/** (every BO since 1912, French and Arabic, up to n° 7569 bis of 14 December 2026): none of the four is in a French table of contents, they are only cited in other texts. Check of the method: law 10-22 comes first (BO n° 7462, 4 December 2025). Limit: the text is read by machine, with errors or missing pages.
  - **17 French issues downloaded and searched:** citations only. 07-22 in BO 7366 (PDF p. 102) and 7569 bis (p. 252); 08-22 in 7362 (p. 47); 09-22 in 7370 (p. 14) and 7355 bis (p. 31); 11-22 in 7362 (p. 48). Web search engines rank these issues first for that reason: do not download them again.
  - **Dead ends:** BO Search (Arabic edition only), `Legislation.aspx` of SGG (draft texts), Wayback Machine (429 to the owner's PC after one request).
  - **Next:** repeat the SGG search by number every few months; law 10-22 came out in French two years after its dahir.
- **SGG's address:** from the owner's PC, `https://www.sgg.gov.ma` times out but `http://` answers 200 (2027-01-01).
- **data.gov.ma on 1 January 2027:** 503 on both addresses, with a maintenance page that says the service will return. Our 33 files from it are in `archive/`. BO Search (bo.ai.mmsp.gov.ma) works.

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
| `drh.sante.gov.ma` (DRH) | connection reset from the sandbox; opens from the owner's PC (method 9: 64 files, 2026-12-26). From there too: REST API 401, folders `/Circulaires/2015`, `/2018`, `/2023` ask for a sign-in, 8 pages of the old menu answer 404 |
| `smipf.sante.gov.ma`, `srvweb.sante.gov.ma`, `stoplaviolence.sante.gov.ma`, `cartesanitaire.sante.gov.ma` (2026-12-25) | no answer from the sandbox; old `www.sante.gov.ma/Documents/…` paths answer 404. Their files survive only in the Wayback Machine: `wayback-wanted.tsv` (method 5b) |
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
| `santejeunes.ma` (Ministry youth-health site) | a bot check (« One moment, please… », HTTP 200 with a reload script) then 401, for the sandbox **and the owner's PC** (command line and automated Chrome, 2026-12-24; the owner's own Chrome driven by Claude too, 2026-12-26: only the owner, browsing without Claude, or the site's team can get the files); a 200 from it is that check page, not the file. **Common Crawl works around it** (`scripts/commoncrawl.py lookup … 'ma,santejeunes)/'` over 75 crawls): 4,224 captures, of which 11 PDFs (5 complete → added; 2 cut at the crawl's size limit; the rest bot-check pages: a capture's `mime-detected` must be `application/pdf`) and the 7 library pages (`/biblio-doc-adm/`, `/docs-reglementation/`, `/docs-strategie/`, `/docs-normalisation/`, `/doc-formation/`, `/docs-educatifs-didactiques/`, `/etudes-recherches/`; take a capture over ~15 kB, smaller ones are the bot check), which give the site's whole inventory. The files themselves sit behind a download button that Common Crawl did not follow: 39 left for a download by hand (`manual-assistance.txt`). Google's `filetype:pdf OR filetype:docx site:santejeunes.ma/` cannot be fetched by script; WebSearch with `allowed_domains` lists only part of it |
| `extranet.who.int/ncdccs/Data/` (directory listing) | 403: list files through the grid (method 8) |
| Old WHO CPCD links `extranet.who.int/countryplanningcycles/…/public_file_rep/…` | 200 but an HTML page: use `/cpcd/…/public_file_repository/` |

## 9. The owner's computer: sites that answer only from Morocco, and local folders

- **Why:** some Moroccan sites give no answer to the cloud sandbox nor to GitHub's runners (Carte Sanitaire, several faculty and CHU sites, drh.sante.gov.ma). From a Moroccan connection they open.
- **Any assistant can play this part** if it runs on the owner's computer: what counts is the Moroccan connection, not the brand (2027-01-01).
- **How (2026-12-24):** the owner runs a Claude session on their PC (Claude desktop app with Remote Control, Claude in Chrome). Once the owner has allowed this cloud session to reach it (a one-time card on a trusted device), send it a request with `send_message`: the exact URL, the document title, the file name, and what to save (PDF of the page once its figures have loaded — headless Chrome `--print-to-pdf --virtual-time-budget=20000` works — and the JSON of each `ws/*.ashx` call). It saves into one dedicated folder and zips it; the owner drags the zip into the cloud conversation. Its limits: opening pages and saving files; logging in, forms, installing software or pushing to GitHub need the owner's OK there.
- **Local folders:** the same session can inventory a folder of the owner's (here `OneDrive edu`): it keeps official documents only, drops every file whose sha256 is already a `sha256`/`original_sha256` of the public `data/documents.yml` (raw GitHub URL of the working branch), and copies the rest out with an inventory TSV (name, path, size, pages, sha256, title, why official). Then add them with `scripts/import_local.py` (method 4).
- **Result of the first OneDrive pass (2026-12-24):** 49,984 files listed, 56 candidates sent in 7 zips. Triage here, in this order: sha256 against the catalogue (0 identical), then text shingles (`dedupe/sim.py`; **set `OMP_THREAD_LIMIT=1` before any tesseract run**, or parallel OCR jobs slow to minutes per page), then the sha256 of each close match against `data/ia_items.tsv`. Outcome: 17 files were byte for byte the originals already on archive.org (duplicates); **4 were originals found nowhere else** (archive/ held a modified copy, archive.org only the GitHub copy): they replaced the modified copies; 13 new documents added (Ramadan diabetes circular 2026, RAA guide 2026, Ministry review n° 2, the first version of the neuro-cardiovascular emergency pathways, the Arabic GRH guide, laws 33-21, 08-12 AR, 65-00 AR, decrees 2-15-447 AR, 2-21-640/641 FR, 2-26-342, order 827-12); the rest skipped: duplicates in another layout (same law from the Ministry's legal database or another body's compilation), extracts, an unofficial retyped text, compilations, and 6 texts of other ministries (Higher Education orders, food-safety law 28-07). A file name can reveal a mislabelled mirror: the OneDrive copy of the emergency pathways was the March 2023 file listed as a « mirror » of the 2023-2024 edition, though it is the earlier version.
- `list_computer_folders` returned no folder (2026-12-24): a folder attach was not offered to the cloud session, so messages are the channel.
- **Hand-over by pull request (2026-12-25):** for many files, the PC session pushes them to an `inbox/<date>-pc/` folder on its own branch with `manifest.json` (sha256) and a README, and opens a PR; the cloud session checks every file, catalogues it on its working branch, and the inbox branch is never merged (method 5b).

## Connectors

None is needed: `curl` and web search reach everything that is reachable. Cloud-browser connectors (e.g. TinyFish, Apify) might reach web.archive.org, but the owner's own computer does that for free.

## Checklist for the next search

1. Read the weekly issue « Nouveaux documents du Ministère à ajouter au wiki », or run `python3 scripts/crawl_sources.py --all --dry-run` (method 1).
2. `python3 scripts/sharepoint_list.py`, review `data/sharepoint_candidates.jsonl`, add what fits, append the rest to `data/sharepoint_skipped.txt` with a reason (method 2).
2b. Choose the words: `python3 scripts/search_words.py <theme or topic>` (French, Arabic, neighbours, ready links). A word that found something new goes into `data/search-words.yml`.
3. `python3 scripts/coverage.py` for the gaps, then a short web search with `allowed_domains` (no operators: method 3) for those gaps and for new MSPS sites or programmes.
3b. Re-read the WHO NCD grid for `Morocco` (method 8) and compare with the 48 files of 2026-12-24; check the watch list.
4. `python3 scripts/coverage.py <url>` for each lead, then de-duplicate (sha256, then page count + text) before adding; same text at another address → `mirrors`; new edition → `superseded_by` on the old one.
5. `archive_files.py` (stores the **original**, untouched: owner's rule, see `to-do.md`), `detect_lang.py` (needs `tesseract`), fill `pages`, `mkdocs build --strict`. Don't compress, and don't write bookmarks into `archive/`.
6. Sites that answer only from Morocco, and the owner's local folders: a request to the owner's PC session (method 9).
6a. Once a year, data.gov.ma: save the API lists and run `scripts/datagov_search.py` (method 6).
6b. Dead sites: the PC session downloads the `wayback` addresses of `wayback-wanted.tsv` (raw `id_` form) into an inbox branch; check and catalogue them (method 5b).
7. Add a dated line to this file, refresh CONTEXT.md §7.
