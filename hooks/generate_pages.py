"""MkDocs hook: turns data/documents.yml into wiki pages at build time.

Nothing here is written to disk — pages are injected as virtual files (MkDocs >= 1.6),
so `mkdocs serve` never loops and the repo only stores the YAML.

Generated:
  documents/<id>.md   one page per document (tags: year, type, theme)
  themes/<theme>.md   table per theme
  annees.md           documents grouped by release year
  tous.md             every document in one filterable table
  affiches.md         documents made to be printed (`affiche: true`), by theme

Versions: an older edition has `superseded_by: <id of the newer edition>` (chains allowed).
The newest gets the tag "Dernière version" and the list of older ones; each older one gets
"Ancienne version", a warning box linking to the newest, and "(ancienne version)" in tables.
Duplicates: an entry with `duplicate_of: <id>` has no file and is left out of every list; its
page only redirects to the kept entry, so links that were already shared keep working.
"""
from collections import defaultdict
from pathlib import Path
import yaml
from mkdocs.structure.files import File
import logging

log = logging.getLogger('mkdocs.hooks.generate_pages')

# theme slug -> (label, material icon). Keep slugs in sync with scripts/make_catalogue.py THEMES.
THEMES = {
    "infectieux": ("Maladies infectieuses & surveillance", ":material-virus-outline:"),
    "mere-enfant": ("Santé de la mère, de l'enfant & des jeunes", ":material-human-female-boy:"),
    "mnt": ("Maladies non transmissibles", ":material-heart-pulse:"),
    "urgences": ("Urgences", ":material-ambulance:"),
    "addictologie-sante-mentale": ("Addictologie & santé mentale", ":material-brain:"),
    "nutrition": ("Nutrition", ":material-food-apple-outline:"),
    "statistiques": ("Statistiques & enquêtes nationales", ":material-chart-bar:"),
    "organisation": ("Organisation, stratégie & coopération", ":material-domain:"),
    "pharmacie": ("Médicaments & pharmacie", ":material-pill:"),
    "toxicologie": ("Toxicologie & intoxications (CAPM)", ":material-bottle-tonic-skull-outline:"),
    "reglementation": ("Textes juridiques & réglementation", ":material-scale-balance:"),
    "ressources-humaines": ("Ressources humaines & administratif", ":material-account-tie:"),
}

LANGS = {"fr": "Français", "ar": "العربية (arabe)", "en": "English", "fr+ar": "Bilingue fr/ar"}

VERSIONS = {}   # id -> {"latest": id, "group": [ids, newest first]} — filled in on_files
BY_ID = {}

REPO = {"url": "https://github.com/achma-learning/msps-data", "branch": "main"}  # set from mkdocs.yml in on_config

def on_config(config):
    REPO["url"] = (config.get("repo_url") or REPO["url"]).rstrip("/")
    return config

def _gh(d, kind="raw"):
    """GitHub URL of the backup copy. kind: raw (download) or blob (GitHub's PDF viewer)."""
    return f"{REPO['url']}/{kind}/{REPO['branch']}/{d['file']}"

def _load(config):
    path = Path(config["config_file_path"]).parent / "data" / "documents.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["documents"]

def _md(s):  # escape table-breaking chars
    return (s or "").replace("|", "∣").replace("\n", " ")

def _download(d, rel):
    """Table cell: GitHub backup (always first) + official MSPS link."""
    out = []
    if d.get("file"):
        ext = d["file"].rsplit(".", 1)[-1].upper()
        out.append(f"[:material-github: {ext}]({_gh(d)} \"Copie GitHub\")")
    if d.get("url"):
        out.append(f"[:material-web: MSPS]({d['url']} \"Version en ligne MSPS\")")
    return " · ".join(out) or "—"

def _year(d):
    return str(d["year"]) if d.get("year") else "Année inconnue"

def _anchor(y):
    return y if y.isdigit() else "annee-inconnue"

def _vlabel(d):
    v = VERSIONS.get(d["id"])
    if not v:
        return ""
    return " *(dernière version)*" if v["latest"] == d["id"] else " *(ancienne version)*"

def _resolve_versions(docs):
    """Follow superseded_by chains; returns {id: {"latest", "group"}} for every id that has versions."""
    by = {d["id"]: d for d in docs}
    latest = {}
    for d in docs:
        seen, cur = [d["id"]], d
        while cur.get("superseded_by"):
            nxt = cur["superseded_by"]
            assert nxt in by, f"{cur['id']}: superseded_by {nxt!r} is not an id in documents.yml"
            assert nxt not in seen, f"superseded_by loop: {' -> '.join(seen + [nxt])}"
            seen.append(nxt)
            cur = by[nxt]
        if len(seen) > 1:
            latest[d["id"]] = cur["id"]
    groups = defaultdict(list)
    for old, new in latest.items():
        groups[new].append(old)
    out = {}
    for new, olds in groups.items():
        group = [new] + sorted(olds, key=lambda i: (-(by[i].get("year") or 0), i))
        for i in group:
            out[i] = {"latest": new, "group": group}
    return out

def _table(docs, rel, show_theme=False):
    head = "| Année | Titre | Type | " + ("Thème | " if show_theme else "") + "Fichier |\n"
    head += "|---|---|---|" + ("---|" if show_theme else "") + "---|\n"
    rows = []
    for d in sorted(docs, key=lambda x: (-(x.get("year") or 0), x["title"].lower())):
        theme = f"[{THEMES[d['theme']][0]}]({rel}themes/{d['theme']}.md) | " if show_theme else ""
        pr = " :material-printer:{ title=\"Affiche (à imprimer)\" }" if d.get("affiche") else ""
        rows.append(f"| {_year(d)} | [{_md(d['title'])}]({rel}documents/{d['id']}.md){pr}{_vlabel(d)} | {d['type']} | {theme}{_download(d, rel)} |")
    return head + "\n".join(rows) + "\n"

def _doc_page(d):
    label, icon = THEMES[d["theme"]]
    tags = [_year(d), d["type"], label] + ([d["publisher"]] if d.get("publisher") not in (None, "MSPS") else [])
    if d.get("legal"):
        tags.append("Texte juridique")
    if d.get("affiche"):
        tags.append("Affiche")
    if d.get("lang"):
        tags.append(LANGS.get(d["lang"], d["lang"]))
    v = VERSIONS.get(d["id"])
    if v:
        tags.append("Dernière version" if v["latest"] == d["id"] else "Ancienne version")
    fm = yaml.safe_dump({"title": d["title"], "tags": tags, "hide": ["toc"]}, allow_unicode=True, width=1000)
    lines = [f"---\n{fm}---\n", f"# {d['title']}\n"]
    if v and v["latest"] != d["id"]:
        n = BY_ID[v["latest"]]
        lines.append(f"!!! warning \"Ancienne version\"\n    Une version plus récente existe : **[{_md(n['title'])}]({n['id']}.md)** ({_year(n)}). "
                     "Cette ancienne version reste archivée pour référence.\n")
    if d.get("note"):
        lines.append(f"{d['note']}\n")
    lines.append("| Champ | Valeur |\n|---|---|")
    lines.append(f"| **Année de publication** | {_year(d)} |")
    lines.append(f"| **Type** | {d['type']} |")
    lines.append(f"| **Thème** | {icon} [{label}](../themes/{d['theme']}.md) |")
    lines.append(f"| **Rubrique d'origine** | {d['source']} |")
    if d.get("lang"):
        lines.append(f"| **Langue** | {LANGS.get(d['lang'], d['lang'])} |")
    if d.get("legal"):
        lines.append("| **Nature** | :material-scale-balance: Texte juridique |")
    if d.get("affiche"):
        lines.append("| **Format** | :material-printer: Affiche — document conçu pour être imprimé et affiché ou distribué |")
    if d.get("pages"):
        lines.append(f"| **Pages** | {d['pages']} |")
    lines.append("")
    if d.get("publisher") and d["publisher"] != "MSPS":
        lines.insert(-1, f"| **Organisme** | {d['publisher']} |")
    if d.get("file"):
        size = f" · {d['size'] / 2**20:.1f} Mo" if d.get("size") else ""
        lines.append(f"[:material-github: Télécharger la copie GitHub{size}]({_gh(d)}){{ .md-button .md-button--primary }}")
        lines.append(f"[:material-file-eye-outline: Voir sur GitHub]({_gh(d, 'blob')}){{ .md-button }}")
    if d.get("url"):
        lines.append(f"[:material-web: Version en ligne MSPS]({d['url']}){{ .md-button }}")
    if d.get("source_page") and d["source_page"].startswith("http"):
        lines.append(f"[:material-open-in-new: Page source]({d['source_page']}){{ .md-button }}")
    for m in d.get("mirrors") or []:
        lines.append(f"[:material-content-copy: {m['label']}]({m['url']}){{ .md-button }}")
    if v:
        rows = []
        for i in v["group"]:
            o = BY_ID[i]
            mark = "dernière version" if i == v["latest"] else "ancienne version"
            here = " ← cette page" if i == d["id"] else ""
            rows.append(f"| {_year(o)} | [{_md(o['title'])}]({i}.md) | {mark}{here} |")
        lines.append("\n## Versions de ce document\n\n| Année | Titre | Statut |\n|---|---|---|\n" + "\n".join(rows) + "\n")
    notes = []
    if d.get("file"):
        notes.append(f"Copie de sauvegarde archivée le {d.get('archived', '?')} dans le dépôt GitHub (`{d['file']}`), au cas où le fichier disparaîtrait de sante.gov.ma.")
    if d.get("compressed"):
        notes.append("La copie GitHub a été compressée (images à 200 dpi) ; l'original non modifié est sur le site du MSPS.")
    if d.get("bookmarks_added"):
        notes.append("Signets (table des matières) ajoutés à la copie GitHub.")
    if d.get("snapshot"):
        notes.append("Ce contenu est une page web (pas un fichier) : la copie GitHub est une capture PDF de la page, faite le jour de l'archivage.")
    if d.get("from_wayback"):
        notes.append("Le lien officiel ne répondait plus : la copie GitHub a été récupérée depuis l'Internet Archive (Wayback Machine).")
    if d.get("url") and not d.get("file"):
        notes.append("Pas encore de copie GitHub" + (f" ({d['archive_error']})" if d.get("archive_error") else "") + ".")
    if notes:
        lines.append("\n!!! info \"Sauvegarde\"\n" + "\n".join(f"    {n}\n" for n in notes))
    return "\n".join(lines) + "\n"

def _dup_page(d):
    k = BY_ID[d["duplicate_of"]]
    return (f"---\ntitle: {yaml.safe_dump(d['title'], allow_unicode=True, width=1000).splitlines()[0]}\nsearch:\n  exclude: true\n---\n"
            f'<meta http-equiv="refresh" content="0; url=../{k["id"]}/">\n\n# {d["title"]}\n\n'
            f"Ce document était listé deux fois. Il est maintenant ici : **[{_md(k['title'])}]({k['id']}.md)**.\n")

def on_files(files, config):
    alldocs = _load(config)
    BY_ID.clear(); BY_ID.update({d["id"]: d for d in alldocs})
    for d in alldocs:
        if d.get("duplicate_of"):
            assert d["duplicate_of"] in BY_ID and not BY_ID[d["duplicate_of"]].get("duplicate_of"), \
                f"{d['id']}: duplicate_of must name a kept entry"
            files.append(File.generated(config, f"documents/{d['id']}.md", content=_dup_page(d)))
    docs = [d for d in alldocs if not d.get("duplicate_of")]
    VERSIONS.clear(); VERSIONS.update(_resolve_versions(docs))
    by_theme, by_year = defaultdict(list), defaultdict(list)
    for d in docs:
        assert d["theme"] in THEMES, f"unknown theme {d['theme']!r} in {d['id']} — add it to hooks/generate_pages.py"
        if d.get("file") and not (Path(config["config_file_path"]).parent / d["file"]).exists():
            log.warning(f"{d['id']}: file {d['file']} is missing from the repo")
        by_theme[d["theme"]].append(d)
        by_year[_year(d)].append(d)
        files.append(File.generated(config, f"documents/{d['id']}.md", content=_doc_page(d)))

    for slug, (label, icon) in THEMES.items():
        items = by_theme.get(slug, [])
        body = f"# {icon} {label}\n\n{len(items)} document(s).\n\n" + (_table(items, "../") if items else "_Aucun document pour l'instant._\n")
        files.append(File.generated(config, f"themes/{slug}.md", content=body))

    years = sorted(by_year, key=lambda y: (y == "Année inconnue", -int(y) if y.isdigit() else 0))
    body = "# Par année de publication\n\nL'année est celle du dossier de publication sur sante.gov.ma (`/Documents/AAAA/`), sinon celle du titre.\n\n"
    body += " · ".join(f"[{y}](#{_anchor(y)}) ({len(by_year[y])})" for y in years) + "\n\n"
    for y in years:
        body += f"## {y} {{#{_anchor(y)}}}\n\n" + _table(by_year[y], "", show_theme=True) + "\n"
    files.append(File.generated(config, "annees.md", content=body))

    body = ("---\nhide: [toc]\n---\n# Tous les documents\n\n"
            f"{len(docs)} documents. Tapez pour filtrer le tableau (titre, année, type, thème) :\n\n"
            '<input id="doc-filter" class="doc-filter" type="search" placeholder="ex. tuberculose 2024 guide" autofocus>\n\n'
            + _table(docs, "", show_theme=True))
    files.append(File.generated(config, "tous.md", content=body))

    aff = [d for d in docs if d.get("affiche")]
    body = ("# :material-printer: Affiches à imprimer\n\n"
            "Documents conçus pour être **imprimés** puis affichés ou distribués : affiches, dépliants, logigrammes, "
            "calendriers, conduites à tenir et protocoles d'une page, fiches de synthèse. "
            f"{len(aff)} document(s), classés par thème. Tous portent le tag **Affiche**.\n\n")
    for slug, (label, icon) in THEMES.items():
        items = [d for d in aff if d["theme"] == slug]
        if items:
            body += f"## {icon} {label}\n\n" + _table(items, "") + "\n"
    files.append(File.generated(config, "affiches.md", content=body))
    return files
