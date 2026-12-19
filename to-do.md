# to-do.md — later

_Owner's wish list for work that is **not for now**. Linked from [CONTEXT.md](CONTEXT.md) and [README.md](README.md); the scheduled work lives in [TRAJECTORY.md](TRAJECTORY.md). When an item starts, move it to TRAJECTORY.md "Now"._

## 1. Three versions of every document (owner, 2026-12-19)

> **Rule (owner, 2026-12-19): three versions, each for one use.**
> 1. **Original, for printing:** the file exactly as MSPS published it, byte for byte, in `archive/` (git). Never compressed, never rewritten.
> 2. **Compressed original, for a local backup:** same pages, fewer bytes, high fidelity. `scripts/make_compact.py`.
> 3. **Interactive copy, for smart browsing (and later RAG):** bookmarks built from the table of contents, a top bookmark "Accueil", a **« Accueil » button on every page** that returns to the home page (shown on screen, not printed), and a text layer (OCR of scans). `scripts/enhance_pdf.py`.
>
> Versions 2 and 3 are rebuilt from version 1 and **never go into git**: recompressing a committed file makes the repo *bigger* (git keeps the old copy in its history). They are published as GitHub Release assets by `.github/workflows/bundles.yml` (Actions → "Build the backup and interactive bundles" → Run workflow): `compact-<theme>.zip` and `interactive-<theme>.zip`, one pair per theme, each < 2 GB.

**Where we are (2026-12-19, 1548 PDFs):**
- Tooling done: `make_compact.py`, `enhance_pdf.py`, `bundles.yml`. The first release is to be built (owner: Run workflow).
- **Compression saves little, by nature of the files.** On a 26-file sample: lossless rewrite (pixel-identical, same text) = 96 % of the bytes; best of lossless and 200 dpi (kept only if ≥ 15 % smaller and readable) = 87 %. The bytes are in scans whose images are already compressed. Ghostscript `/prepress` changed the text or the pixels of 6 files in 26, so it is not used.
- **Bookmarks:** on 80 random PDFs of ≥ 4 pages (without OCR), 45 got an outline: large-font headings 20, own outline 11, legal headings 9, table of contents 5. 97 % of the bookmarks land on the right page. Most of the 35 without are scans; with OCR, the scanned dahir 65-00 got 173 bookmarks (Titres, Chapitres, Articles).
- **224 backups are not the original** (version 1 is broken for them):
  - 139 PDFs over 3 MB were compressed with Ghostscript (200 dpi, lossy, `compressed: true`)
  - 115 got bookmarks written into the file (`bookmarks_added: true`)
  - Git history holds the original of only 1 of them. 117 keep `original_sha256`, so a fresh download can be checked byte for byte; 106 older backups have no checksum of the original, so a re-download is checked by page count and text.

**Plan:**
1. **Restore the 224 originals (TRAJECTORY T041).** Re-download each from its `url` or `mirrors`, check it against `original_sha256`, put it back in `archive/`, and clear `compressed` / `bookmarks_added`. A file that MSPS no longer serves goes into `manual-assistance.txt`, so the owner can look for it on the Wayback Machine. Until then, version 1 of those 224 is the modified file.
2. **Run `bundles.yml`** after each big batch. The interactive copy links each page's « Accueil » to the table of contents if one is found, else to page 1.
3. **Catalogue and wiki (later):** fields `interactive_bookmarks: <n>`, `ocr: true` from the reports (`interactive-report-<theme>.tsv`), and a third button on each document page linking to the release. The search exports (`documents.json`, `llms.txt`) can point to the text layer. That copy is the base for RAG (#15).
4. **Storage, free.** Originals in git (~2.5 GB). Derived copies in Release assets (free, no total-size or bandwidth limit, ≤ 2 GB per file); they can always be rebuilt. Files over 25 MB may also go on the Internet Archive (item 3). **Never Git LFS:** the free bandwidth quota would break the download buttons.

## 2. Bookmarks for every PDF from the table of contents + OCR
Covered by item 1 (`enhance_pdf.py`: own outline → printed table of contents → table of contents without page numbers → legal headings → large-font headings, after OCR of scans). Still to improve: tables of contents set as images, and leaflets where the large-font lines are slogans rather than headings (TRAJECTORY T015).

## 3. Large files on the Internet Archive
Files over 25 MB could also be served from archive.org (see item 1, option B). GitHub's per-file limit is 100 MB; the largest backup today is under 90 MB, so nothing is blocked.

## 4. RAG search over the database
Not now. Issue #15, TRAJECTORY T038. Builds on item 1's interactive copy (text layer + bookmarks as chunk boundaries).
