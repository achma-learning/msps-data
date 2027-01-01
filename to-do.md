# to-do.md — later

_Owner's wish list for work that is **not for now**. Linked from [CONTEXT.md](CONTEXT.md) and [README.md](README.md); the scheduled work lives in [TRAJECTORY.md](TRAJECTORY.md). When an item starts, move it to TRAJECTORY.md "Now"._

## 1. Three versions of every document (owner, 2026-12-19)

> **Rule (owner, 2026-12-19): three versions, each for one use.**
> 1. **Original, for printing:** the file exactly as MSPS published it, byte for byte, in `archive/` (git) **and** in one Internet Archive item per document (`ia-originals.yml`). Never compressed, never rewritten.
> 2. **Compressed original, for a local backup:** same pages, fewer bytes, high fidelity. `scripts/make_compact.py`.
> 3. **Interactive copy, for smart browsing (and later RAG):** bookmarks built from the table of contents, a top bookmark "Accueil", a **« Accueil » button on every page** that returns to the home page (shown on screen, not printed), and a text layer (OCR of scans). `scripts/enhance_pdf.py`.
>
> Versions 2 and 3 are rebuilt from version 1 and **never go into git**: recompressing a committed file makes the repo *bigger* (git keeps the old copy in its history). They are published as GitHub Release assets by `.github/workflows/bundles.yml` (Actions → "Build the backup and interactive bundles" → Run workflow): `compact-<theme>.zip` and `interactive-<theme>.zip`, one pair per theme, each < 2 GB.

**Where we are (2027-01-01: 2,449 documents, 2,347 PDFs; 215 backups are a modified copy: 134 compressed, 109 with bookmarks written in, and the original of each is found again; first numbers below from 2026-12-23):**
- Tooling done and **first release built**: [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1), 48 zips and reports for the 12 themes, no failure. Compressed copy: 2.64 → 2.27 GB (86 %; lossless 1,150 files, 200 dpi 446, original kept 100). Interactive copy: 899 of 1,660 PDFs got bookmarks (19,240 in all: large-font headings 426, legal headings 265, own outline 147, printed table of contents 34, table of contents without page numbers 27), 363 scans OCR'd. Of the 761 without: 268 web snapshots, 206 of 1–3 pages, 176 of unknown page count, 48 of 4–10 pages, **63 over 10 pages** (the ones worth a look, T015). Biggest zips: *infectieux* 846 MB (interactive) and 780 MB (compressed).
- **Compression saves little, by nature of the files.** On a 26-file sample: lossless rewrite (pixel-identical, same text) = 96 % of the bytes; best of lossless and 200 dpi (kept only if ≥ 15 % smaller and readable) = 87 %. The bytes are in scans whose images are already compressed. Ghostscript `/prepress` changed the text or the pixels of 6 files in 26, so it is not used.
- **Bookmarks:** on 80 random PDFs of ≥ 4 pages (without OCR), 45 got an outline: large-font headings 20, own outline 11, legal headings 9, table of contents 5. 97 % of the bookmarks land on the right page. Most of the 35 without are scans; with OCR, the scanned dahir 65-00 got 173 bookmarks (Titres, Chapitres, Articles).
- **224 backups are not the original** (version 1 is broken for them):
  - 139 PDFs over 3 MB were compressed with Ghostscript (200 dpi, lossy, `compressed: true`)
  - 115 got bookmarks written into the file (`bookmarks_added: true`)
  - Git history holds the original of only 1 of them. 117 keep `original_sha256`, so a fresh download can be checked byte for byte; 106 older backups have no checksum of the original, so a re-download is checked by page count and text.

**Plan:**
1. **Originals of the 224 modified backups → Internet Archive, not git (TRAJECTORY T041).** `ia_upload.py` downloads each again from its `url` or `mirrors` and checks it (sha256 = `original_sha256`, or same page count when no checksum was kept). Test run 2026-12-19: **213 of 224 recovered** (115 by checksum, 98 by page count), 1.85 GB that would have taken the repo from 2.3 to ~4.2 GB. The modified copy stays in `archive/`; the page's note says the original is on the Internet Archive. Of the 11 not found from Claude's sandbox, GitHub's runner found 2 (comptes nationaux 2010, manuel vaccination 2016): **9 left** as TODO lines in `manual-assistance.txt` (7 were uploaded by the owner, without an official address). By 25 Dec. 2026 the owner's files, WHO's IRIS, Sehati and the PC session's Wayback copy (CAPM n° 36) brought it down to **1 left**: the owner's 2019 TB presentation; the originals found replace the modified copies in `archive/`. Pace: found by the uploader itself (archive.org's anti-spam check blocks ~46 min after a burst), two runs a day, modified backups first; 270 items on 23 Dec., 283 on 30 Dec. (stuck since the 24th: archive.org refuses every upload, T041); 6 of the 9 already went up as the GitHub copy (`<id>.copie-github.pdf`), retried for the original every 30 days
2. **Run `bundles.yml`** after each big batch (due: on 2027-01-01 the release of 20 Dec. lacks 753 documents, TRAJECTORY T089). The interactive copy links each page's « Accueil » to the table of contents if one is found, else to page 1.
3. **Catalogue and wiki:** done: a button on each document page to the latest release, and `compact_url` / `interactive_url` (direct zip addresses) in the exports. Later: fields `interactive_bookmarks: <n>`, `ocr: true` from the reports (`interactive-report-<theme>.tsv`), and per-document downloads instead of whole-theme zips (a GP wants one guide, not 846 MB). The search exports (`documents.json`, `llms.txt`) can point to the text layer. That copy is the base for RAG (#15).
4. **Storage, free.** Originals in git (3.8 GB as GitHub counts it on 2027-01-01; recommended < 5 GB) and on the Internet Archive (one item per document). Derived copies in Release assets (free, no total-size or bandwidth limit, ≤ 2 GB per file); they can always be rebuilt. When git nears 4.5 GB, new documents' files go to the Internet Archive only (TRAJECTORY T020). **Never Git LFS:** the free bandwidth quota would break the download buttons.

## 2. Bookmarks for every PDF from the table of contents + OCR
Covered by item 1 (`enhance_pdf.py`: own outline → printed table of contents → table of contents without page numbers → legal headings → large-font headings, after OCR of scans). Still to improve: tables of contents set as images, and leaflets where the large-font lines are slogans rather than headings (TRAJECTORY T015). OCR of every file, for search and the future RAG: TRAJECTORY T074 (owner, 2026-12-26), in the derived copies only.

## 3. Large files on the Internet Archive
Done more broadly (2026-12-19): every document, large or not, gets its own Internet Archive item (item 1). Still to do when git nears 4.5 GB (GitHub counted 3.2 GB on 2026-12-26, ≈ 3.4 GB after the PR #43 batch, + 72 MB with the DRH batch): let a catalogue entry live on the Internet Archive only (no `file` in `archive/`), with the hook's buttons pointing there.

## 4. RAG search over the database

- **Synonyms, ready since 2027-01-01:** `data/search-words.yml` pairs French and Arabic words by theme and topic. Use it to widen a question (« rage » → « antirabique », `السعار`).
- **What the website audit showed (2027-01-01, T086):** an agent can find a document but not read it: no text version exists, 1,568 of 2,419 documents have no note and 1,011 no page count. The site's own search has the same limit (« asthme », « metformine »: no result), so the keyword index can serve both.
- **Two levels (owner, 2027-01-01), TRAJECTORY T085:** first a compact index, each file reduced to its name and keywords, for the quick search; then the full OCR text, only for the files it picked.
Not now. Issue #15, TRAJECTORY T038 (« Santé AI »: it discusses and quotes, a human validates). Builds on item 1's interactive copy (text layer + bookmarks as chunk boundaries).
