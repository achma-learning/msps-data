# Changelog

Everything notable that changed in this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The wiki has no version number: it is published at every merge, so each section is a date. The userscript "MSPS helper" has its own number (`@version`) and its own [releases](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true).

**How to read this:**
- The whole history is here and nothing is ever deleted. Search it (`Ctrl+F`) for a document, a site, a file name or an error.
- `(#66)` is the pull request that brought the change: `https://github.com/achma-learning/msps-data/pull/66`.
- An error you see now: look in [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md) first.

**How to add a line:** under the date of the day, in the order Added, Changed, Deprecated, Removed, Fixed, Security, Broken. Two lines at most. Say what changed for the reader and why; for a fix, what was seen and what caused it. Cite the pull request, not the commit: the commit number does not exist yet when the line is written. Never rewrite or shorten an old entry, except to correct a fact, and say so.

Entries up to pull request 66 come word for word from the README, where the history was kept until 1 January 2027. Their date is the day their pull request was merged. Numbers in them are those of that day. Small changes that the README never told are only in `git log`.

---

## 2027-01-01 — project files

### Added
- `CHANGELOG.md`: the history filled half of the README, and finished tasks had no place to go. `(#67, T094)`
- `TROUBLESHOOTING.md`: each exact error met so far, its cause and its fix, which were spread over several files. `(#67, T094)`
- `TRAJECTORY.md`: milestones with « you are here », and a section for what waits on someone. `(#67, T094)`

- The Monday job adds the documents that the owner ticked, without AI: it only made a list, and nothing was added between two chats. Each file is checked first (a real file, from a known site, not one we hold). Once a month it also reads the full file library. `(#70, T096)`
- `data/weekly-checks.tsv`: one dated line a week (sites read, no answer, added, size of the repository), which also keeps GitHub from stopping the scheduled jobs after 60 quiet days. `(#70, T096)`
- `ia-yearly.yml`: one full copy a year on the Internet Archive, « msps-data yearly 2026 », in place of one every 3 months. `(#70, T097)`
- `AGENTS.md`: the rules for any AI assistant. They were in `CLAUDE.md`, which Antigravity ignores, so another assistant started without them. `CLAUDE.md` now only points there. `(#71, T100)`
- Dated reminders (`.github/reminders/`, `reminders.yml`): a GitHub issue opens by itself for each yearly check or deadline. Until now they lived in one AI account or in nobody's calendar. `(#71, T100)`
- Private copies of the documents waiting for a tick, in the repository `msps-waiting-room`: until now a file that the ministry removed before the tick was lost. `(#72, T101)`
- `TRAJECTORY.md`: the final tool has a name, « Santé AI », a model (the State's AI tools) and its conditions. A note only, nothing is built. `(#74, T038)`
- `TRAJECTORY.md`: the role of « Santé AI »: an « adjoint » that can disagree, text and page in hand; a human validates and takes the responsibility. `README.md`, `CONTEXT.md` and `to-do.md` say the same. `(#75, T038)`
- `README.md`, `CONTEXT.md`, `TROUBLESHOOTING.md`: Antigravity was tried: it loaded the rules of the four repositories and named the right tasks. Its one error and the fix are written down. `(#76, T100)`
- `REPOSITORIES.md`: one map of the four repositories, linked from each `AGENTS.md`. An assistant that opened one of them could not know how the others fit. `(#73, T102)`
- `.github/rulesets/protect-main.json`: the rule to import was only in a chat. `(#71, T098)`
- `scripts/offline_backup.py`: an offline copy on a USB drive, and the test that rebuilds everything from it. `(#70, T098)`

### Changed
- `REPOSITORIES.md` says which list of saved documents lives in which repository, now that they are in three. `(#83)`
- MSPS helper 1.4.0: « Chercher sur tout le site » reads the lists of the DRH site one by one and shows the files that the private archive does not have yet; until now each page had to be opened by hand. It starts on a click only, and stops if the site refuses. `(#PRNUM)`
- MSPS helper 1.3.0: « Connecter GitHub » reads the lists of the two private repositories (DRH archive, waiting room) with the sign-in already open in the owner's browser, then again by itself once a day; picking the files by hand was a chore. If GitHub signs out, the last lists still serve and the panel says so. No password or token is kept. `(#83)`
- MSPS helper 1.2.0: a 🔼 button in its window updates the script, with the same sign and words as the DRH userscript; the only ways were the extension's menu or waiting. `(#82)`
- MSPS helper 1.1.0: the panel moves to the left, because it hid the DRH userscript, and folds into a small wiki icon; a color and a word tell where a document already is (wiki, DRH archive, waiting, left out, nowhere). The private DRH list is loaded by the owner from their computer, never published. `(#80)`
- Internet Archive uploads: one try a week while it refuses us (it was 14 refused requests a day), then 40 documents a run, one every 5 minutes. `(#70, T041)`
- `manual-assistance.txt` opens with what still waits for the owner, most useful first; the finished requests are at the end, by date. Before, open and finished lines were mixed. The message to archive.org is ready to copy and up to date. `(#69)`
- `README.md`: *What's new* keeps the latest change only. `(#67, T094)`
- `CONTEXT.md`: it is corrected section by section, never rewritten whole, and no longer has a line limit, so that no hard-won fix gets lost. `(#67, T094)`

### Fixed
- MSPS helper 1.3.1, after the first try on the live site: links broken on the ministry's site were shown as « nouveau », and now say « lien mort »; « Liste d'attente injoignable » showed while GitHub answered, probably because the overflow file is empty most weeks. `(#84)`
- Weekly issue: beyond 80 waiting documents, the rest was forgotten if its page disappeared, and long addresses could make the text too big for GitHub. The rest now waits in `data/new-documents-waiting.jsonl`. `(#71, T100)`
- Weekly check: when it broke, it left no dated line, and two months of breakdown could have stopped every scheduled job. It now leaves one. `(#71, T100)`
- The Internet Archive job stayed green when every upload was refused (13 runs from 25 to 31 December). It now turns red. `(#70, T041)`
- Document pages and JSON/CSV exports showed the theme-bundle zip button and URLs even for the 753 documents absent from the 20 December release. The hook now checks `data/bundles.tsv`, which `bundles.yml` refreshes from each release's reports via `scripts/bundles_index.py`. `(#77, T089)`
- The zips of 20 December lacked 753 documents. Rebuilt: `bundles-2027-01-01-2` holds all 2,449, and their zip buttons are back. `(#81, T089)`

---

## 2027-01-01

**The 2026 law on the Order of physicians, and four Arabic texts (1 January 2027).** Law 045-26 (BO 7533) was missing. It is not in force yet, and the laws page says what it waits for. Added with it: law 08-12 updated to August 2026, laws 43-13 and 44-13 in Arabic, law 131-13 consolidated in 2023. The page also says which articles the GST law (08-22, article 21) changed, which none of these copies show. `(#79, T104)`

**The essentials on one page (1 January 2027).** « [L'essentiel](https://achma-learning.github.io/msps-data/essentiel/) », second in the menu, lists 13 basic texts for new recruits and current staff: medicine, surgery, nursing, rights, on-call, sick leave, transfers. Each has a simple name in French and Arabic and one line to remember. A second page sets the French rules for doctors and nurses beside ours, for comparison. `(#78, T103)`

**Two catalogue fixes (1 January 2027).** The civil-service statute was dated 1966 from a wrong title; the page itself says 24 February 1958. The 1960 rules on nursing are now marked as old: law 43-13 repeals them (article 56). `(#78, T103)`

**Four health laws exist in Arabic only (1 January 2027).** « Les lois de la santé » now says that we found no official French text of laws 07-22, 08-22, 09-22 and 11-22, searching up to the issue of 14 December 2026, and how to check again. *Liens utiles* links the search engine used: Legimaroc, the full text of the Bulletin officiel since 1912. `(#68, T095)`

**Search that finds more, with the latest version first (1 January 2027).** An audit of the site showed that finding things was its weak point. Now an older edition says « (ancienne version) » in the results and comes after the current one: « calendrier vaccinal » opens on the 2027 calendar instead of the 2016 one. « organes » also finds « d'organes » (18 results instead of 6), and the search loads about 65 % less. The search still reads titles and notes, not the text inside the PDFs: that is the next big step (T085 in [`TRAJECTORY.md`](./TRAJECTORY.md)). `(#66)`

**30 documents found with the new search words (1 January 2027).** 29 legal texts, most of them decrees and orders that apply the 2022 health reform: territorial health groups (GST), the medicines and blood agencies, the Haute autorité de la santé, staff transfers between GST (July 2026), the 2026 rules on medicines, prices, pharmacies and medical devices, disability rights and card. Also the Ministry's 2008 review of iron, vitamin A and iodine deficiencies. All are linked by subject on « Les lois de la santé », with four recent issues of the Bulletin officiel (nurses' statutes, start dates of the GST) as links only, because they name people. `(#65)`

**Better search words (1 January 2027).** « Chercher sur le web » now says which words to search, in French and Arabic: santé, sanitaire, médical, professionnels de santé, établissements, médicaments, assurance maladie and their neighbours, each with a ready Google link. The same list ([`data/search-words.yml`](./data/search-words.yml)) drives the search scripts: it finds 83 % of our own titles, against 67 % before. [`search.md`](./search.md) now opens with a research guide: which methods brought the useful documents. `(#64)`

**HIV and hepatitis figures (1 January 2027).** *Liens utiles* now links ALCS (testing centres, clinics, yearly figures, publications) and explains how to read the numbers: prevalence from the Ministry's reports, test positivity from ALCS. `(#62)`

**The laws of the health sector on one page (1 January 2027).** « Les lois de la santé » lists the laws to know by subject, with what changed in 2026 (medicines code, CNOPS to CNSS). 14 documents added, so every law on the page has its copy here, among them the 2026 amendment of the medicines code and the health insurance code as updated in January 2026; also framework law 09-21 on social protection in French, and the Ministry's 2023 vaccination catch-up schedules for children under 6 (Guides2print). `(#63)`

## 2026-12-30

**Health insurance and health data from data.gov.ma (30 December).** The State's open-data portal was read whole, 760 datasets, in French and Arabic. 33 documents added, all in their original file:
- **Health insurance (AMO)**: people covered, resources and spending by scheme since 2012 (ACAPS), with 77.1 % of the population covered in 2024 against 19.7 % in 2012; CNOPS figures for 2013, including long-term illnesses (ALD) by disease, and its studies on dialysis and childbirth; CNSS benefits paid in 2021 and 2022
- **Prices**: the CNOPS list of medicines and of reimbursed medical devices (2014, for reference only: current prices are in the AMMPS list)
- **Indicators**: inhabitants per doctor and per primary-care facility, life expectancy, hospital days (Ministry of Finance, to 2025), employees covered by health insurance (HCP, 2011-2025)
- **For your patients**: the 80 guidance centres for people with disabilities (COAPH), with address and telephone

*Liens utiles* links the health group of the portal and each body's page. The method, and what was left out, are in [`search.md`](./search.md) § 6. `(#57)`

**Notes for the next AI agent (30 December).** [`search.md`](./search.md) now opens with the limits we met, the mistakes that looked like success, and the problems still open, with who can settle each one. `(#56)`

**MSPS helper as a release (30 December).** The userscript is now published on the [Releases](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true) page, one release per version, with the file attached (first one: 1.0.0). A new version is released by itself when `@version` goes up (`.github/workflows/msps-helper-release.yml`); installed copies keep updating from the wiki, so nobody has to reinstall. The *latest release* link still opens the zips of compressed and interactive copies. `(#53)`

**The two public health schools, from a web archive (30 December).** The sites of ENSP (public health) and ISPITS (nursing and health techniques) no longer open. Old copies in the public archive Common Crawl gave 11 documents: the four ENSP tracks, family doctor included, the ISPITS bachelor's tracks with the training objectives of each option (nurse, midwife, laboratory, physiotherapy…), and a sheet on the study of free obstetric care. They date from 2020 to 2023: check them against the texts in force. `(#59)`

**The ministry's directorates, and 24 new documents (30 December).** *Liens utiles* now lists each central directorate with its page, its own site if it has one, and where its documents are. Only two have a site: human resources, and medicines (now the agency AMMPS). From AMMPS come 23 documents: the March 2026 forms to report a side effect (medicine, vaccine, device, reagent, cosmetic, food supplement), safety notes for health professionals (corticosteroids taken to gain weight, a-GLP1 bought online, FreeStyle Libre 3 sensors, tranexamic acid, doxorubicin, SpO₂ sensors in newborns), how a doctor gets the narcotics prescription book, seven circulars and the 2026 good pharmacy practice guideline. The 24th is the flu bulletin for week 51. The weekly check now reads three AMMPS pages too. `(#54)`

## 2026-12-26

**The Ministry's human-resources directorate: 64 documents (26 December).** drh.sante.gov.ma does not answer outside Morocco, so the owner's computer fetched it: all 51 circulars of its list (absences and medical certificates, sick-leave medical control, work accidents, salary deductions, leave of absence, retirement, transfers, interns' and students' placements, continuing education, social dialogue, staff elections, and the yearly calls for the Hajj health mission and royal decorations), 3 publications (ISPITS rules, the sector's HR policy, the DRH strategy), the CAP 2021 guide, communiqués and three decrees from its library, among them the 2015 on-call allowance decree the wiki lacked. Every file was checked against its checksum and read in full (Arabic and French OCR of each scan); none lists people by name. Circulars carry the tag **drh-circulaires**; the yearly calls are linked as versions, so the latest one is marked. The wiki's *Guide des Actes* was a recompressed copy: it is now the DRH's original. **Liens utiles** links the Circulaires and Publications pages next to the Bulletin officiel. Exam announcements and result lists were listed, not fetched: the owner judged them of no use to the GP, and keeps the exam circulars and forms in a separate repo, [drh.sante---userscript](https://github.com/achma-learning/drh.sante---userscript). `(#47)`

**236 documents from the old Ministry sites, and the 2025 Carte Sanitaire fiches (26 December).** The owner's computer fetched from the Wayback Machine the 297 files picked from the Ministry's dead sites; 279 came back. Each one was checked against its checksum, then read, scans included (the year comes from the document, not the list), and **236 joined the catalogue**: the SMI-PF information system the health centre uses every day (user manual, procedures by programme, registers, daily sheets and monthly reports), the guides for acute flaccid paralysis, trachoma and surveillance case definitions, the notifiable-disease form, the circulars on free medico-legal certificates for women and children victims of violence, AMO, RAMED, narcotics and practice-of-medicine texts in French and Arabic, the 2nd national health conference (2013), and the offre-de-soins fiches of 2004 and 2007 for every region and province. 37 were left out: delegations of signature that name officials, pages of the Bulletin officiel that were not the text announced, pensions and veterinary law. One file, the *Plan d'action 2005-2007*, is damaged in the Wayback Machine (it stops at 196 of 233 MB): another copy is needed.

The **Carte Sanitaire 2025 fiches** are back too: the site moved them behind a web service that only its own page may call, and builds each PDF in the browser. The owner's computer saved the national fiche and the data of the 12 regions and 82 provinces; the wiki rebuilt each regional and provincial fiche with the site's plan and totals, checked word for word against the national one, and says so in a banner. The **2019 TB presentation** is now the original, found on Scribd by the owner. `(#46)`

**A second backup layer on every page.** Besides the GitHub copy, each document page now shows its Internet Archive copy (or says that its upload is pending), the Wayback Machine's captures of the official address, and a **« Sauvegarder sur la Wayback Machine »** button: one click asks the Internet Archive to keep a dated copy of the official file, so a document survives even if the ministry deletes it. `(#46)`

**MSPS helper, a weekly check, and three new ministry documents (26 December).** A userscript now marks every document link on the ministry's sites as *nouveau*, *wiki* or *écarté*, and copies the new ones in a click ([how to install it](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur)). The site publishes the list it compares with, `adresses.json`. The same comparison runs every Monday on all the source sites and keeps one GitHub issue up to date. Its first run found three files put online on 25 December, now in the wiki: the national **PrEP guide** and the national **hepatitis B guide** (both Guides2print), and the summary of the **ENPSF-MICS 2025-2026** survey. Behind the scenes: the crawler reads 4 pages at a time, knows the mirrors and the files left out, and says when a site answered with a robot check instead of its page (before, that counted as « nothing new »); publishing the wiki no longer downloads the 3.6 GB of backups; tests and the strict build run on every pull request. `(#45)`

## 2026-12-25

**Files back from the Wayback Machine, through the owner's PC (25 December).** santejeunes.ma blocks every script, so the owner's own computer fetched its files from the Wayback Machine and handed them over in a pull request (#39), with a checksum for each. They were checked one by one, the year read in each file rather than taken from the site's list, and **23 school- and youth-health documents** were added: the 2011 strategy and activity guide, the Espaces Santé Jeunes manuals (2012, and the final 2020 version, which corrects page 25 of the copy we had), the school-screening manual for the health team (Guides2print), five circulars (1997 to 2021), the GSHS 2016 and GYTS 2006 reports, a parents' survey and training modules. The **original of *Revue Toxicologie Maroc* n° 36** replaces our compressed copy. The Wayback lists of sante.gov.ma, CAPM and Sehati (10,584 files the wiki lacked) were sorted into **`wayback-wanted.tsv`**: 297 files worth fetching, the GP's first (the SMI-PF registers and procedures, surveillance guides, circulars). Sixteen Sehati files on that list were still online and are now in the wiki: the **national hepatitis C guide (2022)**, posters and leaflets on antibiotics, diabetes and the diabetic foot, breastfeeding, mpox and more. `wayback_harvest.py` no longer marks every sante.gov.ma file "keep" (it read « sante » in the site's name) and fetches the full lists. Legal AI, Adala Search and the move off MkDocs are paused at the owner's request. `(#40)`

**SOMIPEV in the wiki, and the 2027 vaccination guide (owner's request, 25 December).** The guidelines of the Société marocaine d'infectiologie pédiatrique et de vaccinologie are now catalogued under the tag **SOMIPEV**: the paediatric antibiotic guide (2008 to 2023), the vaccination schedules (2016 to 2027, and the schedule for people never vaccinated), catch-up, and the recommendations on bronchiolitis, diarrhoea, urinary infections, meningitis, pneumonia, bone and joint infections, Shigella, childhood tuberculosis and school infectious diseases. Each old edition points to the newest. The *Guide pratique de vaccinologie 2027* (308 pages; its page lists the GP sections: catch-up, false contraindications, special situations, schedules) and a new 2027 antibiotic guide are archived too: their somipev.ma links lead to public Google Drive files, checked byte for byte (size, sha256, pages). The 2027 antibiotic guide joins the GP's desk set (Guides2print). SOMIPEV's schedule is the private-sector proposal; the official schedule is still the Ministry's national calendar. `(#37)`

**Seven Bulletin officiel issues found with BO Search.** A search of 36 GP and Ministry topics in the State's BO search engine found texts the catalogue lacked. Each one is added as the whole official issue, with the page of the text: the 1959 mental-health dahir, law 09-08 on personal data, the 1996 narcotics table, the 2026 decree on the Ministry's remit and organisation, the 2025 model statute of health professionals in the GST, the four 2025 arrêtés applying the death-certificate decree (certificate model, fee of delegated doctors), and the 2026 arrêté on on-call pay. Leads not added are listed in TRAJECTORY (T066). `(#37)`

## 2026-12-24

**Searching the Bulletin officiel.** *Chercher sur le web* now explains [Bulletin Officiel Search](https://bo.ai.mmsp.gov.ma/), the State's search engine for the BO (Arabic edition, page by page). Every search is a link you can keep: several `q=` terms are joined by OR, required words by AND, and a link can add a date range, newest-first sorting or a page number. The page has ready searches for the GP: Ministry of Health texts, Ordre des médecins, death certificate, notifiable diseases. Two texts missing from the catalogue were found this way: the 1959 mental-health dahir and law 09-08. `scripts/bo_search.py` builds the links. The State's other AI tools (Idarati AI; Legal AI, coming soon) are on *Liens utiles*: issues #33 and #35. `(#36)`

**Medicines: three more AMMPS databases, as data.** The *Liste marocaine des médicaments* (9,954 presentations with public price PPV, hospital price, AMM and marketing status, princeps/generic/biosimilar), the *Médicaments retirés* (869) and the *Vaccins libérés* (179 vaccine-lot certificates, 2023) are in the wiki as JSON, exported from the AMMPS pages by `scripts/ammps_export.py` (one request per page; it also writes a CSV for Excel). Method in `search.md`. `(#32)`

**Two originals restored, regional health groups linked.** The seasonal-flu poster (Sehati serves it again, checksum identical to the recorded original) and the Morocco–WHO cooperation strategy 2023-2027 (WHO's own file from its IRIS repository) replace their compressed copies; 2 originals are still missing. *Liens utiles* now lists the **groupements sanitaires territoriaux** (GST, law 08-22) that group the CHU, hospitals and centres de santé of a region (Rabat-Salé-Kénitra, which now holds the CHU Ibn Sina, Tanger-Tétouan-Al Hoceïma, Fès-Meknès); the ANAM link points to its archived site, closed in 2026. `(#32)`

**Plans written down.** Leaving MkDocs before Material for MkDocs' end of life (5 May 2027): issue #31, switch by 5 April 2027. The initial goal, kept in view in TRAJECTORY: a drawer in each centre de santé with the documents in digital and printed form, and the posters on the walls. Learned-society and partner-only documents stay out (only official data); their sites stay linked. `(#32)`

**Liens utiles: names are links, and the sites a GP must know come first.** In every table the organisation's name is now the link itself (CAPM, Sehati, INH, AMMPS, the CHU, the faculties, ANAM, CNSS, CNOPS, SOMIPEV, the WHO bases), as was already done for the Fondation Lalla Salma and the ONSSA. A new block under *L'essentiel*, « À connaître aussi, pour la pratique », gives the AMMPS generics list and drug alerts, the Bulletin officiel, Adala (consolidated legal texts), the Institut Pasteur du Maroc, the CNSS and CNOPS, and the WHO country page. Each address was opened first; sites with no confirmed address (Ordre des médecins, Haute Autorité de la santé, CNTS, CHU of Agadir and Laâyoune) are named as such, and the Ordre's laws link to the wiki. `(#30)`

**Ultimate plan written down.** TRAJECTORY and CONTEXT now say where the data is going: a health chatbot for the GP in a centre de santé, or a RAG assistant on Morocco's official, up-to-date guidelines. Not now: for now the work is gathering the data. `(#30)`

**Medicines: the AMMPS.** The medicines agency's *Répertoire des médicaments génériques* (draft edition of January 2026) is in the wiki as data: 2,450 medicines in 674 groups, each reference brand with its generics, so a GP can find the generic of a brand or the other way round. The site offers no file; the owner exported its 16 pages with a userscript, kept in `scripts/userscripts/` so the export can be redone. *Liens utiles* now lists the AMMPS databases (generics, the Moroccan medicines list, withdrawn medicines, alerts, vigilance), two unofficial but handy drug sites (medicament.ma, asafar.net, to check against the AMMPS), and the SOMIPEV, the paediatric infectious-disease society. `(#29)`

**Extracts to print (owner's brief, 24 December).** Posters, forms and tables cut out of the 2021 national guide on HIV in children: the 6 flowcharts (diagnosis before and after 18 months, treatment failure, prevention of mother-to-child transmission in the delivery room, the exposed newborn, the 2016 algorithm for needle-stick and sexual exposure), the 5 registers and forms of annex 6 (including the notification form for HIV in a child under 15, V3), and 9 tables a GP uses (when to suspect HIV, WHO stages, cotrimoxazole, follow-up, ARV side effects, newborn prophylaxis, vaccination, referral centres). Each one is the original page on an A4 sheet, nothing redrawn or retyped, with its source, page and version. The 2016 needle-stick algorithm carries a warning: the 2023 national guide replaces it, and its poster is extracted too. They are listed on the guide's page and on the *Affiches* page. `scripts/make_extraits.py` rebuilds them from `data/extraits.yml`. The *Guide pratique de vaccinologie* 2027 the owner sent is a learned-society book with no licence: it is not put online (TRAJECTORY T065 lists its GP chapters with their pages). `(#29)`

**The owner's OneDrive, first pass.** Claude on the owner's PC listed about 50,000 files and sent the 56 official ones the wiki lacked by checksum. 13 are new: the Ministry's January 2026 circular on diabetic patients fasting during Ramadan (risk score before Ramadan, treatment changes), the 2026 national guide on acute rheumatic fever and rheumatic heart disease, the Ministry's review n° 2 (2022-2023), the first version of the neuro-cardiovascular emergency pathways (it had been filed by mistake as a copy of the 2023-2024 edition), the Arabic GRH guide, law 33-21 (foreign doctors) in French and Arabic with its two decrees, the Arabic texts of laws 08-12 and 65-00 and of decree 2-15-447, the April 2026 decree on the status of medical, pharmacy and dental students, and order 827-12 on lab tests outside the nomenclature. 4 more were the lost originals of files the wiki only held in modified form; they now replace them. 17 were already on archive.org byte for byte, and the rest were duplicates, extracts or texts of other ministries. `(#29)`

**Also from the owner, 24 December:** the Ministry's presentation of its digital platforms (Sehati, Santé Jeunes, Chikaya Santé, telemedicine, shared patient record; Marrakech, 2023), and the original file of the 2021 paediatric HIV guide, which replaces a copy that had bookmarks written into it (8 originals are still missing). `(#29)`

**Carte Sanitaire 2025: the whole dataset.** The Carte Sanitaire answers only from Morocco. Claude on the owner's PC saved the 2025 dashboard and the 16 tables behind it: the 3,773 public facilities with their category and coordinates, public staff by facility and specialty (15,631 doctors, 41,792 paramedical, 2,717 administrative, 8,141 technical), hospital beds and theatres, 5,536 pieces of heavy equipment, 1,455 ambulances and SMUR, the private sector (18,542 doctors by specialty, 475 clinics, 10,596 pharmacies, 859 labs), and population ratios by province. One zip entry, theme *Statistiques*; the files are kept as the site served them. `(#29)`

**« Liens officiels » becomes « Liens utiles ».** The page lists more than the Ministry's own sites (CHU, faculties, health insurance, WHO bases, data), so *Liens utiles*, the usual French name, fits it. Old links still work: the old address forwards to the new one. New rows:
- the **INH** (lab manuals, bulletins) and **santejeunes.ma** (school and youth health) among the Ministry's sites
- the **ONSSA**, for the joint orders signed with the minister of Health (iodised salt, fortified flour, food labelling)
- two WHO bases where the Ministry deposits documents: maternal, newborn, child and adolescent health policies, and **GIFNA** (nutrition)
- a new *Offre de soins* block: data.gov.ma's lists of every primary-care facility and public hospital, and the Carte Sanitaire's fiches

santejeunes.ma turns away scripts with a bot check, but **Common Crawl** kept copies: 5 files added from it (the 2012 circular relaunching the Espaces Santé Jeunes, the 2005 university-health circular, the head-lice brochure for schools, the 2019 screen-addiction fiche, the 2021-2022 catalogue of school-health materials), and the site's library pages, which list its whole collection. The 39 documents the wiki still lacks (HEADSS adolescent interview, school-health circulars, 2025 school-catering guidelines, youth surveys) are listed in `manual-assistance.txt`, to download by hand. The *Chercher sur le web* page now has ready-made queries for the Ministry's other sites. `(#28)`

**Laboratory: the INH's manuals.** The Ministry's national hygiene institute (INH) publishes its manuals on inh.ma, which turns away scripts that do not look like a browser. 12 added, among them:
- the **sampling manual**: for each test, which tube, how to keep and send the sample, the request form
- the TB network's **microscopy (bacilloscopie)**, culture and drug-susceptibility manuals
- the drinking-water analyses guide and the environment sampling manual (water, food, surfaces)
- the lab metrology (2025), construction (2018) and supervision guides, the glossary, the lab emergency manual, the INH's strategic plan 2017-2021 `(#27)`

**Pregnancy, family planning, child health, youth: 30 Ministry documents found in WHO's databases.** Morocco deposits its own guides with WHO; reading those deposits gave:
- **new editions** that replace what the catalogue had: the prenatal follow-up manual **2021** (eight-contact model, replaces 2011), the breast and cervical screening **provider guide 2020** (replaces 2011), the healthy-child algorithm 2012, the PCIE training modules 2015 and the *Classe des parents* 2019. Guides2print moves to the newest edition; the old one is marked *ancienne version*
- the family-planning **decision tool** for providers (2011) and the **DIU trainer's guide** (2015), essential mother-newborn care (2018), nutrition recommendations for children under 5 (2019), three circulars (free prenatal tests, free delivery and caesarean, HIV screening in pregnancy), the violence-against-women-and-children guide, the 2012 revised **STI syndromic algorithms**, the Espaces Santé Jeunes manual, the full Plan Santé 2025, the WHO-AIMS mental-health report and two INH bulletins
- 35 more official addresses for documents we hold (`mirrors`), and two fixes: the PCIE guide is the 2016 edition, and the *Guide de planification familiale* is the *Critères de recevabilité* of 2019 `(#27)`

**Where the health centres and hospitals are: the Carte sanitaire's own tables.** The Carte Sanitaire site answers only from Morocco, but its data is elsewhere:
- on **data.gov.ma**, the Ministry's spreadsheets: every primary-care facility (3,248 ESSP, end 2025) and every public hospital (184) by region, province and commune with its category, the private sector's counts, and the 2024, 2022, 2020, 2013 and 2011 versions
- in **Common Crawl**, old server-rendered *Fiches sur l'offre de soins* (national 2017-2021, one region, one province): staff, beds, heavy equipment and coverage ratios, and the official definition of each kind of facility. A new script, `scripts/commoncrawl.py`, fetches such old copies when the Wayback Machine does not answer `(#27)`

**Nutrition and food law: six joint orders signed by the minister of Health.** Read from WHO's nutrition-policy base (GIFNA) and the ONSSA regulation pages:
- **salt iodisation**: the first text (1996), the salt specifications (2010) and the iodine content, 20-40 mg/kg at the factory and at least 15 mg/kg on sale (2009)
- **flour fortified with iron and folic acid** (2019): against iron-deficiency anaemia and neural-tube defects
- **nutrition labelling** of pre-packed foods (2016): useful for teaching diabetic, hypertensive or obese patients to read a label
- **medical surveillance of food handlers** (2013): what the hiring check includes (chest X-ray, stool culture and parasitology, throat swab), the check every six months, and the diseases that keep a worker off the job. The text behind the aptitude certificate a GP signs `(#27)`

**Formation continue: every faculty of medicine, its DU/DIU page, and a new tag.** The *Liens officiels* page (now *Liens utiles*) has a new section 5:
- the **21 faculties of medicine** of Morocco, 13 public (Rabat, Casablanca, Fès, Marrakech, Oujda, Agadir, Tanger, Laâyoune, Béni Mellal, Guelmim, Errachidia, Kénitra, Settat) and 8 private or non-profit (UM6SS, UIASS, UIR, UM6P, UEMF, UPM, UPSSA, UIC), each with **two links**: its site, and the page where it announces its DU, DIU and certificates
- the **DU/DIU a GP needs**, in the order GPs name their training needs: emergencies, ultrasound (including Fès's obstetric ultrasound DU *for GPs*), diabetes, mental health and psychotropics, dermatology, pregnancy and contraception, prescribing, then ECG, pain, nutrition, sport, occupational health, geriatrics, vaccinology, family medicine
- a new tag **formation-continue** on the Ministry's own training material (PCIME modules 1-7, the vaccination training manual, the contraceptive logistics module, the cholera and food-safety training guides, the diabetes patient-education courseware) `(#27)`

**HCP: 17 census and survey files for denominators.** Population and households **for each of the 33,189 rural douars** (with the distance to the health centre: the catchment area of a rural CS), indicators by commune, the RGPH 2024 summary, the 2024-2060 projections, elderly people, disability, the mortality table and the 2025 family survey (fertility, contraception). `(#27)`

**Cancer: 12 documents from the Fondation Lalla Salma's library, and a new tag.** The foundation ([contrelecancer.ma](https://www.contrelecancer.ma/fr/)) makes the cancer plans, screening guides and registries with the Ministry. From its [document library](https://www.contrelecancer.ma/fr/documents/):
- the **Grand Casablanca cancer registry** reports for 2004, 2008-2012, 2013-2017 and 2018-2021 (the 2005-2007 one was already here): incidence by age, sex and site
- the national **palliative-care guide** for cancer patients (2018), the IARC evaluation of the **breast and cervical screening programme** (2019), the 2010 list of **tobacco-cessation clinics**, and the five 2009 study volumes behind the 2010-2019 cancer plan
- the 2011 **breast and cervical cancer screening guide** was already in the wiki under a wrong title (*Programme national…*, 2018): renamed; the entry that held the title is the communication strategy and counselling guide
- a new tag **Fondation Lalla Salma** marks the 21 documents made with the foundation `(#26)`

**Surveys of young people and adults, from WHO's NCD microdata repository:** 13 reports and fact sheets of the Ministry's surveys: youth tobacco (**GYTS** 2001, 2006, 2010, 2016), school health (**GSHS** 2006, 2010, 2016 and Fès 2023, school health policies Fès 2023) and the **STEPS** 2017-2018 fact sheets (the full STEPS report was already here; WHO's copy with the questionnaires is now a second download).

The *Liens officiels* page is reorganised by priority: the essentials first, then the ministry's other sites, the **CHU**, health insurance (ANAM, CNSS, CNOPS), partners, the WHO databases with archived copies, and **data on Morocco** (GLOBOCAN fact sheet, IHME/GBD profile, HCP population). `(#26)`

**33 new documents, 32 of them from WHO's databases and its partners', where the ministry files its own documents.** sante.gov.ma is now fully read (its 3,681 files gave only 2 new ones), so the search moved to the places where MSPS deposits documents that are not on its site:
- the **national TB guide, 2nd edition 2025** (218 pages, for health professionals), uploaded on 22 December 2026
- RBPM for the long-term illnesses **ALD 6** (type 2 diabetes), **ALD 9** (type 1 diabetes) and **ALD 39** (cervical cancer, breast cancer protocol)
- the **HTA flowcharts** (diagnosis, follow-up, treatment adjustment), the diabetes screening and insulin flowcharts, three HTA and cardiovascular-risk posters for professionals, a physical-activity guide for professionals (2021) and the *guide MNT* for primary-care staff (2016): 14 joined **Guides2print** (now 97)
- national plans (diabetes, cardiovascular diseases, eye diseases, oral health, tobacco, healthy lifestyle, antimicrobial resistance 2018), the 2021 health-financing strategy, tobacco law 46-02 and two decrees
- other-language versions of plans we had in French: TB 2024-2030, HIV 2023 and cancer 2010-2019 in English, cancer 2020-2029 in Arabic

They came from the [WHO NCD Document Repository](https://extranet.who.int/ncdccs/documents/Db) (search « Morocco », in the current tab and in the **Archives** tab: 59 files, 27 new, 26 copies of known files kept as extra download buttons, 7 out of scope), [Morocco's page in the WHO Country Planning Cycle Database](https://extranet.who.int/cpcd/national-health-policy-strategy-and-plan/countries/mor/planning-cycles), WHO's library of national AMR plans and the ICCP cancer-plan portal. All are listed on the *Liens officiels* page. The new tag **Base OMS NCD CCS** marks the 48 documents also kept in the WHO NCD base. `search.md` now says which web-search operators really work (in the agent's search, only the domain filter does) and how to search these databases; `scripts/coverage.py` lists the GP topics that still have no document. `(#25)`

## 2026-12-23

**Uploads that respect archive.org's pace.** The first runs were green but archive.org refused about 300 uploads a day as too fast. The uploader now spaces its uploads, waits out each refusal and retries the same file, checks after a timeout instead of uploading twice, zips a PDF that archive.org rejects as malformed, and lists what failed in `data/ia_errors.tsv`. Each document page also links to its theme's compressed and interactive zips. `(#22)`

## 2026-12-19

**A second home for every original, on the Internet Archive.** A daily workflow gives each document its own archive.org item, plus a Wayback Machine capture of its official address as proof of publication. For 213 of the 224 older backups that were compressed or got bookmarks, the original is downloaded again and checked, and lives there instead of growing the repo by 1.85 GB. Each document page gets the buttons *Original sur l'Internet Archive* and *Capture Wayback Machine*. `(#18)`

**Three versions of each document.** The original stays in the repo for printing; a compressed copy (local backup) and an interactive copy (bookmarks from the table of contents, an « Accueil » button on every page, OCR of scans) are built on GitHub's servers into a Release. See *Three versions of each document* in the [README](./README.md). `(#17)`

**118 more documents from the 215 sub-sites we had missed, and a page for the GP in a health centre.** sante.gov.ma has 226 sub-sites, not 11: a second SharePoint method lists them all. Their 1,232 unknown files gave 118 new documents, stored exactly as MSPS published them:
- 111 legal texts, among them the **Arabic versions** of the AMO, RAMED, organ-donation and blood-donation texts (titled in Arabic with a French gloss)
- **arrêté 2519-05** on pregnancy follow-up (4 prenatal visits, 3 after delivery), in French and Arabic
- the national **pharmacovigilance form** (adverse drug reaction report, now in Guides2print)
- texts on training institutes, health professions (1953–1996), hospital waste, blood transfusion, water and environment
- the 2008–2012 sector strategy, the Carte sanitaire definitions, an AMO FAQ for professionals

222 other addresses of known files became extra download buttons; 807 files were left out with a reason. The new page **Le centre de santé en pratique** lists, activity by activity (vaccination, pregnancy, chronic diseases, TB, notifiable diseases…), the documents a GP uses, with the key rules. It was built from what a real level-1 centre uses (an internship report, not published). Arrêté 683-95 (list of notifiable diseases) joined Guides2print (now 84). `(#17)`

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

6 joined **Guides2print** (now 82), and 153 other addresses of known files were added as extra download buttons. Every search method we used is written up in [`search.md`](./search.md). `(#16)`

**Guides2print, the GP's desk set:** a new label for the **76 guides a general practitioner in a *centre de santé*** (primary-care centre, ESSP) prints and keeps at hand. They cover:
- consultation protocols (TB, HIV, hepatitis C, diabetes, hypertension and cardiovascular risk, the child's respiratory infections, rheumatic fever)
- screening and vaccination
- the level-1 care pathways (*filières de soins*)
- poisonings (CAPM)
- notifiable diseases and the death certificate
- the essential-medicines list

They sit on one page, **Documents → Guides2print**, sorted by theme with page counts (about 4,500 pages in all), and each one carries the **Guides2print** tag. A new search for documents added 4: a corrected 2020 edition of the TB algorithms (page 16 redrawn), the 2010–2019 national cancer plan summary, and 2 circulars from 2016. `(#14)`

## 2026-12-17

**Second batch of owner uploads checked (sante.gov.ma + Sehati zips, 44 documents):** 42 were already in the wiki, byte for byte or as the same document. One was new: the **2017 edition (5th) of the national essential-medicines list**, gone from sante.gov.ma, now kept as the old version of the 2019 edition. A US CDC growth chart was left out (not an MSPS document). `(#12)`

## 2026-12-16

**Data for machines and AI:** the whole catalogue is published as [`documents.json`](https://achma-learning.github.io/msps-data/documents.json) and [`documents.csv`](https://achma-learning.github.io/msps-data/documents.csv), with an [`llms.txt`](https://achma-learning.github.io/msps-data/llms.txt) guide for AI tools. Also new: official population data from the HCP (2024 census) for computing health indicators, and the Carte Sanitaire link. `(#10)`

**Affiche label, rabies centres, nothing missing:** documents made to be printed carry the **Affiche** label and have their own page; the 12 regional lists of rabies centres are in; the 2010 national health accounts came back from the Wayback Machine, so every document now has a backup. Files that need a human to fetch them are listed in `manual-assistance.txt`. `(#8)`

**Posters, alerts and articles:** CAPM safety alerts, vigilance forms and bulletins, and every Sehati health article are now in, saved as PDF when they were only web pages (991 documents, 990 backed up). The CAPM analysis catalogue, deleted upstream, came back from the Internet Archive. Earlier: 254 legal texts, the full *Revue Toxicologie Maroc*, language tags, and `relevant-website.txt` re-checked every 6 months. `(#4)`

---

## Finished tasks moved from TRAJECTORY

`TRAJECTORY.md` keeps the 10 latest finished tasks. The older ones come here, word for word, newest on top.

- [x] **T084** — The files found with the new words (owner, 2027-01-01: « add the relevant file to our cause »): **30 documents** fetched by the owner's PC, checksums checked, read, catalogued: the 5 missing texts (GST, minister's powers), 24 more from Adala's list of 585 lines, the 2008 micronutrient review; 3 mirrors; linked on `docs/lois-sante.md`. Left out: 4 whole BO issues that name people (links only). data.gov.ma: nothing new · `(chat)`
- [x] **T083** — Search words (owner, 2027-01-01: « update methode of search, with relevant words to our cause »): one list in French and Arabic, `data/search-words.yml`, used by `search_words.py`, `coverage.py` and `datagov_search.py`; method in `search.md`, table with links on *Chercher sur le web*. Titles found: 67 % → 83 %. `coverage.py` no longer counts « ministre » as IST. Research guide at the top of `search.md`: which methods brought useful documents · `(chat)`
- [x] **T081** — Health laws (owner, 2026-12-31): page `docs/lois-sante.md` by subject, 14 documents (13 legal texts, 1 vaccination schedule); framework law 34-09 marked as repealed by 06-22. Not found: an official French text of laws 07-22, 08-22, 09-22, 11-22 · `(chat)`
- [x] **T082** — ALCS and hepatitis data (owner, 2026-12-31; « i want to add links and snapshot of current data », 2027-01-01): links and the table « VIH et hépatites virales : lire les chiffres » on *Liens utiles*, testing centres on *Le centre de santé*; the ministry's 2019 hepatitis survey was already here. **No ALCS file in this public repo** (no reuse licence seen): the dated snapshot goes to the private `drh-sante-docs`, `alcs/2027-01-01/` · `(chat)`
- [x] **T080** — data.gov.ma (owner, 2026-12-30): the 760 datasets read with French and Arabic words, 74 files fetched by the owner's PC and checked (sha256), **33 new documents** (AMO figures of ACAPS, CNOPS and CNSS, social indicators, COAPH disability centres, Médiateur on health governance), 4 mirrors, 25 files left out with their reason; `scripts/datagov_search.py` and its tests. Health contests since 2012 go to `drh-sante-docs` · `(chat)`
- [x] **T078** — MSPS helper published as a GitHub Release, 2026-12-30: `msps-helper-release.yml` makes one release per `@version` with the script attached, never marked « latest » (that link serves the bundles) · `(chat)`
- [x] **T076** — Ministry directorates (owner, 2026-12-30): the eight central directorates and their sites on *Liens utiles* § 3, the new organisation (decree 2-25-615), ENSP, ISPITS, Chikaya, VigiMobile, VigiUp, GST Laâyoune-Sakia El Hamra; **24 new documents** (23 AMMPS, 1 flu bulletin), 4 mirrors; the whole sante.gov.ma library read again (3,686 files, 1 new); AMMPS pages in the weekly check · `(chat)`
- [x] **T013b** — DRH (drh.sante.gov.ma), 2026-12-26, fetched by the owner's PC session (PR #48, not merged; the site resets the sandbox): its 51 circulars, 6 publications and 13 files of a site sweep checked against `manifest.json` and read in full (OCR ara+fra of every page; no list of names) → **64 new entries** (51 circulars tagged **drh-circulaires**, yearly calls chained with `superseded_by`; ISPITS rules, HR policy, DRH strategy; CAP 2021 guide, letters and communiqués; decrees 2-14-816, 2-14-33, 2-12-507 in Arabic), the DRH original of the *Guide des Actes* in place of a recompressed copy, the official address of 3 guides, 12 mirrors; 6 files left out (Constitution, a Fonction publique order, 4 whole BO issues naming private persons) · `(chat, PC session)`
- [x] **T068** — MSPS helper (userscript), weekly check for new documents, tests and strict build on every pull request, publishing without downloading `archive/`, faster crawler that knows mirrors and left-out files and reports robot checks, 2026-12-26; 3 documents of 25 Dec. added (PrEP guide, hepatitis B guide, ENPSF-MICS 2025-2026 summary) · `(chat)`
- [x] **T071** — PR #43, the owner's PC session, 2026-12-25/26: the 279 files of `wayback-wanted.tsv` checked against `manifest.json` (sha256, size), titles and years read in each file (OCR for the 95 scans, every page of the legal scans) → **236 new entries** (SMI-PF system: user manual, 11 procedures, 10 registers, daily sheets and monthly reports; PFA, trachoma and surveillance-norms guides; MDO form 2003; violence, meningitis and medico-legal-certificate circulars; AMO, RAMED, narcotics, Ordre and practice-of-medicine texts FR + AR; hospital-list arrêtés; 2nd health conference 2013; offre-de-soins fiches 2004 and 2007 for every region and province), 6 kept as `mirrors`, 37 left out (delegations of signature, named officials, wrong BO pages, CNSS pensions, veterinary law). Not obtained: A010, C148; damaged: Plan d'action 2005-2007 (only capture stops at 196 of 233 MB) · `(PC session, chat)`
- [x] **T057 / T064** — Carte Sanitaire 2025 fiches, 2026-12-26: found again behind the page `agregat_2025.html` (web service `ws_fiches.ashx`; the old `/ftnrd` addresses answer 404). The PC session saved the 95 answers and the national PDF; the wiki rebuilt the 12 regional and 82 provincial PDFs from that data (checked 703/703 words on the national fiche; banner on each). 96 entries; redo each year · `(PC session, chat)`
- [x] **T030** — Wayback Machine harvest: run by the PC session (PR #39), reviewed into `wayback-wanted.tsv` (297 rows), fetched (PR #43) and catalogued (T071). Nothing left on that list · `(PC session, chat)`
- [x] **T067** — PR #39, the owner's PC session (Wayback Machine), 2026-12-25: its 25 files checked against `manifest.json` (sha256, size), title and year read in each file (circular 13440 is 2009, the youth mental-health plan 2017, the GSHS report 2016) → **23 santejeunes documents** catalogued (SSU strategy and guides 2011-2015, ESJ manual 2012 and the 2020 final version, school-screening manual (Guides2print), five circulars, GSHS 2016 and GYTS 2006 reports, CAP parents survey, educators' guide…), 1 skipped (invitation to a past webinar, with names); **CAPM n° 36 original** replaces the compressed copy; candidate list (10,584) reviewed → `wayback-wanted.tsv` (297: A 46, B 94, C 157) and 16 sehati files still online fetched directly (hepatitis C guide 2022 (Guides2print), antibiotics poster and leaflet, diabetes and foot leaflets, breastfeeding, mpox FAQ, HIV and human rights…, + 8 mirrors); `wayback_harvest.py` fixed (verdict on the path, 100,000-row pages) with tests; method in `search.md` §5b; « topgrade » defined · `(PC session, chat)`
- [x] **T063** — AMMPS databases exported from the sandbox, 2026-12-24 (`scripts/ammps_export.py`, method in `search.md`): *Liste marocaine des médicaments* (9,954 presentations with PPV/PH/PFHT, AMM and marketing status, PP/GN/BS, 144 RCP links), *Médicaments retirés* (869), *Vaccins libérés* (179 lot certificates, 2023), each a JSON in `archive/pharmacie/`. Left: re-export the generics directory when its final edition replaces the January 2026 draft; the essential-medicines lists are « en construction » on AMMPS · `(chat)`
- [x] **T059** — Links page §5, 2026-12-24: the 21 faculties of medicine (13 public, 8 private/non-profit) with two links each (site, DU/DIU/formation continue page), and the DU/DIU a GP needs, in the order of the GPs' needs; Rabat and Oujda confirmed from search only (no answer here), sent to the owner's PC session to check · `(agent)`
- [x] **T061** — Tag **formation-continue** (owner's name): field `formation_continue: true` on 13 training documents (PCIME 1-7, vaccination training manual, contraceptive logistics module, cholera module, food-safety trainer's guide, diabetes ETP courseware, death-certificate system manual); the links page carries the same tag · `(chat)`
- [x] **T060** — HCP, 2026-12-24: 17 census and survey files (douars with distance to the health centre, indicators by commune, RGPH 2024 note and demography sheet, projections 2024-2060, elderly, disability, mortality table, ENF 2025), FR and AR apart; `archive_files.py` now sniffs RTF and Office files; Carte Sanitaire found unreachable from GitHub's runners too · `(agent)`
- [x] **T058** — (done 24 Dec.: 49,984 files listed, 56 candidates, 13 new documents and 4 originals; `search.md` method 9) Owner's « OneDrive edu » folder: official documents not yet in the catalogue (sha256 check), requested from the owner's PC session on 2026-12-24 → `import_local.py` · `(chat, PC session)`
