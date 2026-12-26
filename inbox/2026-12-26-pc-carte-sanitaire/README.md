# Inbox: Carte Sanitaire, fiches 2025 (2026-12-26)

For the Claude session working on this repo. Not meant to be merged as is.

## Finding: the 2025 fiches exist, at a new address

- **Page:** https://cartesanitaire.sante.gov.ma/dashboard/pages2/agregat_2025.html ("Fiches signalétiques"): choose a region or a province, then click the icon beside it. `ds_reg_2025.html` is only a list; its rows open nothing.
- **Old address:** `/ftnrd?p_idniveau=…` answers 404. It is still in the page's older script (`agregat.min.js`).
- **New address**, called by `/wwwroot/js/jsCode/index.js`:
  - national: `/ws/ws_fiches.ashx?p_idniveau=5`
  - region: `/ws/ws_fiches.ashx?p_idniveau=4&p_idreg=<1-12>`
  - province: `/ws/ws_fiches.ashx?p_idniveau=3&p_idreg=<region>&p_iddel=<province code>`
- It returns JSON (18 tables per fiche). The site builds the PDF in the browser (jsPDF), always named `Fiche technique.pdf`: **no PDF exists on the server**.
- A direct request (curl) gets "Action non autorisée !"; the same request made by the site's own page works. The owner's Chrome is therefore the way to get them.
- **Count:** 1 national + 12 regions + 82 provinces = 95. On 2026-12-26 the owner's browser received all 95 without error.

## Files

- `fiche-nationale-2025.pdf`: the national fiche as the site makes it (5 pages, "ANNEE 2025"), sha256 `242cc67a2b3939b9093f29cf7d982237594d270f6cdcce2d5014b36e22d1213e`.
- `carte-sanitaire-fiches-2025.json` (1,377,871 bytes, sha256 `c116100b8c669af2a7c128d1e01a0916841c730914782f2bcb009b9b08cfefef`): the 95 fiches as the web service returned them on 2026-12-26, in one file. `fiches[]` has `level` (national, region, province), `name` (provinces only), `params` (the request) and `data` (18 tables: `J0` place, `J01` year, `J1` to `J16` in the order of the PDF). Only this wrapper was added.

## Checks

- 1 + 12 + 82 fiches, all year 2025, 82 distinct provinces, the same 18 tables in each.
- Sums compared with the national fiche (`J1` to `J15`): 332 of 343 figures are equal, both for the 12 regions and for the 82 provinces. The other 11 are all in `J1`, where the regional and provincial fiches word the row titles differently (e.g. "Nombre de communes" for "Nombre de Communes/Arrondissements"), so they were not compared. `J16` holds ratios, which do not add up.

## For manual-assistance.txt

The three "carte-sanitaire fiche nationale / régionales / provinciales 2025" lines can take the new address. The national one is answered by the PDF and the data, the regional and provincial ones by the data (no PDF for them).
