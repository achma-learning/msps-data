# next-task.md — what to do next

_Written 2026-12-25, after PR #40 was merged and before the owner rebooted the PC. Read [`CLAUDE.md`](CLAUDE.md) and [`CONTEXT.md`](CONTEXT.md) first. Tick a line when it is done; full details stay in [`manual-assistance.txt`](manual-assistance.txt)._

**To resume, tell Claude Code on the PC:** « Read next-task.md in achma-learning/msps-data and do task 1. »

## Where we are

- PR #38 and #40 are merged. The SOMIPEV files, the santejeunes files of PR #39, and the CAPM n° 36 original are dealt with.
- PR #39 (draft) was only the delivery: its files were catalogued through PR #40. **Do not merge it.** The owner can close it.
- Nothing from `wayback-wanted.tsv` has been downloaded yet.

## 1. Claude on the owner's PC: download `wayback-wanted.tsv`

297 files, about 282 MB: **A (46) first**, then B (94), then C (157). The cloud session cannot do it (web.archive.org is blocked there).

- [ ] Priority A
- [ ] Priority B
- [ ] Priority C

How:
1. Start a new branch from `main`. Download the `wayback` column (raw `id_` addresses), at most 4 at a time, with retries.
2. Keep a file only if it starts with `%PDF` and ends with `%%EOF`. A file of exactly 1,048,576 bytes was cut off when archived: look for another capture.
3. Put the files in `inbox/<date>-pc/files/`, with a `manifest.json` (title, official URL, Wayback URL, size, sha256) and a README.
4. Open a **draft** PR per priority. The cloud session checks titles, years and personal data, then catalogues them in its own PR.

## 2. The owner, in a normal browser: santejeunes.ma (21 lines)

These have no PDF copy on the Wayback Machine, and the site blocks scripts. Open each link, click the download button, then drag the files (or one zip) into the cloud conversation.

- [ ] L'évaluation psychosociale individuelle HEADSS des adolescents et des jeunes (entretien du médecin avec l'adolescent) — <https://santejeunes.ma/levaluation-psychosociale-individuelle-headss-des-adolescents-et-des-jeunes/>
- [ ] Circulaire n° D/1023 (2016) : gratuité de la prise en charge — <https://santejeunes.ma/circulaire-nd-1023-2016-gratuite-pec/>
- [ ] Convention cadre de partenariat (2001), Santé et Éducation nationale — <https://santejeunes.ma/convention-cadre-de-partenariat-2001/>
- [ ] Référentiel 1 : directives diététiques, internats, cantines et restaurants scolaires (2025; the wiki has the 2017 edition) — <https://santejeunes.ma/referentiel-1-directives-dietetiques-pour-la-preparation-des-menus-au-niveau-des-internats-cantines-et-restaurants-scolaires/>
- [ ] Référentiel 2 : directives diététiques, enseignement supérieur (the wiki has the 2017 edition) — <https://santejeunes.ma/referentiel-2-directives-dietetiques-pour-la-preparation-des-menus-au-niveau-des-internats-cantines-et-restaurants-relevant-des-etablissements-de-lenseignement-superieur/>
- [ ] Sensibilisation à une alimentation scolaire saine, sûre et équilibrée — <https://santejeunes.ma/sensibilisation-a-une-alimentation-scolaire-saine-sure-et-equilibree/>
- [ ] Dossier pédagogique sur la sécurité sanitaire de l'alimentation scolaire — <https://santejeunes.ma/dossier-pedagogique-sur-la-securite-sanitaire-de-lalimentation-scolaire/>
- [ ] Baromètre santé des adolescents et jeunes (2026) — <https://santejeunes.ma/barometre-sante-des-adolescents-jeunes/>
- [ ] Enquête CAP IST/sida chez les jeunes de 15 à 24 ans (2013) — <https://santejeunes.ma/enquete-cap-en-matiere-dist-sida-chez-les-jeunes-de-15-a-24-ans-2013/>
- [ ] Rapport GSHS 2010 (full report; the wiki has the results sheet) — <https://santejeunes.ma/%E2%80%A2rapport-de-lenquete-mondiale-sur-la-sante-des-eleves-en-milieu-scolaire-au-maroc-gshs-2010/>
- [ ] Guide normatif d'organisation et de fonctionnement des centres médico-universitaires — <https://santejeunes.ma/guide-normatif-dorganisation-et-de-fonctionnement-des-centres-medico-universitaires/>
- [ ] Protocole sanitaire et riposte au SARS-CoV-2 dans les établissements d'enseignement — <https://santejeunes.ma/le-protocole-sanitaire-et-les-mesures-de-riposte-contre-le-sars-cov-2-a-observer-au-niveau-des-etablissements-de-leducation-et-de-la-formation/>
- [ ] Guide d'hygiène du milieu scolaire et universitaire, des camps et colonies de vacances — <https://santejeunes.ma/wp-content/uploads/2019/04/04-4.pdf>
- [ ] Référentiel des directives sanitaires et de sécurité, établissements du préscolaire (2026) — <https://santejeunes.ma/referentiel-des-directives-sanitaires-et-de-securite-a-observer-au-niveau-des-etablissements-du-prescolaire/>
- [ ] Couverture médicale des enfants du préscolaire — <https://santejeunes.ma/couverture-medicale-des-enfants-du-prescolaire/>
- [ ] دليل مرجعي للتربية الصحية لفائدة أطفال التعليم الأولي (2026) — <https://santejeunes.ma/%D8%AF%D9%84%D9%8A%D9%84-%D9%85%D8%B1%D8%AC%D8%B9%D9%8A-%D9%84%D9%84%D8%AA%D8%B1%D8%A8%D9%8A%D8%A9-%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9-%D9%84%D9%81%D8%A7%D8%A6%D8%AF%D8%A9-%D8%A3%D8%B7%D9%81%D8%A7/>
- [ ] البرنامج الوطني للكفايات النفسية الاجتماعية المعززة للصحة لدى اليافعين والشباب (2026): may replace education-sante-competences-psychosociales-jeunes-2017-ar — <https://santejeunes.ma/wp-content/uploads/2026/01/%D8%A7%D9%84%D8%A8%D8%B1%D9%86%D8%A7%D9%85%D8%AC-%D8%A7%D9%84%D9%88%D8%B7%D9%86%D9%8A-%D9%84%D9%84%D9%83%D9%81%D8%A7%D9%8A%D8%A7%D8%AA-%D8%A7%D9%84%D9%86%D9%81%D8%B3%D9%8A%D8%A9.pdf>
- [ ] Santé des jeunes et des adolescents (training; maybe the same as sante-jeunes-adolescents-principes-de-base-2006) — <https://santejeunes.ma/sante-des-jeunes-et-des-adolescents/>
- [ ] Guide de promotion de la santé bucco-dentaire (16 MB; compare with guide-sante-bucco-dentaire, 38 p.) — <https://santejeunes.ma/sante-bucco-dentaire-2/>
- [ ] Supports of the 2021-2022 school-health week linked from its catalogue: 3 PowerPoint files (rheumatic fever, oral health, physical activity), the RAA leaflet image (the brochure: DONE 2026-12-25, brochure-sante-bucco-dentaire-enfant-adolescent-2022-ar, received from the owner's PC session (Wayback copy, PR #39, sha256 checked against its manifest)) — <https://santejeunes.ma/wp-content/uploads/2022/05/brochure.pdf>
- [ ] Files listed by the owner's Google search, titles unknown: 09.pdf and 03-6.pdf (no Wayback capture). Answered 2026-12-25 by the PR #39 captures: 03-5 = techniques de conseil, 08-1 = circulaire 1555, 07_ = établissements sans tabac (etablissements-sans-tabac-diaporama-2012), 01-6 = WHO tobacco convention (out of scope) — <https://santejeunes.ma/wp-content/uploads/2019/04/>

## 3. TB presentation: is « 2019 » right?

Entry `lutte-antituberculeuse-progres-defis-perspectives-2019` (29 pages, compressed copy).

- [ ] Claude: read the date and the most recent figures inside our copy, and compare its title page and page count with the two 2018 presentations on Scribd: [789220365](https://fr.scribd.com/document/789220365/LAT-Progres-Defis-Et-Pespectives-27-Mars-2018-1) (27 March 2018) and [807403743](https://fr.scribd.com/document/807403743/LAT-au-Maroc-Progres-defis-et-perspectives-JMT-2018) (JMT 2018). Correct the year if it is wrong.
- [ ] Owner: if you still have the file you first uploaded, send it: it is the original.

## 4. Carte Sanitaire: the 2025 fiches

The old addresses (`/ftnrd?p_idniveau=5`, `/ftnrd?p_idniveau=4&p_idreg=1`) answer 404, and the data service refuses scripts.

- [ ] Owner: open [the regions page](https://cartesanitaire.sante.gov.ma/dashboard/pages2/ds_reg_2025.html) and [the provinces page](https://cartesanitaire.sante.gov.ma/dashboard/pages2/ds_prov_2025.html), and click a row. If a fiche opens, send its address to Claude.
- [ ] If nothing opens: use the table's PDF or Excel button if it shows, or Ctrl+P → Save as PDF, and note that the 2025 fiches are not online.

## 5. Other open items for the owner (from `manual-assistance.txt`)

- [ ] archive.org account: replace the temporary-looking e-mail with a lasting address (without your name). If that inbox disappears, the account cannot be recovered.
- [ ] archive.org: send the draft message to info@archive.org to lift the spam flag.
- [ ] Save 3 pages by hand at <https://web.archive.org/save>: the two WHO CPCD pages and the ICCP page (addresses in `manual-assistance.txt`).
- [ ] Idarati AI: ask the prompt of [issue #35](https://github.com/achma-learning/msps-data/issues/35), paste the answer to Claude. Type no personal data.
- [ ] « OneDrive edu »: say whether the PC session may search it for MSPS documents the wiki lacks. A search of the owner's folders was stopped on 2026-12-25, so **ask first**.

## Paused by the owner: do not start

Legal AI (issue #33), Adala Search, the move away from MkDocs (issue #31).
