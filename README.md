# msps-data

> Every guide, protocol, report and legal text from Morocco's Ministry of Health (MSPS), in one searchable wiki, sorted by theme, year and language, one click from the PDF.

**Quick start:** 1. `pip install -r requirements.txt` · 2. `mkdocs serve` · 3. open http://127.0.0.1:8000/msps-data/ and type in the filter box.

![The "Tous les documents" page filtered on "guide 2024"](./docs/assets/preview.png)

## What it is

A MkDocs Material wiki listing 693 MSPS documents: national guides, treatment protocols, strategies, programme fact sheets, surveys (ENPSF, Santé en chiffres), epidemiological bulletins, 253 legal texts (laws, décrets, arrêtés, circulaires), the poison centre's (CAPM) conduites à tenir and all 53 issues of *Revue Toxicologie Maroc*, and Sehati health leaflets. Mostly French, 83 in Arabic, 37 bilingual. Each one has its own page with year, type, theme and language tags, and two buttons: **our backup copy on GitHub** and **the official MSPS link**.

What makes it different: **every PDF is backed up in this repo** (`archive/<theme>/`, 1.4 GB), so nothing is lost when sante.gov.ma moves or deletes a file. The whole site comes from one YAML file (`data/documents.yml`), and every official link has the broken `auth-` prefix removed.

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

Clone size: about 1.4 GB because of `archive/`. Pushing to `main` deploys to GitHub Pages through `.github/workflows/pages.yml` (set Settings → Pages → Source to "GitHub Actions" once).

## Usage

- **Find a document:** search bar at the top, or **Documents → Tous les documents** and type words in any order (`tuberculose 2024 guide`). Accents don't matter.
- **Browse:** by **Thème** (infectious diseases, mother & child, NCDs, statistics…), **Par année**, or **Par tag**.
- **Add one document:** append an entry to `data/documents.yml` (`id`, `title`, `year`, `theme`, `type`, `source`, `url`). The site rebuilds itself.
- **Check every source site for new documents:** the sites are listed in [`relevant-website.txt`](./relevant-website.txt). This re-crawls the ones not checked for 6 months (`--all` for every site):

```bash
python3 scripts/crawl_sources.py
```

- **Add one sante.gov.ma page by hand:**

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl
```

Only new URLs are added; your hand edits are never overwritten. Theme and type are guessed, so check them. Then back them up and add bookmarks:

```bash
python3 scripts/archive_files.py
```

```bash
python3 scripts/detect_lang.py
```

```bash
python3 scripts/add_bookmarks.py --write --catalogue
```

- **Your own PDFs:** list them in a small manifest and run `python3 scripts/import_local.py manifest.yml --root <folder>`. They land in `archive/<theme>/`, never at the repo root (format in `docs/contribuer.md`).

Browsing sante.gov.ma yourself? Its links often go to `auth-www.sante.gov.ma` and die. Install the userscript [Sante.gov.ma – Fix auth- broken links](https://greasyfork.org/fr/scripts/569861-sante-gov-ma-fix-auth-broken-links) (Tampermonkey / Violentmonkey).

## What's new

**Legal texts, CAPM and Sehati:** 253 legal texts (tag *Texte juridique*), 71 CAPM documents including the whole *Revue Toxicologie Maroc*, and 30 Sehati leaflets were added, all backed up (691 of 693). Every page now shows its language. Source sites live in `relevant-website.txt` and are re-checked every 6 months. The site is now MSPS-only.

## Why I built this

The Ministry publishes great material, but it's spread over a dozen SharePoint pages, half the links are broken, and finding "that 2024 TB guide" takes ten minutes. I wanted every MSPS PDF I find in one place, sorted, searchable and downloadable.

## License

_No license file yet._ The documents belong to the Ministère de la Santé et de la Protection Sociale (and its bodies named on each page: CAPM, Sehati…). This repo keeps backup copies so they stay available. It is not an official site.

## See also

- [`CONTEXT.md`](./CONTEXT.md): for AI assistants joining the project
- [`TRAJECTORY.md`](./TRAJECTORY.md): the final goal and the to-do list
