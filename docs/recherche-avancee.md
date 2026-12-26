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

## Des outils pour le navigateur

### MSPS helper : ce lien est-il déjà dans le wiki ?

Sur les sites du Ministère, et dans les résultats de Google, ce script ajoute une étiquette à côté de chaque document :

| Étiquette | Sens |
|---|---|
| **nouveau** | absent du wiki : à signaler |
| **wiki** | déjà catalogué ; un clic ouvre sa page |
| **écarté** | déjà vu et laissé de côté (appel d'offres, revue de presse, copie…) |

Un petit panneau compte les nouveaux documents et **copie leurs liens** en un clic, prêts à coller dans une [demande d'ajout](contribuer.md). Le script répare aussi les liens `auth-`. Il ne contacte que ce wiki, pour lire la [liste des adresses connues](adresses.json) ; il n'envoie rien sur les pages que vous visitez.

1. Installer l'extension [Tampermonkey](https://www.tampermonkey.net/) (Chrome, Edge, Firefox). Dans Chrome, ouvrir ensuite les détails de l'extension et activer **Autoriser les scripts utilisateur**.
2. Ouvrir [**msps-helper.user.js**](assets/msps-helper.user.js), puis cliquer sur *Installer*.
3. Visiter la page [Guides & Manuels](https://www.sante.gov.ma/Publications/Guides-Manuels/Pages/default.aspx) du Ministère : les étiquettes apparaissent.

### D'autres outils utiles

| Outil | Pour quoi faire |
|---|---|
| *Get links* ([bookmarklets](https://achma-learning.github.io/bookmarklet/)) | lister tous les liens d'une page, sur n'importe quel site |
| [Google Privacy & YouTube Suite](https://greasyfork.org/fr/scripts/568928) et [SearchAIO](https://greasyfork.org/fr/scripts/568031) | le premier remet l'adresse réelle dans les liens que Google masque, ce qui aide MSPS helper à les reconnaître ; le second cherche le texte sélectionné dans plusieurs moteurs, médicaux compris |
| [Pagetual](https://greasyfork.org/fr/scripts/438684) | charger les pages suivantes à la suite ; à activer seulement sur les sites où vous en avez besoin |

### Trois réflexes qui font trouver plus

1. **Regarder derrière la page.** La page *Guides & Manuels* ne montre qu'une partie de sa bibliothèque : le 26/12/2026, 32 de ses 73 documents. Les autres se trouvent avec `site:` dans Google, ou par l'API du site.
2. **Comparer, pas seulement collecter.** Une liste de 94 fichiers ne dit rien ; savoir que 92 sont déjà là et que 2 sont nouveaux dit tout.
3. **Dater chaque vérification.** « Site entièrement lu » n'est vrai qu'un jour donné : lu le 24 décembre 2026, le site du Ministère a reçu trois documents le 25.

## Chercher un texte au Bulletin officiel (BO Search)

[**Bulletin Officiel Search**](https://bo.ai.mmsp.gov.ma/) est le moteur de recherche officiel du Bulletin officiel, ouvert par le ministère de l'IA et de la Transition numérique ([AI Marketplace](https://ai.mmsp.gov.ma/)). Il retrouve une loi, un décret ou un arrêté sans connaître sa référence.

- Il indexe **l'édition arabe** du BO, page par page. Le 24/12/2026, cela faisait 7 742 numéros et 392 211 pages, jusqu'au BO n° 7503 du 27 avril 2026 au moins.
- **Cherchez en arabe** (`وزير الصحة`, `هيئة الأطباء`). Un mot français ne trouve que les passages en français de l'édition arabe, par exemple les intitulés de diplômes.
- Chaque résultat est **une page d'un numéro** : `BO_7503_Ar.pdf`, sa date, son numéro de page. Le bouton PDF ouvre le numéro entier ; le lien n'est valable que 30 minutes. Pour citer ou retrouver le texte, **notez le numéro du BO, sa date et la page**.

### Les opérateurs, dans l'adresse

Toute recherche est une adresse que l'on peut écrire, garder et partager :

| Dans l'adresse | Effet | Exemple |
|---|---|---|
| `q=terme` | un terme ; répéter `q=` pour en mettre plusieurs (**12 au plus**, 256 caractères chacun) | `?q=medecin&q=sante` |
| plusieurs `q=` | **OU** : les pages qui contiennent au moins un terme (réunion, A ∪ B) | `medecin` 544 pages, `sante` 1 965, les deux réunis **2 447** |
| terme de 1 ou 2 mots | **expression exacte** ; accents et hamza ignorés (`médecin` = `medecin`, `الاطباء` = `الأطباء`) | `q=شهادة+الوفاة` : 49 pages |
| terme de 3 mots ou plus | recherche **par le sens** (moteur sémantique) : résultats moins sûrs | `certificat de deces` : 11 pages, hors sujet |
| `filters={"text":["mot"]}` | **ET** : mots obligatoires, tous présents (intersection, A ∩ B) | `medecin` + obligatoire `sante` : **55** pages |
| `filters={"date":{"mode":"custom","from":"2000-01-01","to":"2002-02-02"}}` | période libre (AAAA-MM-JJ) | `medecin` de 2000 à 2002 : 2 pages |
| `filters={"date":{"preset":"last12Months"}}` | période toute faite : `last12Months`, `last5Years`, `allDates` | |
| `filters={"source":["BO_7503_Ar.pdf"]}` | un ou plusieurs numéros du BO ; **sans `q=`, toutes leurs pages** (voir ci-dessous) | BO n° 1 : 7 pages |
| `sort=recent` | du plus récent au plus ancien (sans lui : par pertinence) | |
| `page=2` | page suivante (20 résultats par page) | |
| `searched=1` | lance la recherche à l'ouverture du lien | |

Les filtres se combinent dans un même objet : `filters={"date":{…},"text":[…]}`. Le site l'écrit encodé dans l'adresse (`%7B%22date%22…`), mais la barre d'adresse du navigateur accepte aussi la forme lisible. `python3 scripts/bo_search.py url …` fabrique le lien.

### Feuilleter un numéro du BO

Sans aucun `q=`, le filtre `source` affiche **toutes les pages** des numéros choisis, dans l'ordre. On lit ainsi un numéro page par page, sans connaître un seul mot du texte. L'index va du `BO_1_Ar.pdf`, daté du 1<sup>er</sup> février 1913, au `BO_7503_Ar.pdf` (27 avril 2026). Le nom du fichier suit le numéro : `BO_<numéro>_Ar.pdf` ; un numéro bis s'écrit `BO_7002-bis_Ar.pdf`.

| Pour lire | Lien | Pages |
|---|---|---|
| Le BO n° 1 | [`source` = `BO_1_Ar.pdf`](https://bo.ai.mmsp.gov.ma/?filters=%7B%22date%22%3A%7B%22preset%22%3A%22allDates%22%7D%2C%22source%22%3A%5B%22BO_1_Ar.pdf%22%5D%7D&searched=1) | 7 |
| Trois numéros à la suite (1000, 1004, 1006) | [`source` = 3 fichiers](https://bo.ai.mmsp.gov.ma/?filters=%7B%22date%22%3A%7B%22preset%22%3A%22allDates%22%7D%2C%22text%22%3A%5B%5D%2C%22source%22%3A%5B%22BO_1000_Ar.pdf%22%2C%22BO_1004_Ar.pdf%22%2C%22BO_1006_Ar.pdf%22%5D%7D&searched=1) | 146 |
| Le dahir de 1959 sur les maladies mentales | [BO n° 2429 (15 mai 1959)](https://bo.ai.mmsp.gov.ma/?filters=%7B%22source%22%3A%5B%22BO_2429_Ar.pdf%22%5D%7D&searched=1) | 84 |
| La loi 09-08 sur les données personnelles | [BO n° 5711 (23 février 2009)](https://bo.ai.mmsp.gov.ma/?filters=%7B%22source%22%3A%5B%22BO_5711_Ar.pdf%22%5D%7D&searched=1) | 61 |

On peut aussi combiner : `source` plus un mot obligatoire (`text`) donne les seules pages de ce numéro qui contiennent ce mot.

!!! tip "Réunion et intersection"
    Plusieurs `q=` **élargissent** la recherche (OU) ; les mots obligatoires la **resserrent** (ET). La méthode : lister dans `q=` les synonymes d'une même idée (`التلقيح الإجباري`, `التلقيح الإلزامي`), puis imposer le contexte avec un mot obligatoire (`الصحة`) et une période. Le tri `sort=recent` fait remonter le texte en vigueur le plus récent.

### Recherches prêtes pour le médecin généraliste

Nombres de pages relevés le 24/12/2026 :

| Pour trouver | Recherche | Pages |
|---|---|---|
| Les derniers textes du ministère de la Santé | [`وزير الصحة`, du plus récent](https://bo.ai.mmsp.gov.ma/?q=%D9%88%D8%B2%D9%8A%D8%B1+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9&sort=recent&searched=1) | 6 722 |
| L'Ordre des médecins (هيئة الأطباء) | [`هيئة الأطباء`, du plus récent](https://bo.ai.mmsp.gov.ma/?q=%D9%87%D9%8A%D8%A6%D8%A9+%D8%A7%D9%84%D8%A3%D8%B7%D8%A8%D8%A7%D8%A1&sort=recent&searched=1) | 139 |
| L'exercice de la médecine | [`مزاولة مهنة` + obligatoire `الطب`](https://bo.ai.mmsp.gov.ma/?q=%D9%85%D8%B2%D8%A7%D9%88%D9%84%D8%A9+%D9%85%D9%87%D9%86%D8%A9&filters=%7B%22text%22%3A%5B%22%D8%A7%D9%84%D8%B7%D8%A8%22%5D%7D&searched=1) | 72 |
| Le certificat de décès | [`شهادة الوفاة`, du plus récent](https://bo.ai.mmsp.gov.ma/?q=%D8%B4%D9%87%D8%A7%D8%AF%D8%A9+%D8%A7%D9%84%D9%88%D9%81%D8%A7%D8%A9&sort=recent&searched=1) | 49 |
| Les maladies à déclaration obligatoire | [`الأمراض المعدية` OU `التصريح الإجباري`, + obligatoire `الصحة`, du plus récent](https://bo.ai.mmsp.gov.ma/?q=%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+%D8%A7%D9%84%D9%85%D8%B9%D8%AF%D9%8A%D8%A9&q=%D8%A7%D9%84%D8%AA%D8%B5%D8%B1%D9%8A%D8%AD+%D8%A7%D9%84%D8%A5%D8%AC%D8%A8%D8%A7%D8%B1%D9%8A&filters=%7B%22text%22%3A%5B%22%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22%5D%7D&sort=recent&searched=1) | 82 |
| Le dahir de 1959 sur les maladies mentales (n° 1-58-295) | [`الأمراض العقلية`, année 1959](https://bo.ai.mmsp.gov.ma/?q=%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+%D8%A7%D9%84%D8%B9%D9%82%D9%84%D9%8A%D8%A9&filters=%7B%22date%22%3A%7B%22mode%22%3A%22custom%22%2C%22from%22%3A%221959-01-01%22%2C%22to%22%3A%221959-12-31%22%7D%7D&searched=1) | 8 (BO n° 2429 du 15 mai 1959) |
| La loi 09-08 sur les données personnelles (secret, dossier médical) | [`المعطيات الشخصية`, année 2009](https://bo.ai.mmsp.gov.ma/?q=%D8%A7%D9%84%D9%85%D8%B9%D8%B7%D9%8A%D8%A7%D8%AA+%D8%A7%D9%84%D8%B4%D8%AE%D8%B5%D9%8A%D8%A9&filters=%7B%22date%22%3A%7B%22mode%22%3A%22custom%22%2C%22from%22%3A%222009-01-01%22%2C%22to%22%3A%222009-12-31%22%7D%7D&searched=1) | 6 (BO n° 5711 du 23 février 2009) |

!!! warning "Une piste, pas une référence"
    Le moteur trouve la page ; le texte qui fait foi est le numéro du BO lui-même. Ouvrez le PDF, vérifiez le numéro du texte et sa date, puis cherchez s'il a été modifié depuis (même recherche, `sort=recent`). Le BO est aussi sur le [site du SGG](https://www.sgg.gov.ma/BulletinOfficiel.aspx), en français et en arabe.

