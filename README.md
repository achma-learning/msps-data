# msps-data

> Every guide, protocol, report, legal text, poster and health article from Morocco's Ministry of Health (MSPS), in one searchable wiki, sorted by theme, year and language, one click from the PDF.

**Quick start:** 1. `pip install -r requirements.txt` · 2. `mkdocs serve` · 3. open http://127.0.0.1:8000/msps-data/ and type in the filter box.

![The "Tous les documents" page filtered on "guide 2024"](./docs/assets/preview.png)

## MSPS helper (userscript)

### ➡️ [Install MSPS helper](https://achma-learning.github.io/msps-data/assets/msps-helper.user.js)

It needs the [Tampermonkey](https://www.tampermonkey.net/) extension first. In Chrome, also open the extension's details and turn on **Allow user scripts**. Updates then arrive by themselves. Each version is also kept as a [release](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true), with the file attached; a copy installed from there updates the same way.

On the ministry's sites and in Google results, it puts a label next to each document link:

| Label | Meaning |
|---|---|
| **nouveau** | not in the wiki yet |
| **wiki** | already in the wiki; click to open its page |
| **écarté** | seen before and left out on purpose |

A small panel counts the new documents and copies their links in one click. The script also repairs the ministry's broken `auth-` links. It only contacts this wiki, for the list of known addresses, and sends nothing about the pages you visit.

To try it, open the ministry's [Guides & Manuels](https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx) page. Guide in French: [Chercher sur le web](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur) · Code: [`msps-helper.user.js`](./docs/assets/msps-helper.user.js)

## What it is

A MkDocs Material wiki listing 2449 MSPS documents: national guides, treatment protocols, strategies, programme fact sheets, surveys (ENPSF, Santé en chiffres), epidemiological bulletins (back to 1990), 601 legal texts (laws, décrets, arrêtés, circulaires, many also in their Arabic version), the poison centre's (CAPM) conduites à tenir and all 53 issues of *Revue Toxicologie Maroc*, CAPM safety alerts, vigilance forms and lab fiches, Sehati posters and leaflets, the regional lists of rabies centres, and 249 Sehati health articles. Web pages are saved as PDF snapshots, so even content that was never a file has a backup. Mostly French, 459 in Arabic, 114 bilingual. No duplicates: when a document has several editions, all are kept, the newest is labelled *Dernière version* and older ones point to it. Documents made to be printed (posters, leaflets, one-page sheets) carry the **Affiche** label and are gathered on one page. The guides a GP in a *centre de santé* keeps at hand carry the **Guides2print** label and have their own page too. Each one has its own page with year, type, theme and language tags, and two buttons: **our backup copy on GitHub** and **the official MSPS link**.

What makes it different: **every PDF is backed up in this repo** (`archive/<theme>/`, 2.5 GB), so nothing is lost when sante.gov.ma moves or deletes a file. The whole site comes from one YAML file (`data/documents.yml`), and every official link has the broken `auth-` prefix removed.

## Install & run

Needs Python 3.12+.

```bash
git clone https://github.com/achma-learning/msps-data.git
```

```bash
cd msps-data
```

```bash
pip install -r requirements.txt
```

```bash
mkdocs serve
```

To build the static site into `site/`:

```bash
mkdocs build --strict
```

Clone size: about 5 GB because of `archive/` (2.5 GB of files, and git keeps its own copy). Pushing to `main` deploys to GitHub Pages through `.github/workflows/pages.yml` (set Settings → Pages → Source to "GitHub Actions" once).

## Usage

- **Find a document:** search bar at the top, or **Documents → Tous les documents** and type words in any order (`tuberculose 2024 guide`). Accents don't matter.
- **Browse:** by **Thème** (infectious diseases, mother & child, NCDs, statistics…), **Par année**, or **Par tag**.
- **Add one document:** append an entry to `data/documents.yml` (`id`, `title`, `year`, `theme`, `type`, `source`, `url`). The site rebuilds itself.
- **How the documents were found, and how to search again:** see [`search.md`](./search.md) (methods ranked by yield, dead ends, checklist).
- **List every file on sante.gov.ma that the wiki lacks** (through its public SharePoint API): `python3 scripts/sharepoint_list.py` → `data/sharepoint_candidates.jsonl`.
- **Check every source site for new documents:** the sites are listed in [`relevant-website.txt`](./relevant-website.txt). Every Monday a workflow checks them all by itself and lists what is new in one GitHub issue. To do it by hand, this re-crawls the ones not checked for 6 months (`--all` for every site):

```bash
python3 scripts/crawl_sources.py
```

- **Add one sante.gov.ma page by hand:**

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl
```

Only new URLs are added; your hand edits are never overwritten. Theme and type are guessed, so check them. Then back them up:

```bash
python3 scripts/archive_files.py
```

```bash
python3 scripts/snapshot_pages.py
```

```bash
python3 scripts/detect_lang.py
```

Backups are kept exactly as MSPS published them: no compression, and no bookmarks written into them (see *Three versions of each document* below).

- **Files the official sites deleted:** `python3 scripts/wayback_harvest.py` lists what the Internet Archive saved on the MSPS sites that the wiki lacks (needs access to web.archive.org).
- **Your own PDFs:** list them in a small manifest and run `python3 scripts/import_local.py manifest.yml --root <folder>`. They land in `archive/<theme>/`, never at the repo root (format in `docs/contribuer.md`).

Browsing sante.gov.ma yourself? Its links often go to `auth-www.sante.gov.ma` and die. [MSPS helper](#msps-helper-userscript) repairs them. If you only want the repair, [Sante.gov.ma – Fix auth- broken links](https://greasyfork.org/fr/scripts/569861-sante-gov-ma-fix-auth-broken-links) is enough.

## Three versions of each document

| Version | For | Where |
|---|---|---|
| **Original**, byte for byte as MSPS published it | printing | `archive/<theme>/` in this repo (**Copie GitHub** button) **and** one Internet Archive item per document (**Original sur l'Internet Archive** button). For the 224 older backups that were compressed or got bookmarks, the original is on the Internet Archive only, so git does not grow. |
| **Compressed copy**, same pages, fewer bytes | a local backup on your computer | `compact-<theme>.zip` in the [latest release](https://github.com/achma-learning/msps-data/releases/latest) |
| **Interactive copy**: bookmarks from the table of contents, a top bookmark *Accueil*, a **« Accueil » button on every page** (shown on screen, not printed), searchable text (OCR of scans) | reading on screen, and later AI search (RAG) | `interactive-<theme>.zip` in the [latest release](https://github.com/achma-learning/msps-data/releases/latest) |

Each document page has a **Copie compressée et interactive (zip du thème)** button that opens the latest release; the JSON/CSV exports give the direct zip addresses (`compact_url`, `interactive_url`). The first release, [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1) (all 12 themes): the compressed copy is 2.27 GB for 2.64 GB of originals (86 %); the interactive copy has 19,240 bookmarks in 899 of 1,660 PDFs and 363 scans made searchable by OCR. Most of the 761 PDFs without bookmarks are web snapshots or 1–3 page posters and notes, which need none. The biggest zips are those of *Maladies infectieuses* (780 and 846 MB): download them on Wi-Fi.

The two copies are rebuilt from the originals by **Actions → Build the backup and interactive bundles → Run workflow** (`.github/workflows/bundles.yml`). They are never committed: rewriting a file already in git makes the repo bigger, not smaller, because git keeps the old copy. Expect little saving from compression: about 4 % lossless, about 13 % at best, because most bytes are scans whose images are already compressed. To build them on your own computer:

```bash
python3 scripts/make_compact.py --theme mere-enfant
```

```bash
python3 scripts/enhance_pdf.py --catalogue --theme mere-enfant
```

They write into `build/` (needs `pip install pymupdf pikepdf numpy pyyaml ocrmypdf`, plus `ghostscript` and `tesseract-ocr-fra`/`-ara`).

## Second home on the Internet Archive

GitHub is one copy. The Internet Archive (archive.org, a non-profit library) holds a second, independent one, so the collection survives even if this repo disappears. The two fail for different reasons (a company's policy versus a non-profit's lawsuits or outages), so losing both at once is much less likely than losing either.

**1. Every original, one item per document (daily, automatic).** The workflow `.github/workflows/ia-originals.yml` runs every day at 02:41 UTC and on demand (**Actions → Internet Archive: originals and Wayback captures → Run workflow**):
- it uploads each document's original to its own archive.org item `msps-maroc-<id>`, with its title, year, language, theme and official address (`scripts/ia_upload.py`). One item per document: a complaint disables a whole item, so it would hide one document, not a whole theme;
- for the 224 modified backups it downloads the original again from the official address and checks its checksum first;
- it makes sure the Wayback Machine has a capture of each document's official MSPS address (`scripts/wayback_save.py`). That capture proves where and when MSPS published the file, which an upload alone cannot;
- it saves its progress in `data/ia_items.tsv`, `data/ia_errors.tsv` and `data/wayback_saved.tsv` and redeploys the wiki, so each document page gets its **Internet Archive** and **Wayback Machine** buttons.

**archive.org's pace sets the speed.** The logs of the first runs (20–23 Dec. 2026) show an anti-spam check: after a burst of 5–23 quick uploads, archive.org refuses new ones for about 46 minutes ("Please reduce your request rate … appears to be spam"), then accepts again. Nobody knows the safe speed, so the uploader measures it, the way TCP finds the speed of a network: it starts at one upload every 90 seconds, goes a little faster after each success, and halves its speed when refused. A refusal is retried on the same file after 3 minutes (short blips), then after 44 minutes (the penalty), so a block costs about 2 refused requests instead of 50–80. The workflow runs twice a day; at 70–80 originals a run (what even the old loop got), the ~1,430 left take one to two weeks; then a run finds nothing new and ends in a minute. A "timeout" is not a failure: archive.org often stores the file and answers late, so the uploader checks the item before sending again. On 23 Dec. 2026, 270 documents were on archive.org and 982 of 1,671 official addresses had a Wayback capture; Save Page Now refuses this account for now, so new captures wait for archive.org to lift that (see `manual-assistance.txt`).

**Privacy:** archive.org shows the email address of the uploading account in each item's public metadata, and prints it in its error messages (so it may appear in the public Actions logs; the uploader now hides it from its own output). The project's account uses an address without the owner's name. Keep that inbox alive: it is the only way to recover the account.

**2. A zip of the whole repo (every 3 months).** The workflow `.github/workflows/ia-snapshot.yml` zips the repo, uploads it to archive.org as the item `msps-data-maroc-snapshot-<date>`, and asks the Wayback Machine to save the wiki's main pages. It runs on 1 January, April, July and October, or by hand: **Actions → Snapshot to the Internet Archive → Run workflow**. It uses free archive.org keys (https://archive.org/account/s3.php) stored as the repository secrets `IA_ACCESS_KEY` and `IA_SECRET_KEY` (**Settings → Secrets and variables → Actions**; added 2026-12-19). The keys never appear in the repo. (The Wayback Machine itself saves web pages; a zip goes to an archive.org item.)

**By hand**, if the workflow can't be used:

1. Download the repo as a zip: **Code → Download ZIP** on GitHub, or https://github.com/achma-learning/msps-data/archive/refs/heads/main.zip (about 2.5 GB).
2. Rename it with the date, e.g. `msps-data-2026-12-16.zip`.
3. Sign in at https://archive.org and open https://archive.org/upload.
4. Upload the zip. Title: *MSPS Maroc — documents du Ministère de la Santé (snapshot 2026-12-16)*. Subjects: `Maroc; santé; Ministère de la Santé; MSPS; documents officiels`. Description: link to this repo and to the site. Same collection each time (Community texts).
5. Note the archive.org address of the upload as a `DONE` line in [`manual-assistance.txt`](./manual-assistance.txt).

First snapshot: [msps-data-maroc-snapshot-2026-12-20](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20) (2.25 GB). The next one runs by itself on 1 January 2027; note each snapshot's address as a `DONE` line in `manual-assistance.txt`.

## What's new

**Search that finds more, with the latest version first (1 January 2027).** An audit of the site showed that finding things was its weak point. Now an older edition says « (ancienne version) » in the results and comes after the current one: « calendrier vaccinal » opens on the 2027 calendar instead of the 2016 one. « organes » also finds « d'organes » (18 results instead of 6), and the search loads about 65 % less. The search still reads titles and notes, not the text inside the PDFs: that is the next big step (T085 in [`TRAJECTORY.md`](./TRAJECTORY.md)).

**30 documents found with the new search words (1 January 2027).** 29 legal texts, most of them decrees and orders that apply the 2022 health reform: territorial health groups (GST), the medicines and blood agencies, the Haute autorité de la santé, staff transfers between GST (July 2026), the 2026 rules on medicines, prices, pharmacies and medical devices, disability rights and card. Also the Ministry's 2008 review of iron, vitamin A and iodine deficiencies. All are linked by subject on « Les lois de la santé », with four recent issues of the Bulletin officiel (nurses' statutes, start dates of the GST) as links only, because they name people.

**Better search words (1 January 2027).** « Chercher sur le web » now says which words to search, in French and Arabic: santé, sanitaire, médical, professionnels de santé, établissements, médicaments, assurance maladie and their neighbours, each with a ready Google link. The same list ([`data/search-words.yml`](./data/search-words.yml)) drives the search scripts: it finds 83 % of our own titles, against 67 % before. [`search.md`](./search.md) now opens with a research guide: which methods brought the useful documents.

**HIV and hepatitis figures (1 January 2027).** *Liens utiles* now links ALCS (testing centres, clinics, yearly figures, publications) and explains how to read the numbers: prevalence from the Ministry's reports, test positivity from ALCS.

**The laws of the health sector on one page (1 January 2027).** « Les lois de la santé » lists the laws to know by subject, with what changed in 2026 (medicines code, CNOPS to CNSS). 14 documents added, so every law on the page has its copy here, among them the 2026 amendment of the medicines code and the health insurance code as updated in January 2026; also framework law 09-21 on social protection in French, and the Ministry's 2023 vaccination catch-up schedules for children under 6 (Guides2print).

**Health insurance and health data from data.gov.ma (30 December).** The State's open-data portal was read whole, 760 datasets, in French and Arabic. 33 documents added, all in their original file:
- **Health insurance (AMO)**: people covered, resources and spending by scheme since 2012 (ACAPS), with 77.1 % of the population covered in 2024 against 19.7 % in 2012; CNOPS figures for 2013, including long-term illnesses (ALD) by disease, and its studies on dialysis and childbirth; CNSS benefits paid in 2021 and 2022
- **Prices**: the CNOPS list of medicines and of reimbursed medical devices (2014, for reference only: current prices are in the AMMPS list)
- **Indicators**: inhabitants per doctor and per primary-care facility, life expectancy, hospital days (Ministry of Finance, to 2025), employees covered by health insurance (HCP, 2011-2025)
- **For your patients**: the 80 guidance centres for people with disabilities (COAPH), with address and telephone

*Liens utiles* links the health group of the portal and each body's page. The method, and what was left out, are in [`search.md`](./search.md) § 6.

**Notes for the next AI agent (30 December).** [`search.md`](./search.md) now opens with the limits we met, the mistakes that looked like success, and the problems still open, with who can settle each one.

**MSPS helper as a release (30 December).** The userscript is now published on the [Releases](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true) page, one release per version, with the file attached (first one: 1.0.0). A new version is released by itself when `@version` goes up (`.github/workflows/msps-helper-release.yml`); installed copies keep updating from the wiki, so nobody has to reinstall. The *latest release* link still opens the zips of compressed and interactive copies.

**The two public health schools, from a web archive (30 December).** The sites of ENSP (public health) and ISPITS (nursing and health techniques) no longer open. Old copies in the public archive Common Crawl gave 11 documents: the four ENSP tracks, family doctor included, the ISPITS bachelor's tracks with the training objectives of each option (nurse, midwife, laboratory, physiotherapy…), and a sheet on the study of free obstetric care. They date from 2020 to 2023: check them against the texts in force.

**The ministry's directorates, and 24 new documents (30 December).** *Liens utiles* now lists each central directorate with its page, its own site if it has one, and where its documents are. Only two have a site: human resources, and medicines (now the agency AMMPS). From AMMPS come 23 documents: the March 2026 forms to report a side effect (medicine, vaccine, device, reagent, cosmetic, food supplement), safety notes for health professionals (corticosteroids taken to gain weight, a-GLP1 bought online, FreeStyle Libre 3 sensors, tranexamic acid, doxorubicin, SpO₂ sensors in newborns), how a doctor gets the narcotics prescription book, seven circulars and the 2026 good pharmacy practice guideline. The 24th is the flu bulletin for week 51. The weekly check now reads three AMMPS pages too.

**The Ministry's human-resources directorate: 64 documents (26 December).** drh.sante.gov.ma does not answer outside Morocco, so the owner's computer fetched it: all 51 circulars of its list (absences and medical certificates, sick-leave medical control, work accidents, salary deductions, leave of absence, retirement, transfers, interns' and students' placements, continuing education, social dialogue, staff elections, and the yearly calls for the Hajj health mission and royal decorations), 3 publications (ISPITS rules, the sector's HR policy, the DRH strategy), the CAP 2021 guide, communiqués and three decrees from its library, among them the 2015 on-call allowance decree the wiki lacked. Every file was checked against its checksum and read in full (Arabic and French OCR of each scan); none lists people by name. Circulars carry the tag **drh-circulaires**; the yearly calls are linked as versions, so the latest one is marked. The wiki's *Guide des Actes* was a recompressed copy: it is now the DRH's original. **Liens utiles** links the Circulaires and Publications pages next to the Bulletin officiel. Exam announcements and result lists were listed, not fetched: the owner judged them of no use to the GP, and keeps the exam circulars and forms in a separate repo, [drh.sante---userscript](https://github.com/achma-learning/drh.sante---userscript).

**236 documents from the old Ministry sites, and the 2025 Carte Sanitaire fiches (26 December).** The owner's computer fetched from the Wayback Machine the 297 files picked from the Ministry's dead sites; 279 came back. Each one was checked against its checksum, then read, scans included (the year comes from the document, not the list), and **236 joined the catalogue**: the SMI-PF information system the health centre uses every day (user manual, procedures by programme, registers, daily sheets and monthly reports), the guides for acute flaccid paralysis, trachoma and surveillance case definitions, the notifiable-disease form, the circulars on free medico-legal certificates for women and children victims of violence, AMO, RAMED, narcotics and practice-of-medicine texts in French and Arabic, the 2nd national health conference (2013), and the offre-de-soins fiches of 2004 and 2007 for every region and province. 37 were left out: delegations of signature that name officials, pages of the Bulletin officiel that were not the text announced, pensions and veterinary law. One file, the *Plan d'action 2005-2007*, is damaged in the Wayback Machine (it stops at 196 of 233 MB): another copy is needed.

The **Carte Sanitaire 2025 fiches** are back too: the site moved them behind a web service that only its own page may call, and builds each PDF in the browser. The owner's computer saved the national fiche and the data of the 12 regions and 82 provinces; the wiki rebuilt each regional and provincial fiche with the site's plan and totals, checked word for word against the national one, and says so in a banner. The **2019 TB presentation** is now the original, found on Scribd by the owner.

**A second backup layer on every page.** Besides the GitHub copy, each document page now shows its Internet Archive copy (or says that its upload is pending), the Wayback Machine's captures of the official address, and a **« Sauvegarder sur la Wayback Machine »** button: one click asks the Internet Archive to keep a dated copy of the official file, so a document survives even if the ministry deletes it.

**MSPS helper, a weekly check, and three new ministry documents (26 December).** A userscript now marks every document link on the ministry's sites as *nouveau*, *wiki* or *écarté*, and copies the new ones in a click ([how to install it](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur)). The site publishes the list it compares with, `adresses.json`. The same comparison runs every Monday on all the source sites and keeps one GitHub issue up to date. Its first run found three files put online on 25 December, now in the wiki: the national **PrEP guide** and the national **hepatitis B guide** (both Guides2print), and the summary of the **ENPSF-MICS 2025-2026** survey. Behind the scenes: the crawler reads 4 pages at a time, knows the mirrors and the files left out, and says when a site answered with a robot check instead of its page (before, that counted as « nothing new »); publishing the wiki no longer downloads the 3.6 GB of backups; tests and the strict build run on every pull request.

**Files back from the Wayback Machine, through the owner's PC (25 December).** santejeunes.ma blocks every script, so the owner's own computer fetched its files from the Wayback Machine and handed them over in a pull request (#39), with a checksum for each. They were checked one by one, the year read in each file rather than taken from the site's list, and **23 school- and youth-health documents** were added: the 2011 strategy and activity guide, the Espaces Santé Jeunes manuals (2012, and the final 2020 version, which corrects page 25 of the copy we had), the school-screening manual for the health team (Guides2print), five circulars (1997 to 2021), the GSHS 2016 and GYTS 2006 reports, a parents' survey and training modules. The **original of *Revue Toxicologie Maroc* n° 36** replaces our compressed copy. The Wayback lists of sante.gov.ma, CAPM and Sehati (10,584 files the wiki lacked) were sorted into **`wayback-wanted.tsv`**: 297 files worth fetching, the GP's first (the SMI-PF registers and procedures, surveillance guides, circulars). Sixteen Sehati files on that list were still online and are now in the wiki: the **national hepatitis C guide (2022)**, posters and leaflets on antibiotics, diabetes and the diabetic foot, breastfeeding, mpox and more. `wayback_harvest.py` no longer marks every sante.gov.ma file "keep" (it read « sante » in the site's name) and fetches the full lists. Legal AI, Adala Search and the move off MkDocs are paused at the owner's request.

**SOMIPEV in the wiki, and the 2027 vaccination guide (owner's request, 25 December).** The guidelines of the Société marocaine d'infectiologie pédiatrique et de vaccinologie are now catalogued under the tag **SOMIPEV**: the paediatric antibiotic guide (2008 to 2023), the vaccination schedules (2016 to 2027, and the schedule for people never vaccinated), catch-up, and the recommendations on bronchiolitis, diarrhoea, urinary infections, meningitis, pneumonia, bone and joint infections, Shigella, childhood tuberculosis and school infectious diseases. Each old edition points to the newest. The *Guide pratique de vaccinologie 2027* (308 pages; its page lists the GP sections: catch-up, false contraindications, special situations, schedules) and a new 2027 antibiotic guide are archived too: their somipev.ma links lead to public Google Drive files, checked byte for byte (size, sha256, pages). The 2027 antibiotic guide joins the GP's desk set (Guides2print). SOMIPEV's schedule is the private-sector proposal; the official schedule is still the Ministry's national calendar.

**Seven Bulletin officiel issues found with BO Search.** A search of 36 GP and Ministry topics in the State's BO search engine found texts the catalogue lacked. Each one is added as the whole official issue, with the page of the text: the 1959 mental-health dahir, law 09-08 on personal data, the 1996 narcotics table, the 2026 decree on the Ministry's remit and organisation, the 2025 model statute of health professionals in the GST, the four 2025 arrêtés applying the death-certificate decree (certificate model, fee of delegated doctors), and the 2026 arrêté on on-call pay. Leads not added are listed in TRAJECTORY (T066).

**Searching the Bulletin officiel.** *Chercher sur le web* now explains [Bulletin Officiel Search](https://bo.ai.mmsp.gov.ma/), the State's search engine for the BO (Arabic edition, page by page). Every search is a link you can keep: several `q=` terms are joined by OR, required words by AND, and a link can add a date range, newest-first sorting or a page number. The page has ready searches for the GP: Ministry of Health texts, Ordre des médecins, death certificate, notifiable diseases. Two texts missing from the catalogue were found this way: the 1959 mental-health dahir and law 09-08. `scripts/bo_search.py` builds the links. The State's other AI tools (Idarati AI; Legal AI, coming soon) are on *Liens utiles*: issues #33 and #35.

**Medicines: three more AMMPS databases, as data.** The *Liste marocaine des médicaments* (9,954 presentations with public price PPV, hospital price, AMM and marketing status, princeps/generic/biosimilar), the *Médicaments retirés* (869) and the *Vaccins libérés* (179 vaccine-lot certificates, 2023) are in the wiki as JSON, exported from the AMMPS pages by `scripts/ammps_export.py` (one request per page; it also writes a CSV for Excel). Method in `search.md`.

**Two originals restored, regional health groups linked.** The seasonal-flu poster (Sehati serves it again, checksum identical to the recorded original) and the Morocco–WHO cooperation strategy 2023-2027 (WHO's own file from its IRIS repository) replace their compressed copies; 2 originals are still missing. *Liens utiles* now lists the **groupements sanitaires territoriaux** (GST, law 08-22) that group the CHU, hospitals and centres de santé of a region (Rabat-Salé-Kénitra, which now holds the CHU Ibn Sina, Tanger-Tétouan-Al Hoceïma, Fès-Meknès); the ANAM link points to its archived site, closed in 2026.

**Plans written down.** Leaving MkDocs before Material for MkDocs' end of life (5 May 2027): issue #31, switch by 5 April 2027. The initial goal, kept in view in TRAJECTORY: a drawer in each centre de santé with the documents in digital and printed form, and the posters on the walls. Learned-society and partner-only documents stay out (only official data); their sites stay linked.

**Liens utiles: names are links, and the sites a GP must know come first.** In every table the organisation's name is now the link itself (CAPM, Sehati, INH, AMMPS, the CHU, the faculties, ANAM, CNSS, CNOPS, SOMIPEV, the WHO bases), as was already done for the Fondation Lalla Salma and the ONSSA. A new block under *L'essentiel*, « À connaître aussi, pour la pratique », gives the AMMPS generics list and drug alerts, the Bulletin officiel, Adala (consolidated legal texts), the Institut Pasteur du Maroc, the CNSS and CNOPS, and the WHO country page. Each address was opened first; sites with no confirmed address (Ordre des médecins, Haute Autorité de la santé, CNTS, CHU of Agadir and Laâyoune) are named as such, and the Ordre's laws link to the wiki.

**Ultimate plan written down.** TRAJECTORY and CONTEXT now say where the data is going: a health chatbot for the GP in a centre de santé, or a RAG assistant on Morocco's official, up-to-date guidelines. Not now: for now the work is gathering the data.

**Medicines: the AMMPS.** The medicines agency's *Répertoire des médicaments génériques* (draft edition of January 2026) is in the wiki as data: 2,450 medicines in 674 groups, each reference brand with its generics, so a GP can find the generic of a brand or the other way round. The site offers no file; the owner exported its 16 pages with a userscript, kept in `scripts/userscripts/` so the export can be redone. *Liens utiles* now lists the AMMPS databases (generics, the Moroccan medicines list, withdrawn medicines, alerts, vigilance), two unofficial but handy drug sites (medicament.ma, asafar.net, to check against the AMMPS), and the SOMIPEV, the paediatric infectious-disease society.

**Extracts to print (owner's brief, 24 December).** Posters, forms and tables cut out of the 2021 national guide on HIV in children: the 6 flowcharts (diagnosis before and after 18 months, treatment failure, prevention of mother-to-child transmission in the delivery room, the exposed newborn, the 2016 algorithm for needle-stick and sexual exposure), the 5 registers and forms of annex 6 (including the notification form for HIV in a child under 15, V3), and 9 tables a GP uses (when to suspect HIV, WHO stages, cotrimoxazole, follow-up, ARV side effects, newborn prophylaxis, vaccination, referral centres). Each one is the original page on an A4 sheet, nothing redrawn or retyped, with its source, page and version. The 2016 needle-stick algorithm carries a warning: the 2023 national guide replaces it, and its poster is extracted too. They are listed on the guide's page and on the *Affiches* page. `scripts/make_extraits.py` rebuilds them from `data/extraits.yml`. The *Guide pratique de vaccinologie* 2027 the owner sent is a learned-society book with no licence: it is not put online (TRAJECTORY T065 lists its GP chapters with their pages).

**The owner's OneDrive, first pass.** Claude on the owner's PC listed about 50,000 files and sent the 56 official ones the wiki lacked by checksum. 13 are new: the Ministry's January 2026 circular on diabetic patients fasting during Ramadan (risk score before Ramadan, treatment changes), the 2026 national guide on acute rheumatic fever and rheumatic heart disease, the Ministry's review n° 2 (2022-2023), the first version of the neuro-cardiovascular emergency pathways (it had been filed by mistake as a copy of the 2023-2024 edition), the Arabic GRH guide, law 33-21 (foreign doctors) in French and Arabic with its two decrees, the Arabic texts of laws 08-12 and 65-00 and of decree 2-15-447, the April 2026 decree on the status of medical, pharmacy and dental students, and order 827-12 on lab tests outside the nomenclature. 4 more were the lost originals of files the wiki only held in modified form; they now replace them. 17 were already on archive.org byte for byte, and the rest were duplicates, extracts or texts of other ministries.

**Also from the owner, 24 December:** the Ministry's presentation of its digital platforms (Sehati, Santé Jeunes, Chikaya Santé, telemedicine, shared patient record; Marrakech, 2023), and the original file of the 2021 paediatric HIV guide, which replaces a copy that had bookmarks written into it (8 originals are still missing).

**Carte Sanitaire 2025: the whole dataset.** The Carte Sanitaire answers only from Morocco. Claude on the owner's PC saved the 2025 dashboard and the 16 tables behind it: the 3,773 public facilities with their category and coordinates, public staff by facility and specialty (15,631 doctors, 41,792 paramedical, 2,717 administrative, 8,141 technical), hospital beds and theatres, 5,536 pieces of heavy equipment, 1,455 ambulances and SMUR, the private sector (18,542 doctors by specialty, 475 clinics, 10,596 pharmacies, 859 labs), and population ratios by province. One zip entry, theme *Statistiques*; the files are kept as the site served them.

**« Liens officiels » becomes « Liens utiles ».** The page lists more than the Ministry's own sites (CHU, faculties, health insurance, WHO bases, data), so *Liens utiles*, the usual French name, fits it. Old links still work: the old address forwards to the new one. New rows:
- the **INH** (lab manuals, bulletins) and **santejeunes.ma** (school and youth health) among the Ministry's sites
- the **ONSSA**, for the joint orders signed with the minister of Health (iodised salt, fortified flour, food labelling)
- two WHO bases where the Ministry deposits documents: maternal, newborn, child and adolescent health policies, and **GIFNA** (nutrition)
- a new *Offre de soins* block: data.gov.ma's lists of every primary-care facility and public hospital, and the Carte Sanitaire's fiches

santejeunes.ma turns away scripts with a bot check, but **Common Crawl** kept copies: 5 files added from it (the 2012 circular relaunching the Espaces Santé Jeunes, the 2005 university-health circular, the head-lice brochure for schools, the 2019 screen-addiction fiche, the 2021-2022 catalogue of school-health materials), and the site's library pages, which list its whole collection. The 39 documents the wiki still lacks (HEADSS adolescent interview, school-health circulars, 2025 school-catering guidelines, youth surveys) are listed in `manual-assistance.txt`, to download by hand. The *Chercher sur le web* page now has ready-made queries for the Ministry's other sites.

**Laboratory: the INH's manuals.** The Ministry's national hygiene institute (INH) publishes its manuals on inh.ma, which turns away scripts that do not look like a browser. 12 added, among them:
- the **sampling manual**: for each test, which tube, how to keep and send the sample, the request form
- the TB network's **microscopy (bacilloscopie)**, culture and drug-susceptibility manuals
- the drinking-water analyses guide and the environment sampling manual (water, food, surfaces)
- the lab metrology (2025), construction (2018) and supervision guides, the glossary, the lab emergency manual, the INH's strategic plan 2017-2021

**Pregnancy, family planning, child health, youth: 30 Ministry documents found in WHO's databases.** Morocco deposits its own guides with WHO; reading those deposits gave:
- **new editions** that replace what the catalogue had: the prenatal follow-up manual **2021** (eight-contact model, replaces 2011), the breast and cervical screening **provider guide 2020** (replaces 2011), the healthy-child algorithm 2012, the PCIE training modules 2015 and the *Classe des parents* 2019. Guides2print moves to the newest edition; the old one is marked *ancienne version*
- the family-planning **decision tool** for providers (2011) and the **DIU trainer's guide** (2015), essential mother-newborn care (2018), nutrition recommendations for children under 5 (2019), three circulars (free prenatal tests, free delivery and caesarean, HIV screening in pregnancy), the violence-against-women-and-children guide, the 2012 revised **STI syndromic algorithms**, the Espaces Santé Jeunes manual, the full Plan Santé 2025, the WHO-AIMS mental-health report and two INH bulletins
- 35 more official addresses for documents we hold (`mirrors`), and two fixes: the PCIE guide is the 2016 edition, and the *Guide de planification familiale* is the *Critères de recevabilité* of 2019

**Where the health centres and hospitals are: the Carte sanitaire's own tables.** The Carte Sanitaire site answers only from Morocco, but its data is elsewhere:
- on **data.gov.ma**, the Ministry's spreadsheets: every primary-care facility (3,248 ESSP, end 2025) and every public hospital (184) by region, province and commune with its category, the private sector's counts, and the 2024, 2022, 2020, 2013 and 2011 versions
- in **Common Crawl**, old server-rendered *Fiches sur l'offre de soins* (national 2017-2021, one region, one province): staff, beds, heavy equipment and coverage ratios, and the official definition of each kind of facility. A new script, `scripts/commoncrawl.py`, fetches such old copies when the Wayback Machine does not answer

**Nutrition and food law: six joint orders signed by the minister of Health.** Read from WHO's nutrition-policy base (GIFNA) and the ONSSA regulation pages:
- **salt iodisation**: the first text (1996), the salt specifications (2010) and the iodine content, 20-40 mg/kg at the factory and at least 15 mg/kg on sale (2009)
- **flour fortified with iron and folic acid** (2019): against iron-deficiency anaemia and neural-tube defects
- **nutrition labelling** of pre-packed foods (2016): useful for teaching diabetic, hypertensive or obese patients to read a label
- **medical surveillance of food handlers** (2013): what the hiring check includes (chest X-ray, stool culture and parasitology, throat swab), the check every six months, and the diseases that keep a worker off the job. The text behind the aptitude certificate a GP signs

**Formation continue: every faculty of medicine, its DU/DIU page, and a new tag.** The *Liens officiels* page (now *Liens utiles*) has a new section 5:
- the **21 faculties of medicine** of Morocco, 13 public (Rabat, Casablanca, Fès, Marrakech, Oujda, Agadir, Tanger, Laâyoune, Béni Mellal, Guelmim, Errachidia, Kénitra, Settat) and 8 private or non-profit (UM6SS, UIASS, UIR, UM6P, UEMF, UPM, UPSSA, UIC), each with **two links**: its site, and the page where it announces its DU, DIU and certificates
- the **DU/DIU a GP needs**, in the order GPs name their training needs: emergencies, ultrasound (including Fès's obstetric ultrasound DU *for GPs*), diabetes, mental health and psychotropics, dermatology, pregnancy and contraception, prescribing, then ECG, pain, nutrition, sport, occupational health, geriatrics, vaccinology, family medicine
- a new tag **formation-continue** on the Ministry's own training material (PCIME modules 1-7, the vaccination training manual, the contraceptive logistics module, the cholera and food-safety training guides, the diabetes patient-education courseware)

**HCP: 17 census and survey files for denominators.** Population and households **for each of the 33,189 rural douars** (with the distance to the health centre: the catchment area of a rural CS), indicators by commune, the RGPH 2024 summary, the 2024-2060 projections, elderly people, disability, the mortality table and the 2025 family survey (fertility, contraception).

**Cancer: 12 documents from the Fondation Lalla Salma's library, and a new tag.** The foundation ([contrelecancer.ma](https://www.contrelecancer.ma/fr/)) makes the cancer plans, screening guides and registries with the Ministry. From its [document library](https://www.contrelecancer.ma/fr/documents/):
- the **Grand Casablanca cancer registry** reports for 2004, 2008-2012, 2013-2017 and 2018-2021 (the 2005-2007 one was already here): incidence by age, sex and site
- the national **palliative-care guide** for cancer patients (2018), the IARC evaluation of the **breast and cervical screening programme** (2019), the 2010 list of **tobacco-cessation clinics**, and the five 2009 study volumes behind the 2010-2019 cancer plan
- the 2011 **breast and cervical cancer screening guide** was already in the wiki under a wrong title (*Programme national…*, 2018): renamed; the entry that held the title is the communication strategy and counselling guide
- a new tag **Fondation Lalla Salma** marks the 21 documents made with the foundation

**Surveys of young people and adults, from WHO's NCD microdata repository:** 13 reports and fact sheets of the Ministry's surveys: youth tobacco (**GYTS** 2001, 2006, 2010, 2016), school health (**GSHS** 2006, 2010, 2016 and Fès 2023, school health policies Fès 2023) and the **STEPS** 2017-2018 fact sheets (the full STEPS report was already here; WHO's copy with the questionnaires is now a second download).

The *Liens officiels* page is reorganised by priority: the essentials first, then the ministry's other sites, the **CHU**, health insurance (ANAM, CNSS, CNOPS), partners, the WHO databases with archived copies, and **data on Morocco** (GLOBOCAN fact sheet, IHME/GBD profile, HCP population).

**33 new documents, 32 of them from WHO's databases and its partners', where the ministry files its own documents.** sante.gov.ma is now fully read (its 3,681 files gave only 2 new ones), so the search moved to the places where MSPS deposits documents that are not on its site:
- the **national TB guide, 2nd edition 2025** (218 pages, for health professionals), uploaded on 22 December 2026
- RBPM for the long-term illnesses **ALD 6** (type 2 diabetes), **ALD 9** (type 1 diabetes) and **ALD 39** (cervical cancer, breast cancer protocol)
- the **HTA flowcharts** (diagnosis, follow-up, treatment adjustment), the diabetes screening and insulin flowcharts, three HTA and cardiovascular-risk posters for professionals, a physical-activity guide for professionals (2021) and the *guide MNT* for primary-care staff (2016): 14 joined **Guides2print** (now 97)
- national plans (diabetes, cardiovascular diseases, eye diseases, oral health, tobacco, healthy lifestyle, antimicrobial resistance 2018), the 2021 health-financing strategy, tobacco law 46-02 and two decrees
- other-language versions of plans we had in French: TB 2024-2030, HIV 2023 and cancer 2010-2019 in English, cancer 2020-2029 in Arabic

They came from the [WHO NCD Document Repository](https://extranet.who.int/ncdccs/documents/Db) (search « Morocco », in the current tab and in the **Archives** tab: 59 files, 27 new, 26 copies of known files kept as extra download buttons, 7 out of scope), [Morocco's page in the WHO Country Planning Cycle Database](https://extranet.who.int/cpcd/national-health-policy-strategy-and-plan/countries/mor/planning-cycles), WHO's library of national AMR plans and the ICCP cancer-plan portal. All are listed on the *Liens officiels* page. The new tag **Base OMS NCD CCS** marks the 48 documents also kept in the WHO NCD base. `search.md` now says which web-search operators really work (in the agent's search, only the domain filter does) and how to search these databases; `scripts/coverage.py` lists the GP topics that still have no document.

**Uploads that respect archive.org's pace.** The first runs were green but archive.org refused about 300 uploads a day as too fast. The uploader now spaces its uploads, waits out each refusal and retries the same file, checks after a timeout instead of uploading twice, zips a PDF that archive.org rejects as malformed, and lists what failed in `data/ia_errors.tsv`. Each document page also links to its theme's compressed and interactive zips.

**A second home for every original, on the Internet Archive.** A daily workflow gives each document its own archive.org item, plus a Wayback Machine capture of its official address as proof of publication. For 213 of the 224 older backups that were compressed or got bookmarks, the original is downloaded again and checked, and lives there instead of growing the repo by 1.85 GB. Each document page gets the buttons *Original sur l'Internet Archive* and *Capture Wayback Machine*.

**Three versions of each document.** The original stays in the repo for printing; a compressed copy (local backup) and an interactive copy (bookmarks from the table of contents, an « Accueil » button on every page, OCR of scans) are built on GitHub's servers into a Release. See *Three versions of each document* above.

**118 more documents from the 215 sub-sites we had missed, and a page for the GP in a health centre.** sante.gov.ma has 226 sub-sites, not 11: a second SharePoint method lists them all. Their 1,232 unknown files gave 118 new documents, stored exactly as MSPS published them:
- 111 legal texts, among them the **Arabic versions** of the AMO, RAMED, organ-donation and blood-donation texts (titled in Arabic with a French gloss)
- **arrêté 2519-05** on pregnancy follow-up (4 prenatal visits, 3 after delivery), in French and Arabic
- the national **pharmacovigilance form** (adverse drug reaction report, now in Guides2print)
- texts on training institutes, health professions (1953–1996), hospital waste, blood transfusion, water and environment
- the 2008–2012 sector strategy, the Carte sanitaire definitions, an AMO FAQ for professionals

222 other addresses of known files became extra download buttons; 807 files were left out with a reason. The new page **Le centre de santé en pratique** lists, activity by activity (vaccination, pregnancy, chronic diseases, TB, notifiable diseases…), the documents a GP uses, with the key rules. It was built from what a real level-1 centre uses (an internship report, not published). Arrêté 683-95 (list of notifiable diseases) joined Guides2print (now 84).

**572 more documents from the whole sante.gov.ma file store.** sante.gov.ma's SharePoint answers anonymous API requests, so we listed every file in every library (6,809 files), not only those linked from a page. After removing tenders, CVs, speeches, duplicates and non-MSPS files, 572 were new:
- 107 legal texts, with their full official titles
- the TB programme's registers and forms
- the PCIME modules and algorithms
- the *Bulletin épidémiologique* from 1990 to 2003
- the INH bulletins
- the 2011 and 2018 ENPSF reports
- the Ebola, H1N1, Zika, COVID and Mpox procedures
- the 2023 rabies-centre lists and the 2025 vaccination-centre lists
- the 2026 death-certificate model

6 joined **Guides2print** (now 82), and 153 other addresses of known files were added as extra download buttons. Every search method we used is written up in [`search.md`](./search.md).

**Guides2print, the GP's desk set:** a new label for the **76 guides a general practitioner in a *centre de santé*** (primary-care centre, ESSP) prints and keeps at hand. They cover:
- consultation protocols (TB, HIV, hepatitis C, diabetes, hypertension and cardiovascular risk, the child's respiratory infections, rheumatic fever)
- screening and vaccination
- the level-1 care pathways (*filières de soins*)
- poisonings (CAPM)
- notifiable diseases and the death certificate
- the essential-medicines list

They sit on one page, **Documents → Guides2print**, sorted by theme with page counts (about 4,500 pages in all), and each one carries the **Guides2print** tag. A new search for documents added 4: a corrected 2020 edition of the TB algorithms (page 16 redrawn), the 2010–2019 national cancer plan summary, and 2 circulars from 2016.

**Second batch of owner uploads checked (sante.gov.ma + Sehati zips, 44 documents):** 42 were already in the wiki, byte for byte or as the same document. One was new: the **2017 edition (5th) of the national essential-medicines list**, gone from sante.gov.ma, now kept as the old version of the 2019 edition. A US CDC growth chart was left out (not an MSPS document).

**Data for machines and AI:** the whole catalogue is published as [`documents.json`](https://achma-learning.github.io/msps-data/documents.json) and [`documents.csv`](https://achma-learning.github.io/msps-data/documents.csv), with an [`llms.txt`](https://achma-learning.github.io/msps-data/llms.txt) guide for AI tools. Also new: official population data from the HCP (2024 census) for computing health indicators, and the Carte Sanitaire link.

**Affiche label, rabies centres, nothing missing:** documents made to be printed carry the **Affiche** label and have their own page; the 12 regional lists of rabies centres are in; the 2010 national health accounts came back from the Wayback Machine, so every document now has a backup. Files that need a human to fetch them are listed in `manual-assistance.txt`.

**Posters, alerts and articles:** CAPM safety alerts, vigilance forms and bulletins, and every Sehati health article are now in, saved as PDF when they were only web pages (991 documents, 990 backed up). The CAPM analysis catalogue, deleted upstream, came back from the Internet Archive. Earlier: 254 legal texts, the full *Revue Toxicologie Maroc*, language tags, and `relevant-website.txt` re-checked every 6 months.

## Later

Planned, not started (details in [`to-do.md`](./to-do.md)):
- A page on the grades of public-sector doctors (T079).
- Large files hosted on the Internet Archive only, once the repo nears 4.5 GB.
- AI search over the whole collection (RAG, issue #15).

## Why I built this

The Ministry publishes great material, but it's spread over a dozen SharePoint pages, half the links are broken, and finding "that 2024 TB guide" takes ten minutes. I wanted every MSPS PDF I find in one place, sorted, searchable and downloadable.

## License

_No license file yet._ The documents belong to the Ministère de la Santé et de la Protection Sociale (and its bodies named on each page: CAPM, Sehati…). This repo keeps backup copies so they stay available. It is not an official site.

## See also

- [`CONTEXT.md`](./CONTEXT.md): for AI assistants joining the project
- [`TRAJECTORY.md`](./TRAJECTORY.md): the final goal and the to-do list
- [`search.md`](./search.md): how the documents were found, and how to search again
- [`to-do.md`](./to-do.md): later work, starting with the most important rule: three versions of each document (original for printing, compressed for a local backup, interactive for browsing)
