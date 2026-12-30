# Inbox 2026-12-30: ENSP and ISPITS, from Common Crawl

Files of two ministry school sites that no longer load, `ensp.sante.gov.ma` and `ispits.sante.gov.ma`. **Never merge this branch**: check each file against `manifest.json`, then catalogue what is useful in a separate pull request.

- `documents/`: 1 PDF, the FEMHealth project sheet (free obstetric care, 2011-2013).
- `pages/`: 25 web pages as captured, raw HTML: training tracks, admission rules, organisation of studies, missions, lists of regulations. Raw HTML is input only: a page kept in the wiki must first become a PDF snapshot.

**Source:** Common Crawl (`scripts/commoncrawl.py`), 26 crawls from 2014 to 2026. Hits run from October 2016 to September 2023; the 2024-2026 crawls searched held none. `web.archive.org` answered 429 to every request.

**Age:** captures date from 2018 to 2023. Rules may have changed since: check them against the current texts.

**Left out:** files naming people (candidate and result lists, theses, two research sheets with researchers' names and email addresses, a debate leaflet), tenders, expired course calls, press releases, and 3 PDFs that Common Crawl cut at 1 MB (order 2351.16, the ISPITS circular 2020-2021, an ENSP newsletter).
