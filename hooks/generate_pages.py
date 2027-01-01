"""MkDocs hook: turns data/documents.yml into wiki pages at build time.

Nothing here is written to disk — pages are injected as virtual files (MkDocs >= 1.6),
so `mkdocs serve` never loops and the repo only stores the YAML.

Generated:
  documents/<id>.md   one page per document (tags: year, type, theme)
  themes/<theme>.md   table per theme
  annees.md           documents grouped by release year
  tous.md             every document in one filterable table
  affiches.md         documents made to be printed (`affiche: true`), by theme
  guides2print.md     the GP's desk set (`guides2print: true`): guides a médecin généraliste in a
                      centre de santé (ESSP) prints and keeps at hand, by theme, with page counts
  documents.json      the whole catalogue for machines / AI agents (one clean record per document)
  catalogue/<theme>.json  the same records, one file per theme (smaller reads for AI agents)
  documents.csv       the same, as a spreadsheet
  adresses.json       every known address -> id, plus the files left out (for docs/assets/msps-helper.user.js)
  llms.txt            short entry guide for AI tools (llmstxt.org format)

Versions: an older edition has `superseded_by: <id of the newer edition>` (chains allowed).
The newest gets the tag "Dernière version" and the list of older ones; each older one gets
"Ancienne version", a warning box linking to the newest, and "(ancienne version)" in tables and
after its own title, so search results say it too; it also ranks lower there (OLD_BOOST).
Duplicates: an entry with `duplicate_of: <id>` has no file and is left out of every list; its
page only redirects to the kept entry, so links that were already shared keep working.
"""
from collections import defaultdict
import csv, io, json, subprocess, sys, urllib.parse
from pathlib import Path
import yaml
from mkdocs.structure.files import File
import logging

log = logging.getLogger('mkdocs.hooks.generate_pages')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from urlkey import catalogue_keys, skipped_keys  # noqa: E402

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
IA = {}         # id -> row of data/ia_items.tsv (archive.org item), written by scripts/ia_upload.py
EXTRAITS = {}   # id -> extracts to print cut from that document (data/extraits.yml, scripts/make_extraits.py)
EXTRAIT_KINDS = {"logigramme": ":material-sitemap: Logigramme", "formulaire": ":material-form-select: Formulaire, registre",
                 "tableau": ":material-table: Tableau, fiche"}
WAYBACK = {}    # id -> row of data/wayback_saved.tsv (capture of the official address), by scripts/wayback_save.py
BUNDLED = {}    # id -> row of data/bundles.tsv (documents in the latest bundles release), by .github/workflows/bundles.yml

REPO = {"url": "https://github.com/achma-learning/msps-data", "branch": "main"}  # set from mkdocs.yml in on_config
# Theme bundles built by .github/workflows/bundles.yml: compact-<theme>.zip (compressed copy, local backup) and
# interactive-<theme>.zip (bookmarks + « Accueil » button + OCR). Pages link to the release page (a theme zip
# can be 850 MB: no one-click download); the exports give the direct asset URLs.
BUNDLES = "/releases/latest"
# Site search. Pages that only list documents repeat every title, so they stay out of the index (docs/tags.md does the same).
NO_SEARCH = "search:\n  exclude: true\n"
OLD_BOOST = 0.2  # score of an older edition in the search results: below the edition that replaced it, still findable
# WHO NCD Country Capacity Survey document base: files the ministry itself deposited (search.md, method 8).
# Training material for health professionals in post (field `formation_continue: true`), the same tag as the DU/DIU section of
# liens-utiles.md: the owner's name for it, kept as written.
FORMATION_CONTINUE = "formation-continue"
OMS_NCDCCS = ("https://extranet.who.int/ncdccs/", "https://extranet.who.int/ncdccs/documents/Db", "Base OMS NCD CCS")
# The Ministry's human-resources directorate (drh.sante.gov.ma), derived from the address (official url or a mirror),
# so no field to keep up. Its circulars (type Circulaire, most in the folder /Circulaires/) get the owner's tag name
# (2026-12-26); its other files (guides, publications, legal texts) get the same info row, pointing to the Publications list.
DRH = ("https://drh.sante.gov.ma/", "https://drh.sante.gov.ma/Pages/Circulaires.aspx", "drh-circulaires",
       "https://drh.sante.gov.ma/Circulaires/", "https://drh.sante.gov.ma/Pages/Publications-DRH.aspx")
# Partners named in a document (field `partners: [key]`): key -> (tag, website, what the row says). A key, not the
# name, is stored, so a partner that changes its name (the foundation now signs « Association Lalla Salma de lutte
# contre le cancer ») is renamed here once.
PARTNERS = {
    "fls": ("Fondation Lalla Salma", "https://www.contrelecancer.ma/fr/",
            "document élaboré ou publié avec la Fondation Lalla Salma – Prévention et traitement des cancers "
            "(aujourd'hui Association Lalla Salma de lutte contre le cancer)"),
    "somipev": ("SOMIPEV", "https://somipev.ma/category/production-scientifique/",
                "recommandation ou guide de la Société marocaine d'infectiologie pédiatrique et de vaccinologie "
                "(société savante, pas un texte du Ministère ; ajoutée au catalogue à la demande du propriétaire)"),
}

def on_config(config):
    REPO["url"] = (config.get("repo_url") or REPO["url"]).rstrip("/")
    return config

def _gh(d, kind="raw"):
    """GitHub URL of the backup copy. kind: raw (download) or blob (GitHub's PDF viewer)."""
    return f"{REPO['url']}/{kind}/{REPO['branch']}/{d['file']}"

def _load(config):
    path = Path(config["config_file_path"]).parent / "data" / "documents.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["documents"]

def _backups(root):
    """Paths of the backups: the files on disk, plus those git tracks but did not check out
    (the site is built without the 3.6 GB of archive/, see .github/workflows/pages.yml)."""
    out = {p.relative_to(root).as_posix() for p in (root / "archive").rglob("*") if p.is_file()}
    try:
        out |= {l[2:] for l in subprocess.run(["git", "-C", str(root), "ls-files", "-t", "-z", "archive"], capture_output=True,
                                              text=True, check=True).stdout.split("\0") if l.startswith("S ")}
    except (OSError, subprocess.CalledProcessError):
        pass  # not a git clone (zip download): only the files on disk count
    return out

def _tsv(config, name):
    """Rows of a state file written by the Internet Archive workflow, by id ({} if not there yet)."""
    path = Path(config["config_file_path"]).parent / "data" / name
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}

def _load_extraits(config):
    """Extracts by document id, defaults merged in, with the size of each built file."""
    root = Path(config["config_file_path"]).parent
    path = root / "data" / "extraits.yml"
    out = defaultdict(list)
    if not path.exists():
        return out
    spec = yaml.safe_load(path.read_text(encoding="utf-8"))
    for e in spec.get("extraits") or []:
        e = {**(spec.get("defaults") or {}).get(e["doc"], {}), **e}
        e["file"] = f"extraits/{e['doc']}/{e['slug']}.pdf"
        f = root / e["file"]
        e["size"] = f.stat().st_size if f.exists() else None
        if not f.exists():
            log.warning(f"extract {e['file']} is missing: run scripts/make_extraits.py")
        out[e["doc"]].append(e)
    return out

def _extraits_table(items, rel=""):
    rows = []
    for e in items:
        size = f" ({e['size'] / 2**10:.0f} ko)" if e.get("size") else ""
        warn = f"<br>:material-alert: **{_md(e['warning'])}**" if e.get("warning") else ""
        if e.get("newer") in BY_ID:
            warn += f" [Voir la version actuelle]({rel}{e['newer']}.md)."
        pages = f"p. {e['printed']}" if e.get("printed") else "p. " + ", ".join(map(str, e["pages"]))
        rows.append(f"| {EXTRAIT_KINDS.get(e['kind'], e['kind'])} | **{_md(e['title'])}**{warn} | {pages} | {_md(e['gp'])} | "
                    f"[:material-file-pdf-box: PDF A4{size}]({_gh(e)}) · [voir]({_gh(e, 'blob')}) |")
    return ("| Type | Extrait | Page | Pour le médecin généraliste | Fichier |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n")

def _ia_url(d):
    r = IA.get(d["id"])
    return f"https://archive.org/details/{r['identifier']}" if r else None

def _ia_original(d):
    r = IA.get(d["id"])
    return bool(r) and r["kind"] != "github-copy"

def _official_live(d):
    """An official address the Wayback Machine can still capture: a web address, not already an archive.org one, not dead."""
    u = d.get("url") or ""
    return u.startswith("http") and "archive.org/" not in u and not d.get("from_wayback")

def _wayback_url(d):
    r = WAYBACK.get(d["id"])
    return f"https://web.archive.org/web/{r['timestamp']}/{r['url']}" if r and r["status"] == "success" and r["timestamp"] else None

def _oms_ncdccs(d):
    """True when the document (its url or a mirror) is in the WHO NCD CCS base: derived, so no field to keep up."""
    return any((u or "").startswith(OMS_NCDCCS[0]) for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []])

def _drh(d):
    """None, "circulaire" (a circular found on the DRH site, as its url or a mirror) or "publication" (another file whose
    official url is on the DRH site; a law the DRH only copies, as a mirror, is not one)."""
    url = d.get("url") or ""
    urls = [url] + [m["url"] for m in d.get("mirrors") or []]
    if d.get("type") == "Circulaire" and any(u.startswith(DRH[0]) for u in urls):
        return "circulaire"
    return "publication" if url.startswith(DRH[0]) else None

def _partners(d):
    return [PARTNERS[k] for k in d.get("partners") or []]

def _bundle_url(d, kind):
    """Direct URL of the theme zip holding this document's compressed or interactive copy."""
    if not d.get("file") or (kind == "interactive" and not d["file"].lower().endswith(".pdf")):
        return None
    row = BUNDLED.get(d["id"])
    if not row or row.get(kind) != "1" or row.get("theme") != d["theme"]:
        return None
    return f"{REPO['url']}{BUNDLES}/download/{kind}-{d['theme']}.zip"

def _md(s):  # escape table-breaking chars
    return (s or "").replace("|", "∣").replace("\n", " ")

# Who serves the `url`, for its button: most are the ministry's sites, the rest must not be called "MSPS".
SITE_NAMES = [("sante.gov.ma", "MSPS"), ("sehati.gov.ma", "MSPS"), ("santejeunes.ma", "MSPS"), ("capm-sante.ma", "CAPM"),
              ("bo.ai.mmsp.gov.ma", "BO Search"), ("who.int", "OMS"), ("hcp.ma", "HCP"), ("inh.ma", "INH"),
              ("ammps.gov.ma", "AMMPS"), ("onssa.gov.ma", "ONSSA"), ("data.gov.ma", "data.gov.ma"),
              ("contrelecancer.ma", "Fondation Lalla Salma"), ("somipev.ma", "SOMIPEV"), ("archive.org", "Internet Archive")]

def _site(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return next((name for dom, name in SITE_NAMES if host == dom or host.endswith("." + dom)), "officielle")

def _download(d, rel):
    """Table cell: GitHub backup (always first) + online link, named after its site."""
    out = []
    if d.get("file"):
        ext = d["file"].rsplit(".", 1)[-1].upper()
        out.append(f"[:material-github: {ext}]({_gh(d)} \"Copie GitHub\")")
    if d.get("url"):
        out.append(f"[:material-web: {_site(d['url'])}]({d['url']} \"Version en ligne {_site(d['url'])}\")")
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
        pr += " :material-stethoscope:{ title=\"Guides2print (médecin généraliste, centre de santé)\" }" if d.get("guides2print") else ""
        rows.append(f"| {_year(d)} | [{_md(d['title'])}]({rel}documents/{d['id']}.md){pr}{_vlabel(d)} | {d['type']} | {theme}{_download(d, rel)} |")
    return head + "\n".join(rows) + "\n"

def _doc_page(d):
    label, icon = THEMES[d["theme"]]
    tags = [_year(d), d["type"], label] + ([d["publisher"]] if d.get("publisher") not in (None, "MSPS") else [])
    if d.get("legal"):
        tags.append("Texte juridique")
    if d.get("affiche"):
        tags.append("Affiche")
    if d.get("guides2print"):
        tags.append("Guides2print")
    if d.get("formation_continue"):
        tags.append(FORMATION_CONTINUE)
    if _oms_ncdccs(d):
        tags.append(OMS_NCDCCS[2])
    if _drh(d) == "circulaire":
        tags.append(DRH[2])
    tags += [p[0] for p in _partners(d)]
    if d.get("lang"):
        tags.append(LANGS.get(d["lang"], d["lang"]))
    v = VERSIONS.get(d["id"])
    if v:
        tags.append("Dernière version" if v["latest"] == d["id"] else "Ancienne version")
    tags = list(dict.fromkeys(tags))  # a publisher that is also a partner (SOMIPEV) is tagged once
    meta = {"title": d["title"], "tags": tags, "hide": ["toc"]}
    old = bool(v) and v["latest"] != d["id"]
    if old:
        meta["search"] = {"boost": OLD_BOOST}
    fm = yaml.safe_dump(meta, allow_unicode=True, width=1000)
    lines = [f"---\n{fm}---\n", f"# {d['title']}{' (ancienne version)' if old else ''}\n"]
    if old:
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
    if d.get("guides2print"):
        lines.append("| **Usage** | :material-stethoscope: [Guides2print](../guides2print.md) — guide de référence du médecin généraliste en centre de santé (ESSP), à imprimer et garder au cabinet |")
    if d.get("formation_continue"):
        lines.append(f"| **Formation continue** | :material-school-outline: support de formation des professionnels de santé — voir aussi les "
                     "[DU / DIU des facultés de médecine](../liens-utiles.md#formation-continue) |")
    if _oms_ncdccs(d):
        lines.append(f"| **Aussi à l'OMS** | :material-earth: [{OMS_NCDCCS[2]}]({OMS_NCDCCS[1]}) — déposé par le Ministère dans la base de l'OMS sur les maladies non transmissibles (recherche « Morocco ») |")
    if _drh(d) == "circulaire":
        lines.append(f"| **Ressources humaines** | :material-account-tie-outline: circulaire de la Direction des ressources humaines du Ministère — "
                     f"[liste officielle des circulaires]({DRH[1]}) |")
    elif _drh(d):
        page = d.get("source_page") if (d.get("source_page") or "").startswith(DRH[0]) else DRH[4]
        lines.append(f"| **Ressources humaines** | :material-account-tie-outline: document publié par la Direction des ressources humaines du Ministère — "
                     f"[page officielle]({page}) |")
    for name, site, what in _partners(d):
        lines.append(f"| **Partenaire** | :material-handshake-outline: [{name}]({site}) — {what} |")
    if d.get("pages"):
        lines.append(f"| **Pages** | {d['pages']} |")
    lines.append("")
    if d.get("publisher") and d["publisher"] != "MSPS":
        lines.insert(-1, f"| **Organisme** | {d['publisher']} |")
    if d.get("file"):
        size = f" · {d['size'] / 2**20:.1f} Mo" if d.get("size") else ""
        lines.append(f"[:material-github: Télécharger la copie GitHub{size}]({_gh(d)}){{ .md-button .md-button--primary }}")
        lines.append(f"[:material-file-eye-outline: Voir sur GitHub]({_gh(d, 'blob')}){{ .md-button }}")
    if _ia_url(d):
        label = "Original sur l'Internet Archive" if _ia_original(d) else "Copie sur l'Internet Archive"
        lines.append(f"[:material-archive-outline: {label}]({_ia_url(d)}){{ .md-button }}")
    if d.get("url"):
        lines.append(f"[:material-web: Version en ligne {_site(d['url'])}]({d['url']}){{ .md-button }}")
    if d.get("source_page") and d["source_page"].startswith("http"):
        lines.append(f"[:material-open-in-new: Page source]({d['source_page']}){{ .md-button }}")
    for m in d.get("mirrors") or []:
        lines.append(f"[:material-content-copy: {m['label']}]({m['url']}){{ .md-button }}")
    if _wayback_url(d):
        ts = WAYBACK[d["id"]]["timestamp"]
        lines.append(f"[:material-history: Capture Wayback Machine ({ts[6:8]}/{ts[4:6]}/{ts[:4]})]({_wayback_url(d)}){{ .md-button }}")
    elif _official_live(d):
        lines.append(f"[:material-history: Copies Wayback Machine](https://web.archive.org/web/*/{d['url']}){{ .md-button }}")
    if _official_live(d):
        lines.append(f"[:material-cloud-upload-outline: Sauvegarder sur la Wayback Machine](https://web.archive.org/save/{d['url']})"
                     "{ .md-button title=\"Demande à l'Internet Archive une copie datée de l'adresse officielle, maintenant\" }")
    has_c, has_i = bool(_bundle_url(d, "compact")), bool(_bundle_url(d, "interactive"))
    if has_c or has_i:
        what = "compressée et interactive" if (has_c and has_i) else ("compressée" if has_c else "interactive")
        lines.append(f"[:material-folder-zip-outline: Copie {what} (zip du thème)]({REPO['url']}{BUNDLES}){{ .md-button }}")
    if v:
        rows = []
        for i in v["group"]:
            o = BY_ID[i]
            mark = "dernière version" if i == v["latest"] else "ancienne version"
            here = " ← cette page" if i == d["id"] else ""
            rows.append(f"| {_year(o)} | [{_md(o['title'])}]({i}.md) | {mark}{here} |")
        lines.append("\n## Versions de ce document\n\n| Année | Titre | Statut |\n|---|---|---|\n" + "\n".join(rows) + "\n")
    if EXTRAITS.get(d["id"]):
        lines.append("\n## :material-printer: Extraits à imprimer\n\n"
                     "Pages originales de ce document, découpées et mises au format A4 (affiche, formulaire ou tableau), "
                     "sans rien redessiner ni retaper. Chaque fichier porte la source, la page et la version. "
                     "Toujours vérifier qu'aucune recommandation plus récente n'existe.\n\n" + _extraits_table(EXTRAITS[d["id"]]))
    notes = []
    if d.get("file"):
        notes.append(f"Copie de sauvegarde archivée le {d.get('archived', '?')} dans le dépôt GitHub (`{d['file']}`), au cas où le fichier disparaîtrait de sante.gov.ma.")
    if _ia_url(d):
        kind = IA[d["id"]]["kind"]
        what = {"original": "le fichier original", "snapshot": "la même capture",
                "redownloaded": "le fichier original, téléchargé de nouveau sur le site officiel et vérifié par son empreinte",
                "redownloaded-pages": "le fichier original, téléchargé de nouveau sur le site officiel",
                "github-copy": "la copie GitHub (l'original n'a pas encore été retrouvé)"}.get(kind, "une copie")
        notes.append(f"Deuxième copie, indépendante de GitHub : {what}, sur l'[Internet Archive]({_ia_url(d)}).")
    elif d.get("file"):
        notes.append("Deuxième copie sur l'Internet Archive : en cours d'envoi (archive.org accepte quelques dizaines de fichiers par jour) ; "
                     "un bouton « Internet Archive » apparaîtra ici."
                     + (" En attendant, « Sauvegarder sur la Wayback Machine » fait garder par l'Internet Archive une copie datée de "
                        "l'adresse officielle." if _official_live(d) else ""))
    if _wayback_url(d):
        notes.append(f"La [Wayback Machine]({_wayback_url(d)}) a capturé l'adresse officielle : preuve que ce fichier y était publié à cette date.")
    where = "sur l'Internet Archive (pour l'impression)" if _ia_original(d) else "sur le site du MSPS"
    if d.get("compressed"):
        notes.append(f"La copie GitHub a été compressée (images à 200 dpi) ; l'original non modifié est {where}.")
    if d.get("bookmarks_added"):
        notes.append("Signets (table des matières) ajoutés à la copie GitHub" + ("; l'original sans signets est sur l'Internet Archive." if _ia_original(d) else "."))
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
    return (f"---\ntitle: {yaml.safe_dump(d['title'], allow_unicode=True, width=1000).splitlines()[0]}\n{NO_SEARCH}---\n"
            f'<meta http-equiv="refresh" content="0; url=../{k["id"]}/">\n\n# {d["title"]}\n\n'
            f"Ce document était listé deux fois. Il est maintenant ici : **[{_md(k['title'])}]({k['id']}.md)**.\n")

def on_files(files, config):
    alldocs = _load(config)
    BY_ID.clear(); BY_ID.update({d["id"]: d for d in alldocs})
    IA.clear(); IA.update(_tsv(config, "ia_items.tsv"))
    WAYBACK.clear(); WAYBACK.update(_tsv(config, "wayback_saved.tsv"))
    BUNDLED.clear(); BUNDLED.update(_tsv(config, "bundles.tsv"))
    EXTRAITS.clear(); EXTRAITS.update(_load_extraits(config))
    for k in EXTRAITS:
        assert k in BY_ID and not BY_ID[k].get("duplicate_of"), f"data/extraits.yml: unknown document {k}"
    for d in alldocs:
        if d.get("duplicate_of"):
            assert d["duplicate_of"] in BY_ID and not BY_ID[d["duplicate_of"]].get("duplicate_of"), \
                f"{d['id']}: duplicate_of must name a kept entry"
            files.append(File.generated(config, f"documents/{d['id']}.md", content=_dup_page(d)))
    docs = [d for d in alldocs if not d.get("duplicate_of")]
    VERSIONS.clear(); VERSIONS.update(_resolve_versions(docs))
    by_theme, by_year = defaultdict(list), defaultdict(list)
    backups = _backups(Path(config["config_file_path"]).parent)
    for d in docs:
        assert d["theme"] in THEMES, f"unknown theme {d['theme']!r} in {d['id']} — add it to hooks/generate_pages.py"
        bad = [k for k in d.get("partners") or [] if k not in PARTNERS]
        assert not bad, f"unknown partner {bad} in {d['id']} — add it to PARTNERS in hooks/generate_pages.py"
        if d.get("file") and d["file"] not in backups:
            log.warning(f"{d['id']}: file {d['file']} is missing from the repo")
        by_theme[d["theme"]].append(d)
        by_year[_year(d)].append(d)
        files.append(File.generated(config, f"documents/{d['id']}.md", content=_doc_page(d)))

    for slug, (label, icon) in THEMES.items():
        items = by_theme.get(slug, [])
        body = f"---\n{NO_SEARCH}---\n# {icon} {label}\n\n{len(items)} document(s).\n\n" + (_table(items, "../") if items else "_Aucun document pour l'instant._\n")
        files.append(File.generated(config, f"themes/{slug}.md", content=body))

    years = sorted(by_year, key=lambda y: (y == "Année inconnue", -int(y) if y.isdigit() else 0))
    body = f"---\n{NO_SEARCH}---\n# Par année de publication\n\nL'année est celle du dossier de publication sur sante.gov.ma (`/Documents/AAAA/`), sinon celle du titre.\n\n"
    body += " · ".join(f"[{y}](#{_anchor(y)}) ({len(by_year[y])})" for y in years) + "\n\n"
    for y in years:
        body += f"## {y} {{#{_anchor(y)}}}\n\n" + _table(by_year[y], "", show_theme=True) + "\n"
    files.append(File.generated(config, "annees.md", content=body))

    body = (f"---\nhide: [toc]\n{NO_SEARCH}---\n# Tous les documents\n\n"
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
    n = sum(len(v) for v in EXTRAITS.values())
    if n:
        body += ("## :material-content-cut: Extraits à imprimer {#extraits}\n\n"
                 f"{n} logigrammes, formulaires et tableaux découpés dans des guides du Ministère : la page originale, "
                 "mise au format A4, sans rien redessiner ni retaper, avec la source, la page et la version.\n\n")
        for k, items in EXTRAITS.items():
            body += f"### [{_md(BY_ID[k]['title'])}](documents/{k}.md) ({_year(BY_ID[k])})\n\n" + _extraits_table(items, "documents/") + "\n"
    files.append(File.generated(config, "affiches.md", content=body))
    files.append(File.generated(config, "guides2print.md", content=_guides2print_page(docs)))
    _exports(files, config, docs)
    return files

def _guides2print_page(docs):
    g = [d for d in docs if d.get("guides2print")]
    old = [d["id"] for d in g if VERSIONS.get(d["id"], {}).get("latest", d["id"]) != d["id"]]
    assert not old, f"guides2print is for the newest version only, move it from: {old}"
    total = sum(d.get("pages") or 0 for d in g)
    body = ("---\nhide: [toc]\n---\n# :material-stethoscope: Guides2print — le classeur du médecin généraliste\n\n"
            "Les guides, protocoles, logigrammes et référentiels du MSPS utiles au **médecin généraliste en centre de santé** "
            "(établissement de soins de santé primaires, ESSP) : consultation, dépistage, vaccination, orientation dans les "
            "filières de soins, déclaration obligatoire, certificat de décès, intoxications. À imprimer et à garder au cabinet.\n\n"
            f"{len(g)} document(s)" + (f", environ {total} pages" if total else "") + ". Seule la dernière version de chaque "
            "document est listée. Tous portent le tag **Guides2print**. Le nombre de pages aide à prévoir l'impression.\n\n"
            '<input id="doc-filter" class="doc-filter" type="search" placeholder="ex. diabète, vaccination, tuberculose">\n\n')
    for slug, (label, icon) in THEMES.items():
        items = sorted((d for d in g if d["theme"] == slug), key=lambda x: (-(x.get("year") or 0), x["title"].lower()))
        if not items:
            continue
        body += f"## {icon} {label}\n\n| Année | Titre | Type | Pages | Fichier |\n|---|---|---|---|---|\n"
        for d in items:
            pr = " :material-printer:{ title=\"Affiche (à imprimer)\" }" if d.get("affiche") else ""
            body += f"| {_year(d)} | [{_md(d['title'])}](documents/{d['id']}.md){pr} | {d['type']} | {d.get('pages') or '—'} | {_download(d, '')} |\n"
        body += "\n"
    return body

EXPORT_FIELDS = ["id", "title", "year", "theme", "theme_label", "type", "lang", "publisher", "legal", "affiche", "guides2print", "formation_continue", "oms_ncdccs", "drh_circulaires", "partners",
                 "version", "latest_version", "official_url", "backup_url", "ia_url", "ia_original", "wayback_url",
                 "compact_url", "interactive_url", "extraits",
                 "page_url", "source", "source_page",
                 "pages", "size", "sha256", "snapshot", "from_wayback", "note"]

def _record(d, site):
    v = VERSIONS.get(d["id"])
    return {
        "id": d["id"], "title": d["title"], "year": d.get("year"), "theme": d["theme"],
        "theme_label": THEMES[d["theme"]][0], "type": d.get("type"), "lang": d.get("lang"),
        "publisher": d.get("publisher", "MSPS"), "legal": bool(d.get("legal")), "affiche": bool(d.get("affiche")),
        "guides2print": bool(d.get("guides2print")), "formation_continue": bool(d.get("formation_continue")), "oms_ncdccs": _oms_ncdccs(d), "drh_circulaires": _drh(d) == "circulaire", "partners": "; ".join(p[0] for p in _partners(d)) or None,
        "version": ("latest" if v["latest"] == d["id"] else "old") if v else None,
        "latest_version": v["latest"] if v and v["latest"] != d["id"] else None,
        "official_url": d.get("url"), "backup_url": _gh(d) if d.get("file") else None,
        "ia_url": _ia_url(d), "ia_original": _ia_original(d), "wayback_url": _wayback_url(d),
        "compact_url": _bundle_url(d, "compact"), "interactive_url": _bundle_url(d, "interactive"),
        "extraits": " ; ".join(_gh(e) for e in EXTRAITS.get(d["id"], [])) or None,
        "page_url": f"{site}documents/{d['id']}/", "source": d.get("source"), "source_page": d.get("source_page"),
        "pages": d.get("pages"), "size": d.get("size"), "sha256": d.get("sha256"),
        "snapshot": bool(d.get("snapshot")), "from_wayback": bool(d.get("from_wayback")), "note": d.get("note"),
    }

def _exports(files, config, docs):
    """Machine-readable copies of the catalogue, so an AI agent gets everything in one request
    instead of crawling ~1000 HTML pages. Same records in JSON and CSV."""
    site = (config.get("site_url") or "").rstrip("/") + "/"
    recs = [_record(d, site) for d in docs]
    meta = {"name": "msps-data", "description": "Documents du Ministère de la Santé et de la Protection Sociale (Maroc), "
            "avec copie de sauvegarde sur GitHub", "site": site, "repo": REPO["url"], "count": len(recs),
            "fields": EXPORT_FIELDS, "themes": {k: v[0] for k, v in THEMES.items()}}
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    files.append(File.generated(config, "documents.json", content=dump({**meta, "documents": recs})))
    for slug, (label, _) in THEMES.items():  # one file per theme: an AI fetches only what it needs
        part = [r for r in recs if r["theme"] == slug]
        files.append(File.generated(config, f"catalogue/{slug}.json",
                                    content=dump({**meta, "theme": slug, "count": len(part), "documents": part})))
    known = catalogue_keys(_load(config))  # for docs/assets/msps-helper.user.js: is this link already in the wiki?
    files.append(File.generated(config, "adresses.json", content=dump(
        {"site": site, "count": len(recs), "known": known, "skipped": sorted(skipped_keys() - known.keys())})))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=EXPORT_FIELDS, lineterminator="\n")
    w.writeheader(); w.writerows(recs)
    files.append(File.generated(config, "documents.csv", content="\ufeff" + buf.getvalue()))  # BOM: Excel opens UTF-8
    counts = defaultdict(int)
    for d in docs:
        counts[d["theme"]] += 1
    themes = "\n".join(f"- {v[0]}: {counts[k]} documents · [JSON]({site}catalogue/{k}.json) · [page]({site}themes/{k}/)"
                       for k, v in THEMES.items())
    llms = f"""# msps-data

> Wiki of {len(recs)} public documents of Morocco's Ministry of Health (Ministère de la Santé et de la Protection
> Sociale, MSPS) and its bodies (CAPM poison centre, Sehati): guides, protocols, strategies, surveys, statistics,
> legal texts, posters. Mostly French, some Arabic. Each document has its official link and a backup copy on GitHub.

Read the catalogue files instead of crawling the HTML pages. To save tokens, fetch only the theme you need
(list below, one JSON file per theme); documents.json has everything (about 1 MB).

## Catalogue (machine-readable)

- [documents.json]({site}documents.json): all documents, one record each (fields: {", ".join(EXPORT_FIELDS)})
- [documents.csv]({site}documents.csv): the same as CSV (UTF-8)
- `backup_url` = the file itself (raw, on GitHub); `official_url` = the ministry's link (may be dead); `version` = "latest" / "old" when a document has several editions (use the latest)

## By theme (JSON per theme, then the HTML page)

{themes}

## Browse

- [Every document in one table]({site}tous/)
- [By year]({site}annees/)
- [Posters to print]({site}affiches/)
- [Guides2print: the GP's desk set for a primary health centre]({site}guides2print/)

## Optional

- [Source repository]({REPO['url']}): data/documents.yml is the source of truth; CONTEXT.md explains how to update it
- [Useful links: MSPS sites, CHU, faculties and DU/DIU, WHO bases, data]({site}liens-utiles/)
"""
    files.append(File.generated(config, "llms.txt", content=llms))
