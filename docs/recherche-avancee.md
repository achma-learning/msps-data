# Chercher d'autres documents sur le web

Le site du Ministère n'indexe pas tout dans ses rubriques. Google (ou DuckDuckGo / Bing) trouve beaucoup de PDF « orphelins » avec les **opérateurs de recherche** :

```text
guide site:sante.gov.ma/Documents/ filetype:pdf
```

Modèle général — remplacez `*` par un mot-clé :

```text
* site:sante.gov.ma/ filetype:pdf
```

| Mot-clé utile | Exemple |
|---|---|
| `guide` | `guide site:sante.gov.ma/ filetype:pdf` |
| `CAT` (conduite à tenir) | `CAT site:sante.gov.ma/ filetype:pdf` |
| `PEC` / `prise en charge` | `"prise en charge" site:sante.gov.ma/ filetype:pdf` |
| `référentiel` | `référentiel site:sante.gov.ma/ filetype:pdf` |
| `protocole` | `protocole site:sante.gov.ma/ filetype:pdf` |
| `professionnels de santé` | `"à l'usage des professionnels de santé" site:sante.gov.ma/ filetype:pdf` |
| par année | `guide site:sante.gov.ma/Documents/2025/ filetype:pdf` |

Les autres sites du Ministère se cherchent de la même façon ; `OR` (en majuscules) réunit deux types de fichiers :

| Site | Requête |
|---|---|
| Santé des jeunes (santé scolaire, Espaces Santé Jeunes) | `filetype:pdf OR filetype:docx site:santejeunes.ma/` |
| Institut national d'hygiène | `site:inh.ma filetype:pdf` |
| Centre Antipoison (CAPM) | `site:capm-sante.ma filetype:pdf` |
| صحتي Sehati | `site:sehati.gov.ma filetype:pdf` |
| Tableaux Excel du Ministère | `site:sante.gov.ma filetype:xlsx OR filetype:xls` |

Astuces :

- Les guillemets `"…"` forcent l'expression exacte.
- *Outils → Date* (moins d'un an, d'un mois) montre ce qu'un site a ajouté récemment.
- La liste complète des opérateurs : [Affiner les recherches Google](https://support.google.com/websearch/answer/2466433?hl=fr).
- `site:sante.gov.ma/Documents/2026/` limite aux dépôts d'une année (le dossier = année de publication).
- Un résultat en `auth-www.sante.gov.ma` → remplacez par `www.sante.gov.ma`.
- Trouvé un document absent du wiki ? Voir [Contribuer](contribuer.md).

