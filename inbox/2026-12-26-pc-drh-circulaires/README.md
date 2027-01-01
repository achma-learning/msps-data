# Inbox: circulaires de la DRH (drh.sante.gov.ma), 2026-12-26

For the cloud session, at its request. **Not meant to be merged as is.** Planned tag: `drh-circulaires`.

**51 circulars (54 MB)**, everything listed on https://drh.sante.gov.ma/Pages/Circulaires.aspx: 27 on the first page of the list, 24 on the second; the site's "next" link then gives a third page with nothing new. The 28 circulars of your second message are all among them.

## Method

- The REST API (`/_api/web/lists`) answers 401 "Accès refusé": not used further. The list was read from the page itself and its own "next" link; no robot check appeared.
- Files are byte for byte as served. `manifest.json`: `title` is the text shown on the site; `number` and `date` are taken from that title only (null when it gives none); `text` is false for 24 files with little or no text layer (scans).
- `Circulaires-page1.html` to `page3.html`: the list pages as received.

## Not obtained

- **3 folders** shown in the list, `/Circulaires/2015`, `/Circulaires/2018`, `/Circulaires/2023`: they answer 401 (sign-in required). Nothing was tried around it, so their content is unknown.

## Left out

- `DOCUMENTS_DRH/Guide PortalV (1).pdf`: downloaded, but its sha256 is already in `data/documents.yml`.
- No circular was left out for personal data. All pages of the 51 files were looked at as small images: the tables and forms are blank or give quotas per region, and the names seen are those of the signatories. This was a quick look, not a full reading.

## To check when cataloguing

- **`40_…` (n° 54, 2015):** the site calls it "Résultat des élections", but it announces by-elections for some committees and names no elected person. The site's title says 13 April; the document's stamp and content point to July 2015.
- `16_…` (deduction from salary) and `25_…` (residency exam) have no number or date in their title; both show a stamp.
- About half the circulars are yearly calls (pilgrimage health mission, royal decorations): decide whether the wiki needs every year.
