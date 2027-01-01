# msps-data

> Every guide, protocol, report, legal text, poster and health article from Morocco's Ministry of Health (MSPS), in one searchable wiki, sorted by theme, year and language, one click from the PDF.

**Quick start:** 1. `pip install -r requirements.txt` · 2. `mkdocs serve` · 3. open http://127.0.0.1:8000/msps-data/ and type in the filter box.

![The "Tous les documents" page filtered on "guide 2024"](./docs/assets/preview.png)

## MSPS helper (userscript)

### ➡️ [Install MSPS helper](https://achma-learning.github.io/msps-data/assets/msps-helper.user.js)

It needs the [Tampermonkey](https://www.tampermonkey.net/) extension first. In Chrome, also open the extension's details and turn on **Allow user scripts**. Updates then arrive by themselves. Each version is also kept as a [release](https://github.com/achma-learning/msps-data/releases?q=msps-helper&expanded=true), with the file attached; a copy installed from there updates the same way.

On the ministry's sites and in Google results, it puts a label next to each document link, with a color and a word:

| Label | Color | Meaning |
|---|---|---|
| **nouveau** | red | not found before |
| **en attente** | yellow | found by the Monday robot, waits for the owner's tick |
| **wiki** | green | already in the wiki; click to open its page |
| **archive DRH** | purple | HR document, already in the owner's private archive |
| **DRH ?** | white, purple edge | HR document, and the archive's list is not loaded |
| **lien mort** | white, grey edge | HR document whose link is broken on the ministry's site: nothing to save |
| **écarté** | grey | seen before and left out on purpose |

A small panel, bottom left, counts the documents of each color and copies the new links in one click. Its « – » button folds it into a small *wiki* icon, with the number of new documents; the choice is remembered. On the HR site, « Chercher sur tout le site » reads its lists one by one and shows the files that the private archive does not have yet. The 🔁 button reads all the lists again, then starts that search on the HR site; the installed version is at the bottom of the window. The 🔼 button opens the latest version in the extension: confirm, then reload the page. The script also repairs the ministry's broken `auth-` links. It reads this wiki's list of known addresses and, on GitHub, the public list of waiting documents. The HR archive's list is private: « Connecter GitHub » reads it, and the private waiting room's list, with the owner's own GitHub sign-in in that browser (no password or token is kept, and anyone else gets nothing), or the owner picks the files by hand. It stays in their browser. If GitHub signs out, the last lists still serve and the panel says so. The script sends nothing about the pages you visit.

To try it, open the ministry's [Guides & Manuels](https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx) page. Guide in French: [Chercher sur le web](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur) · Code: [`msps-helper.user.js`](./docs/assets/msps-helper.user.js)

## What it is

A MkDocs Material wiki listing 2454 MSPS documents: national guides, treatment protocols, strategies, programme fact sheets, surveys (ENPSF, Santé en chiffres), epidemiological bulletins (back to 1990), 601 legal texts (laws, décrets, arrêtés, circulaires, many also in their Arabic version), the poison centre's (CAPM) conduites à tenir and all 53 issues of *Revue Toxicologie Maroc*, CAPM safety alerts, vigilance forms and lab fiches, Sehati posters and leaflets, the regional lists of rabies centres, and 249 Sehati health articles. Web pages are saved as PDF snapshots, so even content that was never a file has a backup. Mostly French, 459 in Arabic, 114 bilingual. No duplicates: when a document has several editions, all are kept, the newest is labelled *Dernière version* and older ones point to it. Documents made to be printed (posters, leaflets, one-page sheets) carry the **Affiche** label and are gathered on one page. The guides a GP in a *centre de santé* keeps at hand carry the **Guides2print** label and have their own page too. Each one has its own page with year, type, theme and language tags, and two buttons: **our backup copy on GitHub** and **the official MSPS link**.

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
- **Check every source site for new documents:** the sites are listed in [`relevant-website.txt`](./relevant-website.txt). Every Monday a workflow checks them all by itself, lists what is new in one GitHub issue, and adds what the owner ticked there. To do it by hand, this re-crawls the ones not checked for 6 months (`--all` for every site):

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

Each document page has a **Copie compressée et interactive (zip du thème)** button that opens the latest release; the JSON/CSV exports give the direct zip addresses (`compact_url`, `interactive_url`). A document added since the last rebuild has no button yet. The latest release, [`bundles-2027-01-01-2`](https://github.com/achma-learning/msps-data/releases/tag/bundles-2027-01-01-2), holds all 2,449 documents of 1 January 2027: the compressed copy is 3.31 GB for 4.17 GB of originals (79 %); the interactive copy has 25,776 bookmarks in 1,343 of 2,347 PDFs and 508 scans made searchable by OCR. In the first release, most of the PDFs without bookmarks were web snapshots or 1–3 page posters and notes, which need none. The biggest zips are those of *Maladies infectieuses* (1.0 and 1.1 GB): download them on Wi-Fi.

The two copies are rebuilt from the originals by **Actions → Build the backup and interactive bundles → Run workflow** (`.github/workflows/bundles.yml`). They are never committed: rewriting a file already in git makes the repo bigger, not smaller, because git keeps the old copy. Expect a modest saving from compression: 14 % in December 2026, 21 % in January 2027, because most bytes are scans whose images are already compressed. To build them on your own computer:

```bash
python3 scripts/make_compact.py --theme mere-enfant
```

```bash
python3 scripts/enhance_pdf.py --catalogue --theme mere-enfant
```

They write into `build/` (needs `pip install pymupdf pikepdf numpy pyyaml ocrmypdf`, plus `ghostscript` and `tesseract-ocr-fra`/`-ara`).

## Second home on the Internet Archive

GitHub is one copy. The Internet Archive (archive.org, a non-profit library) holds a second, independent one, so the collection survives even if this repo disappears. The two fail for different reasons (a company's policy versus a non-profit's lawsuits or outages), so losing both at once is much less likely than losing either.

**1. Every original, one item per document (automatic).** The workflow `.github/workflows/ia-originals.yml` runs twice a day and on demand (**Actions → Internet Archive: originals and Wayback captures → Run workflow**):
- it uploads each document's original to its own archive.org item `msps-maroc-<id>`, with its title, year, language, theme and official address (`scripts/ia_upload.py`). One item per document: a complaint disables a whole item, so it would hide one document, not a whole theme;
- for the 224 modified backups it downloads the original again from the official address and checks its checksum first;
- it makes sure the Wayback Machine has a capture of each document's official MSPS address (`scripts/wayback_save.py`). That capture proves where and when MSPS published the file, which an upload alone cannot;
- it saves its progress in `data/ia_items.tsv`, `data/ia_errors.tsv` and `data/wayback_saved.tsv` and redeploys the wiki, so each document page gets its **Internet Archive** and **Wayback Machine** buttons.

**archive.org's pace sets the speed.** After a burst of quick uploads, its anti-spam check refuses new ones ("Please reduce your request rate … appears to be spam"); since 24 December 2026 it refuses them all. So the workflow goes slowly: 40 documents a run at most, one every 5 minutes. While archive.org refuses, it tries once a week, and that run turns red. How the refusals were measured: the docstring of `scripts/ia_upload.py`.

**Privacy:** archive.org shows the email address of the uploading account in each item's public metadata, and prints it in its error messages (so it may appear in the public Actions logs; the uploader now hides it from its own output). The project's account uses an address without the owner's name. Keep that inbox alive: it is the only way to recover the account.

**2. A zip of the whole repo, once a year.** The workflow `.github/workflows/ia-yearly.yml` uploads it to archive.org as its own item, « msps-data yearly 2026 » (`msps-data-yearly-2026`). Made in January, it carries the year that has just ended. It tries every Sunday from January to March until the item exists, and turns red when archive.org refuses it. It uses free archive.org keys (https://archive.org/account/s3.php) stored as the repository secrets `IA_ACCESS_KEY` and `IA_SECRET_KEY` (**Settings → Secrets and variables → Actions**). The keys never appear in the repo.

**By hand**, if the workflow can't be used:

1. Download the repo as a zip: **Code → Download ZIP** on GitHub, or https://github.com/achma-learning/msps-data/archive/refs/heads/main.zip (about 2.5 GB).
2. Rename it with the date, e.g. `msps-data-2026-12-16.zip`.
3. Sign in at https://archive.org and open https://archive.org/upload.
4. Upload the zip. Title: *MSPS Maroc — documents du Ministère de la Santé (snapshot 2026-12-16)*. Subjects: `Maroc; santé; Ministère de la Santé; MSPS; documents officiels`. Description: link to this repo and to the site. Same collection each time (Community texts).
5. Note the archive.org address of the upload as a `DONE` line in [`manual-assistance.txt`](./manual-assistance.txt).

First full copy: [msps-data-maroc-snapshot-2026-12-20](https://archive.org/details/msps-data-maroc-snapshot-2026-12-20) (2.25 GB), from the time when a copy was made every 3 months.

## Offline copy on a USB drive

The copy that survives a hacked account, because it is unplugged. It needs Python 3.9 or later, git, and a drive with at least 32 GB free (format exFAT or NTFS). Once a month:

```bash
python scripts/offline_backup.py update E:\sauvegarde            # then unplug the drive
python scripts/offline_backup.py check E:\sauvegarde             # read every file again, without internet
python scripts/offline_backup.py restore E:\sauvegarde D:\essai  # rebuild everything from the drive alone
```

An update only adds: if the history on GitHub was rewritten or cut, the drive keeps the good version and the script says so. The drive also keeps its own list of SHA-256 fingerprints, so a file changed together with its list is noticed. A repository that names people goes only on an encrypted drive (`--private`).

## With an AI assistant, or with nobody

Most of it runs without anyone: every Monday the new documents are listed, every push publishes the site, and a [dated reminder](./.github/reminders/) opens as an issue when something yearly is due. If nobody ticks anything for months, the list waits, and a private repository keeps the files meanwhile.

For the rest, any assistant that reads [`AGENTS.md`](./AGENTS.md) can take over, without the history of earlier chats. With Google Antigravity:

1. Open **this repository's own folder**, not the folder above it: rules in sub-folders are not read.
2. First message: « Which rules did you load, and what is the next task? » It should name `AGENTS.md` and `CONTEXT.md`. If not: « Read AGENTS.md first ». Tried on 1 January 2027 with the four repositories added together: it loaded all four `AGENTS.md` and named the right tasks.
3. To let it work alone, type `/automation` and paste:

```text
Every Wednesday at 9:00, Africa/Casablanca time: read AGENTS.md in the repository achma-learning/msps-data and follow it. Take the oldest open issue labelled agent-task that was opened by github-actions[bot]. Do it on a new branch and open one pull request. Never merge, never push to main. If there is no such issue, or a pull request for it is already open, do nothing.
```

It is created paused: make the test run it offers, read the permissions it asks for, then switch it on. An action that was not allowed then is refused later. Steps read in [its documentation](https://antigravity.google/docs/commands/automation/) on 1 January 2027; the automation itself is not tried yet.

You keep two things: ticking the documents, and merging the pull requests.

## What's new

**The 2026 law on the Order of physicians (1 January 2027).** « [Les lois de la santé](https://achma-learning.github.io/msps-data/lois-sante/) » now holds law 045-26, which changes the Order's councils and elections but is not in force yet, and law 08-12 with those changes written in. The nursing and midwifery laws are there in Arabic too, with a consolidated law on medicine. A note says what the GST law changed in them.

[Full changelog →](./CHANGELOG.md)

## Later

Planned, not started (details in [`to-do.md`](./to-do.md)):
- A page on the grades of public-sector doctors (T079).
- Large files hosted on the Internet Archive only, once the repo nears 4.5 GB.
- « Santé AI »: questions answered from the whole collection, with the document and the page (T038, issue #15).

## Why I built this

The Ministry publishes great material, but it's spread over a dozen SharePoint pages, half the links are broken, and finding "that 2024 TB guide" takes ten minutes. I wanted every MSPS PDF I find in one place, sorted, searchable and downloadable.

There is a lot of relevant data that we are simply unaware of. So this is a tool to have the guides and the useful data in one place, tagged, easy to find. Later, for complex questions that cross several fields, an AI agent (« Santé AI ») will search these documents and answer, and say clearly that it is an unofficial tool.

## License

_No license file yet._ The documents belong to the Ministère de la Santé et de la Protection Sociale (and its bodies named on each page: CAPM, Sehati…). This repo keeps backup copies so they stay available. It is not an official site.

## See also

- [`AGENTS.md`](./AGENTS.md): the rules for AI assistants
- [`REPOSITORIES.md`](./REPOSITORIES.md): the map of the four repositories
- [`CONTEXT.md`](./CONTEXT.md): the project's memory
- [`CHANGELOG.md`](./CHANGELOG.md): the whole history
- [`TRAJECTORY.md`](./TRAJECTORY.md): the final goal and the to-do list
- [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md): exact errors, their cause and their fix
- [`search.md`](./search.md): how the documents were found, and how to search again
- [`to-do.md`](./to-do.md): later work, starting with the most important rule: three versions of each document (original for printing, compressed for a local backup, interactive for browsing)
