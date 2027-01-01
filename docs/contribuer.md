# Ajouter des documents

Tout le wiki est généré depuis **un seul fichier** : [`data/documents.yml`](https://github.com/achma-learning/msps-data/blob/main/data/documents.yml).

!!! abstract "Règle : chaque document a une copie de sauvegarde dans le dépôt"
    Le site du Ministère déplace et supprime des fichiers. Chaque document est donc **archivé dans le dépôt GitHub** (`archive/<thème>/<id>.pdf`), et sa page propose deux boutons :
    **Télécharger la copie GitHub** (notre sauvegarde) et **Version en ligne MSPS** (le lien officiel ; le bouton porte le nom du site : OMS, HCP, SOMIPEV, BO Search…).

## Un document du site officiel

Ajoutez une entrée dans `data/documents.yml` :

```yaml
- id: guide-xyz-2025            # unique, minuscules-tirets → URL de la page
  title: Guide national de …
  year: 2025                    # année de publication (dossier /Documents/AAAA/)
  theme: infectieux             # infectieux | mere-enfant | mnt | urgences | addictologie-sante-mentale | nutrition | statistiques | organisation | pharmacie | toxicologie | reglementation | ressources-humaines
  type: Guide                   # Guide | Protocole | Manuel | Référentiel | Stratégie / Plan | Rapport | Enquête / Étude | Statistiques | Bulletin | Logigramme | Fiche programme | Revue | Affiche / Dépliant | FAQ | Conduite à tenir | textes juridiques : Loi / Dahir, Décret, Arrêté, Décision, Circulaire, Procédure, Texte juridique
  lang: fr                      # fr | ar | fr+ar | en (rempli par scripts/detect_lang.py)
  source: Guides & Manuels
  url: https://www.sante.gov.ma/Documents/2025/…pdf   # sans "auth-" !
  source_page: https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx
```

Puis créez la copie de sauvegarde :

```bash
python3 scripts/archive_files.py            # télécharge tout ce qui n'a pas encore de copie
python3 scripts/add_bookmarks.py --catalogue           # liste les signets possibles (sans modifier : la copie reste l'original)
```

## Trois versions de chaque document

- **L'original**, pour imprimer : le fichier de `archive/`, identique octet pour octet à celui publié par le MSPS, et une deuxième copie sur l'Internet Archive (un élément `msps-maroc-<id>` par document, envoyé chaque jour par **Actions → Internet Archive: originals and Wayback captures**). On ne le modifie jamais.
- **La copie compressée**, pour une sauvegarde sur votre ordinateur : `python3 scripts/make_compact.py --theme <thème>`.
- **La copie interactive**, pour lire à l'écran (et plus tard la recherche par IA) : signets tirés du sommaire, bouton « Accueil » sur chaque page (visible à l'écran, pas à l'impression), texte cherchable (OCR des scans) : `python3 scripts/enhance_pdf.py --catalogue --theme <thème>`.

Les deux copies vont dans `build/` (jamais dans git) et sont publiées dans les [Releases](https://github.com/achma-learning/msps-data/releases/latest) par **Actions → Build the backup and interactive bundles → Run workflow** ; chaque page de document a un bouton vers le zip de son thème.

Le userscript [MSPS helper](recherche-avancee.md#des-outils-pour-le-navigateur) a aussi ses *Releases* (`msps-helper-v…`), publiées automatiquement quand son numéro `@version` augmente. Elles ne prennent jamais la place de la « dernière » *Release*, réservée aux zips.

L'envoi vers l'Internet Archive suit le rythme qu'archive.org accepte : son contrôle anti-spam bloque environ 46 minutes après une rafale d'envois, alors le script cherche lui-même la bonne vitesse (il accélère un peu après chaque envoi réussi, ralentit de moitié après un refus). Deux passages par jour : un nouveau document y arrive en moins d'un jour, sans rien faire. Pour vérifier les scripts d'archivage après une modification : `python3 -m unittest discover -s tests`.

## Toute une page du site (en masse)

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl   # n'ajoute que les nouvelles URL, ne touche pas aux entrées existantes
python3 scripts/archive_files.py
```

Vérifiez ensuite les `theme` / `type` devinés automatiquement.

## Des PDF que vous avez (clé USB, WhatsApp, zip…)

Écrivez un petit manifeste (`manifest.yml`) puis :

```bash
python3 scripts/import_local.py manifest.yml --root /chemin/du/dossier
```

```yaml
- src: sous-dossier/fichier.pdf          # même document qu'une entrée officielle existante
  attach_to: guide-des-evictions-scolaires
- src: Guide machin.pdf                   # nouveau document
  id: guide-machin-2024
  title: Guide machin
  year: 2024
  theme: mnt
  type: Guide
  publisher: MSPS                         # ou CAPM (MSPS), MSPS (Sehati), ANAM… — documents MSPS uniquement
- skip: doublon.pdf
  reason: doublon exact
```

Jamais de PDF à la racine du dépôt : tout va dans `archive/<thème>/`.

## Revérifier les sites sources (chaque semaine, automatique)

Chaque lundi, une vérification automatique lit ces sites et tient à jour une *issue* GitHub, « Nouveaux documents du Ministère à ajouter au wiki », avec les liens absents du wiki. Le propriétaire ouvre chaque document et coche ceux à garder ; au passage suivant, le robot les télécharge, les vérifie et les ajoute. Rien n'entre dans le wiki sans cette coche. Le premier lundi du mois, il lit aussi toute la bibliothèque de fichiers de sante.gov.ma. Pour la lancer tout de suite : [Actions → New documents](https://github.com/achma-learning/msps-data/actions/workflows/new-documents.yml) → *Run workflow*. En naviguant, [MSPS helper](recherche-avancee.md#des-outils-pour-le-navigateur) fait la même comparaison sous vos yeux.

La liste des sites à surveiller est dans [`relevant-website.txt`](https://github.com/achma-learning/msps-data/blob/main/relevant-website.txt) (sante.gov.ma, Réglementation, CAPM, Sehati, AMMPS…). Chaque ligne garde la date du dernier passage (`last_checked`).

```bash
python3 scripts/crawl_sources.py          # sites non vérifiés depuis plus de 6 mois
python3 scripts/crawl_sources.py --all    # tout revérifier maintenant (ajouter --dry-run pour seulement lister)
python3 scripts/archive_files.py && python3 scripts/snapshot_pages.py && python3 scripts/detect_lang.py
```

Les pages web utiles (alertes du CAPM, articles Sehati) sont aussi gardées : `snapshot_pages.py` en fait une copie PDF.

## La recherche du site

La barre de recherche lit les titres, les notes et les tags, pas encore le texte des PDF : un titre clair et une note avec les mots utiles rendent un document trouvable. Une ancienne version (`superseded_by`) porte « (ancienne version) » et passe après la version actuelle, sans rien faire de plus.

## Les mots de recherche

Tous les scripts de recherche lisent la même liste de mots, en français et en arabe : `data/search-words.yml`. `python3 scripts/search_words.py professionnels` affiche les mots d'un thème et des liens de recherche prêts ; `--check` mesure la part des titres du wiki que ces mots trouvent. Un mot utile manque ? Ajoutez-le dans ce fichier. Le mode d'emploi pour tous est sur [Chercher sur le web](recherche-avancee.md#quels-mots-chercher).

## Récupérer des fichiers supprimés (Internet Archive)

```bash
python3 scripts/wayback_harvest.py                                   # liste → data/wayback_candidates.jsonl
python3 scripts/wayback_harvest.py --import data/wayback_candidates.jsonl --verdict keep
python3 scripts/archive_files.py --retry-failed                      # lien officiel mort → copie Wayback
```

Nécessite l'accès à web.archive.org (bloqué depuis l'environnement cloud de Claude). La liste complète d'un site demande `limit=100000` dans la requête CDX (avec 5000, la liste de sante.gov.ma est coupée sans avertissement).

Depuis le 25 décembre 2026, c'est la session Claude de l'ordinateur du propriétaire qui télécharge les copies Wayback (adresse brute `https://web.archive.org/web/<date>id_/<adresse d'origine>`) et les remet dans une pull request : un dossier `inbox/<date>-pc/` avec les fichiers, un `manifest.json` (taille et sha256 de chaque fichier) et un `README.md`. Chaque fichier est vérifié (sha256, titre et année lus dans le document) avant d'entrer dans le catalogue ; la branche `inbox/` n'est jamais fusionnée. La liste [`wayback-wanted.tsv`](https://github.com/achma-learning/msps-data/blob/main/wayback-wanted.tsv) (297 fichiers, priorité A pour le médecin généraliste, puis B et C) a été récupérée le 26 décembre 2026 (PR #43) : 236 documents ajoutés, 2 introuvables, 1 endommagé (le *Plan d'action 2005-2007*, dont la seule capture s'arrête à 196 Mo sur 233). Une entrée dont la copie vient de la Wayback Machine porte `from_wayback: <adresse de la capture>`.

## Fiches de la Carte Sanitaire (chaque année)

Les fiches techniques (nationale, 12 régions, 82 provinces) viennent du service web `/ws/ws_fiches.ashx` appelé par la page « Fiches signalétiques » (`cartesanitaire.sante.gov.ma/dashboard/pages2/agregat_2025.html`). Il ne répond qu'à cette page et depuis le Maroc : la session de l'ordinateur du propriétaire enregistre les 95 réponses (un JSON) et le PDF national ; le wiki refait les autres PDF à partir des données, avec le plan et les totaux du site, et un bandeau le signale.

## Données de santé de data.gov.ma (chaque année)

Le portail publie aussi les chiffres de santé d'autres organismes (ACAPS, CNOPS, CNSS, HCP…). Enregistrez les listes de son API (`https://data.gov.ma/data/api/3/action/package_search?rows=100&start=0`, puis 100, 200…), puis lancez `python3 scripts/datagov_search.py list-*.json` : le script cherche des mots français et arabes et indique, pour chaque fichier, s'il est déjà dans le wiki, écarté ou nouveau. Ouvrez chaque fichier avant de l'ajouter : certains sont rangés dans le mauvais jeu de données. `publisher` prend le nom de l'organisme. Les concours et les postes ne vont pas dans ce wiki.

## Circulaires et publications de la DRH

Le site de la Direction des ressources humaines (`drh.sante.gov.ma`) ne répond que depuis le Maroc : la session Claude de l'ordinateur du propriétaire télécharge ses fichiers et les remet dans une pull request « inbox » (jamais fusionnée), comme pour la Wayback Machine. Une entrée de type `Circulaire` dont l'adresse (ou une copie dans `mirrors`) est sur ce site reçoit d'elle-même le tag **drh-circulaires** et une ligne « Ressources humaines » vers la liste officielle : aucun champ à remplir. Les appels annuels (mission sanitaire du Hajj, décorations royales) se suivent avec `superseded_by`. On ne garde ni les résultats de concours ni les listes nominatives, ni les nominations ou délégations de signature. Les circulaires et formulaires d'examens professionnels et de concours (pages EAP, concours, mutations) ne vont pas dans ce wiki : le propriétaire les garde dans un dépôt à part, [drh.sante---userscript](https://github.com/achma-learning/drh.sante---userscript).

Seuls les documents du MSPS (et de ses structures : CAPM, Sehati, DRH…) sont gardés, y compris les affiches, images et pages web. Les textes juridiques reçoivent le tag **Texte juridique**.

Un document **conçu pour être imprimé** (affiche, dépliant, fiche d'une page, logigramme) reçoit `affiche: true` : tag **Affiche**, icône d'imprimante dans les listes et page [Affiches à imprimer](affiches.md). Les types « Affiche / Dépliant » et « Logigramme » le reçoivent automatiquement.

Un guide **de référence pour le médecin généraliste en centre de santé** (ESSP) reçoit `guides2print: true` : tag **Guides2print**, icône de stéthoscope dans les listes et page [Guides2print](guides2print.md), avec le nombre de pages pour prévoir l'impression (remplissez `pages`). Critères : document utilisé en consultation, en dépistage, en vaccination, pour orienter le patient (filières de soins, niveau 1), déclarer (maladies à déclaration obligatoire, décès, intoxications) ou prescrire (liste des médicaments essentiels). Pas pour : guides hospitaliers ou de spécialiste, stratégies, rapports, textes administratifs, affiches grand public. Seule la **dernière version** le porte : quand une nouvelle édition arrive, déplacez le tag vers elle (le build échoue sinon).

## Nouvelle version d'un document, doublons

- **Nouvelle édition** : ajoutez-la comme une nouvelle entrée, puis mettez `superseded_by: <id de la nouvelle>` sur l'ancienne. L'ancienne reste archivée, marquée *Ancienne version* avec un lien vers la dernière ; la plus récente est marquée *Dernière version*.
- **Doublon** (même fichier deux fois) : gardez une entrée, mettez l'autre lien dans `mirrors`, supprimez l'autre fichier et remplacez l'autre entrée par `duplicate_of: <id gardé>` — sa page redirige vers celle gardée.
