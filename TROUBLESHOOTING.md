# Troubleshooting

Exact errors met in this project, their cause and their fix. For the owner, and for an AI assistant that gets an error pasted in.

**How to read this:**
- Search (`Ctrl+F`) a piece of the error text. The texts are copied as they appear; `…` marks a part that changes or was cut.
- The errors met most often come first. « Seen » is the first date noted in our files.
- Longer explanations stay where they are: [`search.md`](./search.md) for the sites, [`CONTEXT.md`](./CONTEXT.md) §6 for the rest.

**How to add an entry:** only an error really met, with its exact text, what was seen, the cause and the fix. Write « cause not confirmed » when it is a guess. Never delete an entry: mark it « no longer happens since … ». No e-mail, no name, no key in a pasted log.

## Quick index

| You see | Where it comes from |
|---|---|
| [`CONNECT tunnel failed, response 403`](#connect-tunnel-failed-response-403) | our cloud session's settings |
| [Connection reset, or no answer](#connection-reset-or-no-answer-from-a-ministry-site) | the site answers only from Morocco |
| [`One moment, please…`](#one-moment-please-with-status-200) | a robot check |
| [`Please reduce your request rate`](#please-reduce-your-request-rate--appears-to-be-spam) | archive.org uploads |
| [A green job that did nothing](#a-job-is-green-but-nothing-was-done) | our own workflows |
| [The assistant ignores the rules](#the-assistant-does-not-know-the-projects-rules) | the file it reads |
| [`blocked-user`](#blocked-user) | Save Page Now |
| [`test_every_document_has_its_backup` fails](#test_every_document_has_its_backup-fails) | a file not added to git |
| [404 on « Copie GitHub »](#404-on-the-github-copy-button) | before the merge |
| [A search finds nothing, or the old version](#the-wikis-search-finds-nothing-or-the-wrong-document-first) | the site's own search |
| [403 from `inh.ma`](#403-from-inhma) | the name curl gives itself |
| [`429 Too Many Requests`](#429-too-many-requests-from-the-wayback-machine) | Wayback Machine |
| [`Syntax error detected in pdf data`](#syntax-error-detected-in-pdf-data) | archive.org |
| [`Action non autorisée !`](#action-non-autorisée-) | Carte Sanitaire |
| [Arabic OCR hangs or times out](#arabic-ocr-hangs-or-times-out) | tesseract |
| [A PDF address gives a web page](#a-pdf-address-answers-200-but-gives-a-web-page) | old WHO links, robot checks |

---

## `CONNECT tunnel failed, response 403`

- **Seen:** 2026-12-30 · **Often**
- **Also written:** `this session's network settings don't allow this host`
- **Symptom:** `curl` or a script fails at once, for sites that open in a browser.
- **Cause:** the cloud session's own network settings refuse the address. The site is not involved. The settings changed between sessions: everything was open on 19 December 2026, sante.gov.ma and archive.org were refused on 30 December.
- **Fix:** read the page with WebFetch, download with a GitHub Action, or go through the owner's PC (`search.md` §9). The owner can also allow the address in the project's cloud environment. Don't change the script: it is not at fault.

## Connection reset, or no answer, from a Ministry site

- **Seen:** 2026-12-19 · **Often**
- **Symptom:** the connection is cut or times out. Known for `drh.sante.gov.ma`, `cartesanitaire.sante.gov.ma` and the sites listed in `search.md`, « Unreachable or useless ».
- **Cause:** the site answers only connections from Morocco. GitHub's servers are refused too, at least by the Carte Sanitaire.
- **Fix:** the owner's PC fetches the files (`search.md` §9). If the site is dead even there (ENSP, ISPITS), look in Common Crawl: `scripts/commoncrawl.py`.

## `One moment, please…` with status 200

- **Seen:** 2026-12-24 · **Often**
- **Also written, by our crawler:** `robot check instead of the page; try again later or from a browser`
- **Symptom:** the download « works », but the file is a small web page. Known for `santejeunes.ma` and `somipev.ma`; now and then `sehati.gov.ma` and `capm-sante.ma`.
- **Cause:** the site checks that the visitor is a person. Status 200 makes it look like success.
- **Fix:** we don't work around a robot check. For Sehati and CAPM, try again later. For the others: an old copy in Common Crawl or the Wayback Machine, or the owner browsing alone. Always check that a PDF starts with `%PDF`.

## `Please reduce your request rate … appears to be spam`

- **Seen:** 2026-12-20 · **At every run since 24 December 2026**
- **Also written:** `total_tasks_queued exceeds global_limit` (rare: archive.org's own queue is full, wait)
- **Symptom:** `ia_upload.py` prints `archive.org refused` again and again.
- **Cause:** archive.org's anti-spam check, tied to the account. Until 23 December it blocked for about 46 minutes after a quick burst. Since 24 December it refuses from the first file.
- **Fix:** none on our side. Waiting and slowing down no longer help. The owner writes to archive.org (draft in `manual-assistance.txt`, issue #50, T049).

## A job is green but nothing was done

- **Seen:** 2026-12-23 · **Fixed for archive.org:** 2027-01-01
- **Symptom:** GitHub Actions shows a green tick, and the number of documents on archive.org does not move.
- **Cause:** the upload job ended normally even when every file was refused.
- **Fix:** `ia_upload.py` now ends in error when nothing passed (`archive.org took no file in this run`), and rests 7 days (`data/ia_status.tsv`). For any other job, read the summary line of the log, never only the colour. Same trap with a new source in `relevant-website.txt`: read « page(s) visited ». If it says 1, the `follow=` pattern does not match the way the site writes its links.

## `DevBox environment provisioning timed out`

- **Seen:** 2027-01-01, Antigravity in the cloud
- **Symptom:** it loads the rules, then says that it could not read the files or name the next task.
- **Cause:** its own cloud machine did not start in time. Nothing is wrong in the repository.
- **Fix:** write « try again ». It worked the second time.

## The assistant does not know the project's rules

- **Seen:** expected from the documentation, 2027-01-01; it did not happen in the owner's first test of Antigravity that day
- **Symptom:** a new assistant works on `main`, or has never heard of « topgrade ».
- **Cause:** each brand reads its own file. Antigravity ignores a project's `CLAUDE.md`, does not look in sub-folders, and cuts a rule file over 24,000 bytes.
- **Fix:** open the repository's own folder, and say « Read AGENTS.md first ». Keep the rules in `AGENTS.md`, short, with links to the long files.

## `blocked-user`

- **Seen:** 2026-12-19
- **Symptom:** `Save Page Now refuses this account (blocked-user)`. 519 addresses wait for a capture.
- **Cause:** archive.org blocked the account for captures. Reading old captures still works.
- **Fix:** same message to archive.org as above (T049). The refusal concerns the account used by the script; the « Sauvegarder sur la Wayback Machine » button of each page opens in your own browser instead.

## `test_every_document_has_its_backup` fails

- **Seen:** 2026-12-30
- **Symptom:** the unit tests fail just after a document was added, although its file is in `archive/`.
- **Cause:** the test asks git which files exist, not the disk. A file that is not added yet does not exist for it.
- **Fix:** `git add archive/ data/documents.yml`, then run the tests again.

## 404 on the GitHub copy button

- **Seen:** 2026-12-19
- **Symptom:** on a local build or a branch, « Copie GitHub » of a new document opens a 404 page.
- **Cause:** the button points to `main`, where the file arrives only with the merge.
- **Fix:** nothing to do. Check it again after the merge.

## The wiki's search finds nothing, or the wrong document first

- **Seen:** 2027-01-01
- **Symptom:** « asthme » or « metformine » gives no result; or a several-word search puts an unrelated document first.
- **Cause:** the search reads titles, notes and tags, not the text of the PDFs, and knows no synonyms. The order depends on three settings of `mkdocs.yml` that go together: cutting words at apostrophes alone put children's cancers first for « tuberculose enfant », because tags weighed 1,000 times more than titles.
- **Fix:** to find a document, use `python3 scripts/coverage.py` and the words of `data/search-words.yml`. To change the settings, read `CONTEXT.md` §6 first, try several-word searches before and after, and run `tests/test_site_search.py`. Search inside the files is planned (T085).

## 403 from `inh.ma`

- **Seen:** 2026-12-24
- **Symptom:** `curl` gets 403, the browser opens the page.
- **Cause:** the site refuses curl's default name.
- **Fix:** send a browser User-Agent, as `scripts/archive_files.py` does. On 30 December 2026 the site answered 503 (suspended): that one is not ours to fix.

## `429 Too Many Requests` from the Wayback Machine

- **Seen:** 2026-12-30
- **Symptom:** every request from the owner's PC is refused (4 of 4).
- **Cause:** suspected bot traffic, says the answer.
- **Fix:** don't insist. Use Common Crawl (`scripts/commoncrawl.py`, through `data.commoncrawl.org`), or wait for another day.

## `Syntax error detected in pdf data`

- **Seen:** 2026-12-23
- **Symptom:** archive.org refuses one PDF that opens normally everywhere else (ENPSF 2011, 362 pages).
- **Cause:** archive.org checks PDFs more strictly than readers do.
- **Fix:** already in `ia_upload.py`: it sends the file inside a zip and prints `archive.org refused the file as malformed`. Never « repair » the original.

## `Action non autorisée !`

- **Seen:** 2026-12-26
- **Symptom:** the Carte Sanitaire's web service `ws_fiches.ashx` refuses a direct request.
- **Cause:** it answers only the site's own page, `dashboard/pages2/agregat_2025.html`.
- **Fix:** the owner's PC saves the answers from that page; the wiki rebuilds the fiches from them (`CONTEXT.md` §6).

## Arabic OCR hangs or times out

- **Seen:** 2026-12-19
- **Symptom:** `tesseract -l ara` never ends on a scan, or whole lines are missing from the text.
- **Cause:** for the hang, too many threads at once. For the missing lines, the ordinary models are weak in Arabic.
- **Fix:** `OMP_THREAD_LIMIT=1 tesseract …`, with the « best » models (`tessdata_best`). Never quote a number from OCR without looking at the page.

## A PDF address answers 200 but gives a web page

- **Seen:** 2026-12-24
- **Symptom:** the saved « PDF » is HTML. Known for old WHO links in `extranet.who.int/countryplanningcycles/…/public_file_rep/…`.
- **Cause:** the address changed and the site shows a page instead of an error.
- **Fix:** for WHO, use `/cpcd/…/public_file_repository/`. Elsewhere, see [`One moment, please…`](#one-moment-please-with-status-200).
