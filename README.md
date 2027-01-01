# msps-data

> Every guide, protocol, report, legal text, poster and health article from Morocco's Ministry of Health (MSPS), in one searchable wiki, sorted by theme, year and language, one click from the PDF.

**Quick start:** 1. `pip install -r requirements.txt` · 2. `mkdocs serve` · 3. open http://127.0.0.1:8000/msps-data/ and type in the filter box.

![The "Tous les documents" page filtered on "guide 2024"](./docs/assets/preview.png)

## MSPS helper (userscript)

### ➡️ [Install MSPS helper](https://achma-learning.github.io/msps-data/assets/msps-helper.user.js)

It needs the [Tampermonkey](https://www.tampermonkey.net/) extension first. In Chrome, also open the extension's details and turn on **Allow user scripts**. Updates then arrive by themselves. Each version is also kept as a [release](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true), with the file attached; a copy installed from there updates the same way.

On the ministry's sites and in Google results, it puts a label next to each document link:

| Label | Meaning |
|---|---|
| **nouveau** | not in the wiki yet |
| **wiki** | already in the wiki; click to open its page |
| **écarté** | seen before and left out on purpose |

A small panel counts the new documents and copies their links in one click. The script also repairs the ministry's broken `auth-` links. It only contacts this wiki, for the list of known addresses, and sends nothing about the pages you visit.

To try it, open the ministry's [Guides & Manuels](https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx) page. Guide in French: [Chercher sur le web](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur) · Code: [`msps-helper.user.js`](./docs/assets/msps-helper.user.js)

## What it is

A MkDocs Material wiki listing 2449 MSPS documents: national guides, treatment protocols, strategies, programme fact sheets, surveys (ENPSF, Santé en chiffres), epidemiological bulletins (back to 1990), 601 legal texts (laws, décrets, arrêtés, circulaires, many also in their Arabic version), the poison centre's (CAPM) conduites à tenir and all 53 issues of *Revue Toxicologie Maroc*, CAPM safety alerts, vigilance forms and lab fiches, Sehati posters and leaflets, the regional lists of rabies centres, and 249 Sehati health articles. Web pages are saved as PDF snapshots, so even content that was never a file has a backup. Mostly French, 459 in Arabic, 114 bilingual. No duplicates: when a document has several editions, all are kept, the newest is labelled *Dernière version* and older ones point to it. Documents made to be printed (posters, leaflets, one-page sheets) carry the **Affiche** label and are gathered on one page. The guides a GP in a *centre de santé* keeps at hand carry the **Guides2print** label and have their own page too. Each one has its own page with year, type, theme and language tags, and two buttons: **our backup copy on GitHub** and **the official MSPS link**.

What makes it different: **every PDF is backed up in this repo** (`archive/<theme>/`, 2.5 GB), so nothing is lost when sante.gov.ma moves or deletes a file. The whole site comes from one YAML file (`data/documents.yml`), and every official link has the broken `auth-` prefix removed.

## Install & run

Needs Python 3.12+.

```bash
git clone https://github.com/achma-learning/msps-data.git
```

```bash
cd msps-data
```

```bash
pip install -r requirements.txt
```

```bash
mkdocs serve
```

To build the static site into `site/`:

```bash
mkdocs build --strict
```

Clone size: about 5 GB because of `archive/` (2.5 GB of files, and git keeps its own copy). Pushing to `main` deploys to GitHub Pages through `.github/workflows/pages.yml` (set Settings → Pages → Source to "GitHub Actions" once).

## Usage

- **Find a document:** search bar at the top, or **Documents → Tous les documents** and type words in any order (`tuberculose 2024 guide`). Accents don't matter.
- **Browse:** by **Thème** (infectious diseases, mother & child, NCDs, statistics…), **Par année**, or **Par tag**.
- **Add one document:** append an entry to `data/documents.yml` (`id`, `title`, `year`, `theme`, `type`, `source`, `url`). The site rebuilds itself.
- **How the documents were found, and how to search again:** see [`search.md`](./search.md) (methods ranked by yield, dead ends, checklist).
- **List every file on sante.gov.ma that the wiki lacks** (through its public SharePoint API): `python3 scripts/sharepoint_list.py` → `data/sharepoint_candidates.jsonl`.
- **Check every source site for new documents:** the sites are listed in [`relevant-website.txt`](./relevant-website.txt). Every Monday a workflow checks them all by itself and lists what is new in one GitHub issue. To do it by hand, this re-crawls the ones not checked for 6 months (`--all` for every site):

```bash
python3 scripts/crawl_sources.py
```

- **Add one sante.gov.ma page by hand:**

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl
```

Only new URLs are added; your hand edits are never overwritten. Theme and type are guessed, so check them. Then back them up:

```bash
python3 scripts/archive_files.py
```

```bash
python3 scripts/snapshot_pages.py
```

```bash
python3 scripts/detect_lang.py
```

Backups are kept exactly as MSPS published them: no compression, and no bookmarks written into them (see *Three versions of each document* below).

- **Files the official sites deleted:** `python3 scripts/wayback_harvest.py` lists what the Internet Archive saved on the MSPS sites that the wiki lacks (needs access to web.archive.org).
- **Your own PDFs:** list them in a small manifest and run `python3 scripts/import_local.py manifest.yml --root <folder>`. They land in `archive/<theme>/`, never at the repo root (format in `docs/contribuer.md`).

Browsing sante.gov.ma yourself? Its links often go to `auth-www.sante.gov.ma` and die. [MSPS helper](#msps-helper-userscript) repairs them. If you only want the repair, [Sante.gov.ma – Fix auth- broken links](https://greasyfork.org/fr/scripts/569861-sante-gov-ma-fix-auth-broken-links) is enough.

## Three versions of each document

| Version | For | Where |
|---|---|---|
| **Original**, byte for byte as MSPS published it | printing | `archive/<theme>/` in this repo (**Copie GitHub** button) **and** one Internet Archive item per document (**Original sur l'Internet Archive** button). For the 224 older backups that were compressed or got bookmarks, the original is on the Internet Archive only, so git does not grow. |
| **Compressed copy**, same pages, fewer bytes | a local backup on your computer | `compact-<theme>.zip` in the [latest release](https://github.com/achma-learning/msps-data/releases/latest) |
| **Interactive copy**: bookmarks from the table of contents, a top bookmark *Accueil*, a **« Accueil » button on every page** (shown on screen, not printed), searchable text (OCR of scans) | reading on screen, and later AI search (RAG) | `interactive-<theme>.zip` in the [latest release](https://github.com/achma-learning/msps-data/releases/latest) |

Each document page has a **Copie compressée et interactive (zip du thème)** button that opens the latest release; the JSON/CSV exports give the direct zip addresses (`compact_url`, `interactive_url`). The first release, [`bundles-2026-12-20-1`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2026-12-20-1) (all 12 themes): the compressed copy is 2.27 GB for 2.64 GB of originals (86 %); the interactive copy has 19,240 bookmarks in 899 of 1,660 PDFs and 363 scans made searchable by OCR. Most of the 761 PDFs without bookmarks are web snapshots or 1–3 page posters and notes, which need none. The biggest zips are those of *Maladies infectieuses* (780 and 846 MB): download them on Wi-Fi.

The two copies are rebuilt from the originals by **Actions → Build the backup and interactive bundles → Run workflow** (`.github/workflows/bundles.yml`). They are never committed: rewriting a file already in git makes the repo bigger, not smaller, because git keeps the old copy. Expect little saving from compression: about 4 % lossless, about 13 % at best, because most bytes are scans whose images are already compressed. To build them on your own computer:

```bash
python3 scripts/make_compact.py --theme mere-enfant
```

```bash
python3 scripts/enhance_pdf.py --catalogue --theme mere-enfant
```

They write into `build/` (needs `pip install pymupdf pikepdf numpy pyyaml ocrmypdf`, plus `ghostscript` and `tesseract-ocr-fra`/`-ara`).

## Second home on the Internet Archive

GitHub is one copy. The Internet Archive (archive.org, a non-profit library) holds a second, independent one, so the collection survives even if this repo disappears. The two fail for different reasons (a company's policy versus a non-profit's lawsuits or outages), so losing both at once is much less likely than losing either.

**1. Every original, one item per document (daily, automatic).** The workflow `.github/workflows/ia-originals.yml` runs every day at 02:41 UTC and on demand (**Actions → Internet Archive: originals and Wayback captures → Run workflow**):
- it uploads each document's original to its own archive.org item `msps-maroc-<id>`, with its title, year, language, theme and official address (`scripts/ia_upload.py`). One item per document: a complaint disables a whole item, so it would hide one document, not a whole theme;
- for the 224 modified backups it downloads the original again from the official address and checks its checksum first;
- it makes sure the Wayback Machine has a capture of each document's official MSPS address (`scripts/wayback_save.py`). That capture proves where and when MSPS published the file, which an upload alone cannot;
- it saves its progress in `data/ia_items.tsv`, `data/ia_errors.tsv` and `data/wayback_saved.tsv` and redeploys the wiki, so each document page gets its **Internet Archive** and **Wayback Machine** buttons.

**archive.org's pace sets the speed.** The logs of the first runs (20–23 Dec. 2026) show an anti-spam check: after a burst of 5–23 quick uploads, archive.org refuses new ones for about 46 minutes ("Please reduce your request rate … appears to be spam"), then accepts again. Nobody knows the safe speed, so the uploader measures it, the way TCP finds the speed of a network: it starts at one upload every 90 seconds, goes a little faster after each success, and halves its speed when refused. A refusal is retried on the same file after 3 minutes (short blips), then after 44 minutes (the penalty), so a block costs about 2 refused requests instead of 50–80. The workflow runs twice a day; at 70–80 originals a run (what even the old loop got), the ~1,430 left take one to two weeks; then a run finds nothing new and ends in a minute. A "timeout" is not a failure: archive.org often stores the file and answers late, so the uploader checks the item before sending again. On 23 Dec. 2026, 270 documents were on archive.org and 982 of 1,671 official addresses had a Wayback capture; Save Page Now refuses this account for now, so new captures wait for archive.org to lift that (see `manual-assistance.txt`).

**Privacy:** archive.org shows the email address of the uploading account in each item's public metadata, and prints it in its error messages (so it may appear in the public Actions logs; the uploader now hides it from its own output). The project's account uses an address without the owner's name. Keep that inbox alive: it is the only way to recover the account.

**2. A zip of the whole repo (every 3 months).** The workflow `.github/workflows/ia-snapshot.yml` zips the repo, uploads it to archive.org as the item `msps-data-maroc-snapshot-<date>`, and asks the Wayback Machine to save the wiki's main pages. It runs on 1 January, April, July and October, or by hand: **Actions → Snapshot to the Internet Archive → Run workflow**. It uses free archive.org keys (https://archive.org/account/s3.php) stored as the repository secrets `IA_ACCESS_KEY` and `IA_SECRET_KEY` (**Settings → Secrets and variables → Actions**; added 2026-12-19). The keys never appear in the repo. (The Wayback Machine itself saves web pages; a zip goes to an archive.org item.)

**By hand**, if the workflow can't be used:

1. Download the repo as a zip: **Code → Download ZIP** on GitHub, or https://github.com/achma-learning/msps-data/archive/refs/heads/main.zip (about 2.5 GB).
2. Rename it with the date, e.g. `msps-data-2026-12-16.zip`.
3. Sign in at https://archive.org and open https://archive.org/upload.
4. Upload the zip. Title: *MSPS Maroc — documents du Ministère de la Santé (snapshot 2026-12-16)*. Subjects: `Maroc; santé; Ministère de la Santé; MSPS; documents officiels`. Description: link to this repo and to the site. Same collection each time (Community texts).
5. Note the archive.org address of the upload as a `DONE` line in [`manual-assistance.txt`](./manual-assistance.txt).

First snapshot: [msps-data-maroc-snapshot-2026-12-20](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20) (2.25 GB). The next one runs by itself on 1 January 2027; note each snapshot's address as a `DONE` line in `manual-assistance.txt`.

## What's new

**Search that finds more, with the latest version first (1 January 2027).** An audit of the site showed that finding things was its weak point. Now an older edition says « (ancienne version) » in the results and comes after the current one: « calendrier vaccinal » opens on the 2027 calendar instead of the 2016 one. « organes » also finds « d'organes » (18 results instead of 6), and the search loads about 65 % less. The search still reads titles and notes, not the text inside the PDFs: that is the next big step (T085 in [`TRAJECTORY.md`](./TRAJECTORY.md)).

[Full changelog →](./CHANGELOG.md)

## Later

Planned, not started (details in [`to-do.md`](./to-do.md)):
- A page on the grades of public-sector doctors (T079).
- Large files hosted on the Internet Archive only, once the repo nears 4.5 GB.
- AI search over the whole collection (RAG, issue #15).

## Why I built this

The Ministry publishes great material, but it's spread over a dozen SharePoint pages, half the links are broken, and finding "that 2024 TB guide" takes ten minutes. I wanted every MSPS PDF I find in one place, sorted, searchable and downloadable.

## License

_No license file yet._ The documents belong to the Ministère de la Santé et de la Protection Sociale (and its bodies named on each page: CAPM, Sehati…). This repo keeps backup copies so they stay available. It is not an official site.

## See also

- [`CONTEXT.md`](./CONTEXT.md): for AI assistants joining the project
- [`CHANGELOG.md`](./CHANGELOG.md): the whole history
- [`TRAJECTORY.md`](./TRAJECTORY.md): the final goal and the to-do list
- [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md): exact errors, their cause and their fix
- [`search.md`](./search.md): how the documents were found, and how to search again
- [`to-do.md`](./to-do.md): later work, starting with the most important rule: three versions of each document (original for printing, compressed for a local backup, interactive for browsing)
