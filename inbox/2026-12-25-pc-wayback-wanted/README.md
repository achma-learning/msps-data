# Inbox: files of `wayback-wanted.tsv` fetched from the owner's PC (2026-12-25)

For the Claude session working on this repo. **Not meant to be merged as is:** move the useful files to `archive/`, catalogue them, then leave `inbox/` out of `main`.

All 297 rows were tried. **279 files are here (235 MB):** A 45, B 80, C 154. 15 were left out because their sha256 is already in `data/documents.yml`; 2 could not be had; 1 is damaged at the archive.

- `manifest.json` gives, for each file: priority, title and purpose copied from the list, official URL, Wayback URL, where it was fetched from, size, pages, sha256, and `text` (false = little or no text layer, probably a scan: 95 files).
- File names start with the priority and the row number in the list (`B068` = row 68).
- Checked by the PC session: every file starts as a PDF, has its end marker and is read by `pdftotext`. **Not checked:** titles, years, and personal data in scans. A pattern search (ID numbers, mobile numbers, personal e-mails) on the text layers flagged 9 files, by their names forms, manuals, a price list and surveys; only the price list (`B086`) was opened, and its hits are drug doses.

## Fetched from the official site instead of the Wayback Machine (7)

The capture was cut at 1,048,576 bytes (B068, B084, B136, B137) or answers 404 (the others); the ministry still serves the file.

- `B059_circulaire_n_35.pdf`: circulaire n 35, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib10/circulaire%20n%2035.pdf
- `B068_Guide_SBD.pdf`: Guide SBD, https://www.sante.gov.ma/sites/Ar/Documents/Guide%20SBD.pdf
- `B084_Chevalet-SNSS.pdf`: Chevalet SNSS, https://www.sante.gov.ma/sites/Ar/Documents/Chevalet-SNSS.pdf
- `B111_706-18.pdf`: 706 18, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib5/706-18.pdf
- `B135_Affiche_de_la_femme.pdf`: Affiche de la femme, https://sehati.gov.ma/uploads/Affiche_de_la_femme.pdf
- `B136_Depliant_eTME.pdf`: Depliant eTME, https://sehati.gov.ma/uploads/Depliant_eTME.pdf
- `C264_1276.18.pdf`: 1276.18, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib10/1276.18.pdf

## Already in the catalogue, not sent (15)

- `B057_Circulaire_du_29_-10_-2015.pdf`: Circulaire du 29 -10 -2015, https://www.sante.gov.ma/Reglementation/PROTECTION_DE_LA_SANTE_PUBLIQUE/Circulaire%20du%2029%20-10%20-2015.pdf
- `B058_دورية_رقم_129_تتعلق_بتنظيم_عرض_العلاجات.pdf`: دورية رقم 129 تتعلق بتنظيم عرض العلاجات, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AF%D9%88%D8%B1%D9%8A%D8%A9%20%D8%B1%D9%82%D9%85%20129%20%D8%AA%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA.pdf
- `B070_تنظيم_عرض_العلاجات_فيما_يتعلق_بسرطان_الثدي.pdf`: تنظيم عرض العلاجات فيما يتعلق بسرطان الثدي, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%B3%D8%B1%D8%B7%D8%A7%D9%86%20%D8%A7%D9%84%D8%AB%D8%AF%D9%8A.pdf
- `B071_تنظيم_عرض_العلاجات_فيما_يتعلق_بسرطان_عنق_الرحم.pdf`: تنظيم عرض العلاجات فيما يتعلق بسرطان عنق الرحم, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%B3%D8%B1%D8%B7%D8%A7%D9%86%20%D8%B9%D9%86%D9%82%20%D8%A7%D9%84%D8%B1%D8%AD%D9%85.pdf
- `B072_تنظيم_عرض_العلاجات_فيما_يتعلق_بالسرطان_عند_الأطفال.pdf`: تنظيم عرض العلاجات فيما يتعلق بالسرطان عند الأطفال, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%A7%D9%84%D8%B3%D8%B1%D8%B7%D8%A7%D9%86%20%D8%B9%D9%86%D8%AF%20%D8%A7%D9%84%D8%A3%D8%B7%D9%81%D8%A7%D9%84.pdf
- `B073_تنظيم_عرض_العلاجات_فيما_يتعلق_بالتكفل_بأمراض_الفم_والأسنان.pdf`: تنظيم عرض العلاجات فيما يتعلق بالتكفل بأمراض الفم والأسنان, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%A7%D9%84%D8%AA%D9%83%D9%81%D9%84%20%D8%A8%D8%A3%D9%85%D8%B1%D8%A7%D8%B6%20%D8%A7%D9%84%D9%81%D9%85%20%D9%88%D8%A7%D9%84%D8%A3%D8%B3%D9%86%D8%A7%D9%86.pdf
- `B074_تنظيم_عرض_العلاجات_فيما_يتعلق_بالتكفل_بالأمراض_العقلية_و_الإدمان.pdf`: تنظيم عرض العلاجات فيما يتعلق بالتكفل بالأمراض العقلية و الإدمان, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%A7%D9%84%D8%AA%D9%83%D9%81%D9%84%20%D8%A8%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6%20%D8%A7%D9%84%D8%B9%D9%82%D9%84%D9%8A%D8%A9%20%D9%88%20%D8%A7%D9%84%D8%A5%D8%AF%D9%85%D8%A7%D9%86.pdf
- `B075_تنظيم_عرض_العلاجات_فيما_يتعلق_بالتكفل_بمرض_السكري_وارتفاع_ضغط_الدم_لدى_البالغين.pdf`: تنظيم عرض العلاجات فيما يتعلق بالتكفل بمرض السكري وارتفاع ضغط الدم لدى البالغين, https://www.sante.gov.ma/sites/Ar/reglementation/DocLib/%D8%AA%D9%86%D8%B8%D9%8A%D9%85%20%D8%B9%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%20%D9%81%D9%8A%D9%85%D8%A7%20%D9%8A%D8%AA%D8%B9%D9%84%D9%82%20%D8%A8%D8%A7%D9%84%D8%AA%D9%83%D9%81%D9%84%20%D8%A8%D9%85%D8%B1%D8%B6%20%D8%A7%D9%84%D8%B3%D9%83%D8%B1%D9%8A%20%D9%88%D8%A7%D8%B1%D8%AA%D9%81%D8%A7%D8%B9%20%D8%B6%D8%BA%D8%B7%20%D8%A7%D9%84%D8%AF%D9%85%20%D9%84%D8%AF%D9%89%20%D8%A7%D9%84%D8%A8%D8%A7%D9%84%D8%BA%D9%8A%D9%86.pdf
- `B129_2011_334-11.pdf`: 2011 334 11, https://www.sante.gov.ma/Reglementation/REGLEMENTATIONDESPRATIQUESMEDICALES/2011%20334-11.pdf
- `B130_2011_521-11.pdf`: 2011 521 11, https://www.sante.gov.ma/Reglementation/REGLEMENTATIONDESPRATIQUESMEDICALES/2011%20521-11.pdf
- `B131_2011_717-11.pdf`: 2011 717 11, https://www.sante.gov.ma/Reglementation/REGLEMENTATIONDESPRATIQUESMEDICALES/2011%20717-11.pdf
- `B137_FAQ_Sante_mentale_2_1.pdf`: FAQ Sante mentale 2 1, https://sehati.gov.ma/uploads/FAQ_Sante_mentale_2_1.pdf
- `B138_Liste_Centres_de_prise_en_charge_compressed_1.pdf`: Liste Centres de prise en charge compressed 1, https://sehati.gov.ma/uploads/Liste_Centres_de_prise_en_charge_compressed_1.pdf
- `B139_Ministere_de_la_Sante_Grippe_Dep-AR_1.pdf`: Ministere de la Sante Grippe Dep AR 1, https://sehati.gov.ma/uploads/Ministere_de_la_Sante_Grippe_Dep-AR_1.pdf
- `C146_PAPCHILD.PDF`: PAPCHILD, https://www.sante.gov.ma/Departements/DPRF/SEIS/Enquete/PAPCHILD.PDF

## Not obtained (2)

The Wayback Machine lists one capture but answers 404 (several tries), and the same path on www.sante.gov.ma answers 404 too.

- `A010_circulaire_rougeole.pdf`: circulaire rougeole, https://srvweb.sante.gov.ma/Documents/circulaire_rougeole.pdf
- `C148_2Offre_Global_Infrastruc_Pub_Priv.pdf`: 2Offre Global Infrastruc Pub Priv, https://www.sante.gov.ma/Departements/DPRF/OffreSoins/5tableaux_recapitulatifs/1EffectifsGlobaux/1Infrastructure/2Offre_Global_Infrastruc_Pub_Priv.pdf

## Damaged at the archive (1)

Row 248, `Plan d'action 2005-2007`: the Wayback Machine announces 233,169,024 bytes but two downloads both stopped at byte 196,101,604, and a request for the rest returns nothing. The last 37 MB are missing there, so no complete copy can be had from this capture (the only one listed). Another source is needed.

## TB presentation: 2019 is right

`lutte-antituberculeuse-progres-defis-perspectives-2019`: the first page of the wiki's copy is dated Rabat, 27 March 2019, with 2018 data. Scribd 789220365 shows the same speaker, conference and date (only its file name says 2018), so it may be the missing original. The owner says it is uploaded (2026-12-26): compare it with the wiki's copy. Scribd 807403743 is another, older presentation (another speaker, 2017 data).

## Wayback captures to make by hand (3 lines of manual-assistance.txt)

Not done: on 2026-12-26 none of the 3 pages has a capture, and all 3 are online. The repo's archive.org keys cannot do it: the run of 25 December still answers `blocked-user`, and uploaded 0 originals. The owner has to write to archive.org (draft in manual-assistance.txt).
