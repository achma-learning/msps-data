# msps-data

> Every guide, protocol and report from Morocco's Ministry of Health (MSPS), in one searchable wiki, sorted by theme and year, one click from the PDF.

**Quick start:** 1. `pip install -r requirements.txt` · 2. `mkdocs serve` · 3. open http://127.0.0.1:8000/msps-data/ and type in the filter box.

![The "Tous les documents" page filtered on "guide 2024"](./docs/assets/preview.png)

## What it is

A MkDocs Material wiki listing 218 MSPS documents: national guides, treatment protocols, national strategies, surveys (ENPSF, Santé en chiffres), epidemiological bulletins and reports. Each one has its own page with year, type and theme tags and a download button.

What makes it different: **the whole site comes from one YAML file** (`data/documents.yml`). No pages are written by hand per document, and every link points to the official sante.gov.ma file **with the broken `auth-` prefix already removed**.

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

Pushing to `main` deploys to GitHub Pages through `.github/workflows/pages.yml` (set Settings → Pages → Source to "GitHub Actions" once).

## Usage

- **Find a document:** search bar at the top, or **Documents → Tous les documents** and type words in any order (`tuberculose 2024 guide`). Accents don't matter.
- **Browse:** by **Thème** (infectious diseases, mother & child, NCDs, statistics…), **Par année**, or **Par tag**.
- **Add one document:** append an entry to `data/documents.yml` (`id`, `title`, `year`, `theme`, `type`, `source`, `url`). The site rebuilds itself.
- **Add a whole sante.gov.ma page at once:**

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl
```

Only new URLs are added; your hand edits are never overwritten. Theme and type are guessed, so check them.

- **Your own PDFs:** list them in a small manifest and run `python3 scripts/import_local.py manifest.yml --root <folder>`. They land in `archive/<theme>/`, never at the repo root (format in `docs/contribuer.md`).

Browsing sante.gov.ma yourself? Its links often go to `auth-www.sante.gov.ma` and die. Install the userscript [Sante.gov.ma – Fix auth- broken links](https://greasyfork.org/fr/scripts/569861-sante-gov-ma-fix-auth-broken-links) (Tampermonkey / Violentmonkey).

## What's new

First version of the wiki: 217 official documents scraped from 5 sante.gov.ma publication pages + the DRH *Guide des Actes* (2012), with year tags, a filterable table, the official MSPS links and a page of Google search tricks (`guide site:sante.gov.ma/Documents/ filetype:pdf`).

## Why I built this

The Ministry publishes great material, but it's spread over a dozen SharePoint pages, half the links are broken, and finding "that 2024 TB guide" takes ten minutes. I wanted every MSPS PDF I find in one place, sorted, searchable and downloadable.

## License

_No license file yet._ The documents themselves belong to the Ministère de la Santé et de la Protection Sociale. This repo only links to them (plus one locally stored guide). It is not an official site.

## See also

- [`CONTEXT.md`](./CONTEXT.md): for AI assistants joining the project
- [`TRAJECTORY.md`](./TRAJECTORY.md): the final goal and the to-do list
