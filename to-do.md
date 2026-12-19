# to-do.md — later

_Owner's wish list for work that is **not for now**. Linked from [CONTEXT.md](CONTEXT.md) and [README.md](README.md); the scheduled work lives in [TRAJECTORY.md](TRAJECTORY.md). When an item starts, move it to TRAJECTORY.md "Now"._

## 1. Two copies of every PDF: the untouched original + a high-fidelity interactive version (owner, 2026-12-19)

> **Rule (owner, 2026-12-19): the original file must always be kept, byte for byte, exactly as MSPS published it.** Every derived copy (compressed, OCR, bookmarks) comes *in addition*, never in its place. From the 2026-12-19 second SharePoint batch on, new backups are stored untouched (`archive_files.py --no-compress`, no `add_bookmarks.py --write` on them).

**Want:** for each document, keep the **original file exactly as MSPS published it**, and add an **interactive version**: searchable text (OCR) and clickable bookmarks built from the document's own table of contents. Each document page then shows two buttons: *Original* and *Version interactive (OCR + signets)*.

**Where we are (2026-12-19, 1548 PDFs):**
- The backup is the original for most files. **224 backups are no longer byte-identical to the original:**
  - 139 PDFs over 3 MB were compressed with Ghostscript (200 dpi, lossy, `compressed: true`)
  - 115 got bookmarks written into the file (`bookmarks_added: true`)
- For those 224 the catalogue keeps only the original's checksum (`original_sha256`). This lets us check a fresh download while MSPS still serves the file, but **the original itself is not stored**.
- Only 163 PDFs have bookmarks. 377 have no text layer on their first pages (scans: most legal texts, the CAPM journal, old bulletins).

**Plan:**
1. **Restore the originals (to do first).** Make `--no-compress` the default of `archive_files.py`, and make `add_bookmarks.py` write to the interactive copy only. Re-download the 224 modified files from their `url` or `mirrors`, check each against `original_sha256`, and put the original back in `archive/`. The current compressed or bookmarked file becomes the start of its interactive copy. A file that MSPS no longer serves goes into `manual-assistance.txt`, so the owner can look for it on the Wayback Machine.
2. **Build the interactive version** with a new script, `scripts/enhance_pdf.py`, writing `archive-plus/<theme>/<id>.pdf`:
   - OCR with `ocrmypdf --skip-text -l fra+ara --output-type pdfa --optimize 0`. This adds an invisible text layer and changes no image (high fidelity).
   - Bookmarks with `add_bookmarks.py`: the TOC is read from the text layer, or from the OCR for scans. Sub-levels come from numbering (1., 1.1, I., A.). As a last resort, use the font-size headings (T015).
   - Optional: turn the "Sommaire" lines into clickable links to their pages.
3. **Catalogue fields:** `enhanced_file`, `enhanced_size`, `ocr: true`, `toc_entries: <n>`. The hook shows the second button, and the search exports (`documents.json`, `llms.txt`) point to the text-searchable version. That copy is also the base for RAG (#15).
4. **Storage, free.** Originals plus interactive copies roughly double the size: ~2.5 GB → ~5 GB.
   - **Option A (recommended):** keep the originals in git. Put the interactive versions in GitHub Release assets (free, no total-size or bandwidth limit, ≤ 2 GB per file), one release per theme. They can always be rebuilt from the originals.
   - **Option B:** host files over 25 MB on the Internet Archive, as items uploaded by `ia-snapshot.yml` or by hand, linked as `mirrors`.
   - **Never Git LFS:** the free bandwidth quota would break the download buttons.

## 2. Bookmarks for every PDF from the table of contents + OCR
Covered by item 1, step 2. Today `add_bookmarks.py` only reads text-layer TOCs, which is right ~90 % of the time. Scans and the CAPM journal get none (TRAJECTORY T015).

## 3. Large files on the Internet Archive
Files over 25 MB could also be served from archive.org (see item 1, option B). GitHub's per-file limit is 100 MB; the largest backup today is under 90 MB, so nothing is blocked.

## 4. RAG search over the database
Not now. Issue #15, TRAJECTORY T038. Needs item 1's text layer first.
