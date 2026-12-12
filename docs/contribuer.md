# Ajouter des documents

Tout le wiki est généré depuis **un seul fichier** : [`data/documents.yml`](https://github.com/achma-learning/msps-data/blob/main/data/documents.yml).

## Un document du site officiel

Ajoutez une entrée dans `data/documents.yml` :

```yaml
- id: guide-xyz-2025            # unique, minuscules-tirets → URL de la page
  title: Guide national de …
  year: 2025                    # année de publication (dossier /Documents/AAAA/)
  theme: infectieux             # infectieux | mere-enfant | mnt | urgences | addictologie-sante-mentale | nutrition | statistiques | organisation | ressources-humaines
  type: Guide                   # Guide | Protocole | Manuel | Référentiel | Stratégie / Plan | Rapport | Enquête / Étude | Statistiques | Bulletin | Logigramme
  source: Guides & Manuels
  url: https://www.sante.gov.ma/Documents/2025/…pdf   # sans "auth-" !
  source_page: https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx
```

## Toute une page du site (en masse)

```bash
curl -sL "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" -o page.html
python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url "https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx" > links.jsonl
python3 scripts/make_catalogue.py links.jsonl   # n'ajoute que les nouvelles URL, ne touche pas aux entrées existantes
```

Vérifiez ensuite les `theme` / `type` devinés automatiquement.

## Un PDF que vous avez (fichier local)

1. Placez-le dans `docs/files/<theme>/<nom-court>.pdf` (jamais à la racine du dépôt).
2. Ajoutez l'entrée avec `file: files/<theme>/<nom-court>.pdf` et `url: null`.
3. S'il n'a pas de signets, ajoutez-en (voir TRAJECTORY.md).
