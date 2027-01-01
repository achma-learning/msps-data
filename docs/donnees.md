# :material-database-export: Données ouvertes (pour tableurs et IA)

Tout le catalogue existe aussi en **un seul fichier**, mis à jour à chaque publication du site. Pratique pour un tableur, un script, ou un assistant IA : une seule requête au lieu de parcourir des centaines de pages.

| Fichier | Pour quoi faire |
|---|---|
| [`documents.json`](documents.json) | Programmes, scripts, assistants IA. Un enregistrement par document. |
| `catalogue/<thème>.json` | Les mêmes enregistrements, un fichier par thème (ex. [`catalogue/pharmacie.json`](catalogue/pharmacie.json)) : plus léger, idéal pour un assistant IA. |
| [`documents.csv`](documents.csv) | Excel, LibreOffice, Google Sheets (UTF-8, séparateur virgule). |
| [`adresses.json`](adresses.json) | Savoir si un lien est déjà connu : adresse simplifiée → identifiant du document, plus les fichiers écartés. Utilisé par [MSPS helper](recherche-avancee.md#des-outils-pour-le-navigateur). |
| [`llms.txt`](llms.txt) | Guide d'entrée court pour les outils d'IA (format [llmstxt.org](https://llmstxt.org/)). |

## Champs

| Champ | Contenu |
|---|---|
| `id` | Identifiant ; la page du document est `documents/<id>/` |
| `title`, `year`, `type`, `lang` | Titre, année de publication, type, langue (`fr`, `ar`, `fr+ar`, `en`) |
| `theme`, `theme_label` | Thème (code et libellé) |
| `publisher` | Éditeur : `MSPS` par défaut, sinon CAPM, Sehati, HCP… |
| `legal`, `affiche`, `guides2print` | Texte juridique ; document conçu pour être imprimé ; guide de référence du médecin généraliste en centre de santé |
| `version`, `latest_version` | `latest` ou `old` quand il existe plusieurs éditions ; pour une ancienne, l'`id` de la dernière |
| `official_url` | Lien officiel (peut être mort) |
| `backup_url` | **Le fichier lui-même**, copie de sauvegarde sur GitHub |
| `ia_url`, `ia_original` | Deuxième copie, sur l'Internet Archive (un élément archive.org par document) ; `true` si c'est le fichier original |
| `wayback_url` | Capture de l'adresse officielle par la Wayback Machine (preuve de publication) |
| `compact_url`, `interactive_url` | Zip du thème contenant la copie compressée (sauvegarde locale) et la copie interactive (signets, bouton « Accueil », OCR ; PDF seulement), dans la dernière [version publiée](https://github.com/achma-learning/msps-data/releases/latest) ; vides quand le document n'est pas encore dans les derniers zips |
| `page_url` | Page du document sur ce site |
| `source`, `source_page` | Rubrique et page d'où vient le document |
| `pages`, `size`, `sha256` | Nombre de pages, taille en octets, empreinte du fichier sauvegardé |
| `snapshot`, `from_wayback` | Copie PDF d'une page web ; copie récupérée sur l'Internet Archive |
| `note` | Remarque |

La source de vérité reste [`data/documents.yml`](https://github.com/achma-learning/msps-data/blob/main/data/documents.yml) dans le dépôt : ces fichiers en sont générés automatiquement.
