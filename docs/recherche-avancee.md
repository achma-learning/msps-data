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

## Quels mots chercher ?

« Santé » ne suffit pas : ce mot n'est que dans un titre sur quatre de ce wiki. Cherchez une **famille de mots**, en français **et** en arabe. Chaque lien lance la recherche Google sur sante.gov.ma :

| Famille | En français | En arabe |
|---|---|---|
| La santé en général | [santé, santé publique, ministère de la santé, santé et protection sociale](https://www.google.com/search?q=%28sant%C3%A9+OR+%22sant%C3%A9+publique%22+OR+%22minist%C3%A8re+de+la+sant%C3%A9%22+OR+%22sant%C3%A9+et+protection+sociale%22%29+site%3Asante.gov.ma) | [الصحة، وزارة الصحة، وزير الصحة، الصحة العمومية](https://www.google.com/search?q=%28%D8%A7%D9%84%D8%B5%D8%AD%D8%A9+OR+%22%D9%88%D8%B2%D8%A7%D8%B1%D8%A9+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22+OR+%22%D9%88%D8%B2%D9%8A%D8%B1+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22+OR+%22%D8%A7%D9%84%D8%B5%D8%AD%D8%A9+%D8%A7%D9%84%D8%B9%D9%85%D9%88%D9%85%D9%8A%D8%A9%22%29+site%3Asante.gov.ma) |
| Le mot « sanitaire » | [sanitaire, carte sanitaire, offre de soins, système de santé, formation sanitaire](https://www.google.com/search?q=%28sanitaire+OR+%22carte+sanitaire%22+OR+%22offre+de+soins%22+OR+%22syst%C3%A8me+de+sant%C3%A9%22+OR+%22formation+sanitaire%22%29+site%3Asante.gov.ma) | [صحي، صحية، الخريطة الصحية، عرض العلاجات، المنظومة الصحية](https://www.google.com/search?q=%28%D8%B5%D8%AD%D9%8A+OR+%D8%B5%D8%AD%D9%8A%D8%A9+OR+%22%D8%A7%D9%84%D8%AE%D8%B1%D9%8A%D8%B7%D8%A9+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%22%D8%B9%D8%B1%D8%B6+%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC%D8%A7%D8%AA%22+OR+%22%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%88%D9%85%D8%A9+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22%29+site%3Asante.gov.ma) |
| Les soins | [médical, médecine, soins, prise en charge, conduite à tenir](https://www.google.com/search?q=%28m%C3%A9dical+OR+m%C3%A9decine+OR+soins+OR+%22prise+en+charge%22+OR+%22conduite+%C3%A0+tenir%22%29+site%3Asante.gov.ma) | [طبي، طبية، الطب، العلاج، التكفل](https://www.google.com/search?q=%28%D8%B7%D8%A8%D9%8A+OR+%D8%B7%D8%A8%D9%8A%D8%A9+OR+%D8%A7%D9%84%D8%B7%D8%A8+OR+%D8%A7%D9%84%D8%B9%D9%84%D8%A7%D8%AC+OR+%D8%A7%D9%84%D8%AA%D9%83%D9%81%D9%84%29+site%3Asante.gov.ma) |
| Les professionnels de santé | [professionnels de santé, professionnels de la santé, personnel de santé, professions de santé, personnel soignant](https://www.google.com/search?q=%28%22professionnels+de+sant%C3%A9%22+OR+%22professionnels+de+la+sant%C3%A9%22+OR+%22personnel+de+sant%C3%A9%22+OR+%22professions+de+sant%C3%A9%22+OR+%22personnel+soignant%22%29+site%3Asante.gov.ma) | [مهنيي الصحة، مهنيو الصحة، المهن الصحية، الأطر الصحية، موظفي الصحة](https://www.google.com/search?q=%28%22%D9%85%D9%87%D9%86%D9%8A%D9%8A+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22+OR+%22%D9%85%D9%87%D9%86%D9%8A%D9%88+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22+OR+%22%D8%A7%D9%84%D9%85%D9%87%D9%86+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%22%D8%A7%D9%84%D8%A3%D8%B7%D8%B1+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%22%D9%85%D9%88%D8%B8%D9%81%D9%8A+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22%29+site%3Asante.gov.ma) |
| Les métiers | [médecin, médecin généraliste, infirmier, sage-femme, pharmacien, chirurgien-dentiste](https://www.google.com/search?q=%28m%C3%A9decin+OR+%22m%C3%A9decin+g%C3%A9n%C3%A9raliste%22+OR+infirmier+OR+sage-femme+OR+pharmacien+OR+chirurgien-dentiste%29+site%3Asante.gov.ma) | [طبيب، أطباء، طبيب عام، ممرض، ممرضين، قابلات](https://www.google.com/search?q=%28%D8%B7%D8%A8%D9%8A%D8%A8+OR+%D8%A3%D8%B7%D8%A8%D8%A7%D8%A1+OR+%22%D8%B7%D8%A8%D9%8A%D8%A8+%D8%B9%D8%A7%D9%85%22+OR+%D9%85%D9%85%D8%B1%D8%B6+OR+%D9%85%D9%85%D8%B1%D8%B6%D9%8A%D9%86+OR+%D9%82%D8%A7%D8%A8%D9%84%D8%A7%D8%AA%29+site%3Asante.gov.ma) |
| Les structures | [centre de santé, établissements de soins de santé primaires, ESSP, hôpital, centre hospitalier, CHU](https://www.google.com/search?q=%28%22centre+de+sant%C3%A9%22+OR+%22%C3%A9tablissements+de+soins+de+sant%C3%A9+primaires%22+OR+ESSP+OR+h%C3%B4pital+OR+%22centre+hospitalier%22+OR+CHU%29+site%3Asante.gov.ma) | [المراكز الصحية، مركز صحي، المستشفيات، مستشفى، مستوصف، المصحات](https://www.google.com/search?q=%28%22%D8%A7%D9%84%D9%85%D8%B1%D8%A7%D9%83%D8%B2+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%22%D9%85%D8%B1%D9%83%D8%B2+%D8%B5%D8%AD%D9%8A%22+OR+%D8%A7%D9%84%D9%85%D8%B3%D8%AA%D8%B4%D9%81%D9%8A%D8%A7%D8%AA+OR+%D9%85%D8%B3%D8%AA%D8%B4%D9%81%D9%89+OR+%D9%85%D8%B3%D8%AA%D9%88%D8%B5%D9%81+OR+%D8%A7%D9%84%D9%85%D8%B5%D8%AD%D8%A7%D8%AA%29+site%3Asante.gov.ma) |
| Les médicaments | [médicament, produits de santé, pharmacie, dispositifs médicaux, pharmacovigilance](https://www.google.com/search?q=%28m%C3%A9dicament+OR+%22produits+de+sant%C3%A9%22+OR+pharmacie+OR+%22dispositifs+m%C3%A9dicaux%22+OR+pharmacovigilance%29+site%3Asante.gov.ma) | [الأدوية، دواء، المنتجات الصحية، الصيدلة، المستلزمات الطبية](https://www.google.com/search?q=%28%D8%A7%D9%84%D8%A3%D8%AF%D9%88%D9%8A%D8%A9+OR+%D8%AF%D9%88%D8%A7%D8%A1+OR+%22%D8%A7%D9%84%D9%85%D9%86%D8%AA%D8%AC%D8%A7%D8%AA+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%D8%A7%D9%84%D8%B5%D9%8A%D8%AF%D9%84%D8%A9+OR+%22%D8%A7%D9%84%D9%85%D8%B3%D8%AA%D9%84%D8%B2%D9%85%D8%A7%D8%AA+%D8%A7%D9%84%D8%B7%D8%A8%D9%8A%D8%A9%22%29+site%3Asante.gov.ma) |
| L'assurance maladie | [assurance maladie obligatoire, AMO, RAMED, tiers payant, CNOPS](https://www.google.com/search?q=%28%22assurance+maladie+obligatoire%22+OR+AMO+OR+RAMED+OR+%22tiers+payant%22+OR+CNOPS%29+site%3Asante.gov.ma) | [التأمين الإجباري، التغطية الصحية، المساعدة الطبية، التعويض عن المرض، الأمراض المزمنة](https://www.google.com/search?q=%28%22%D8%A7%D9%84%D8%AA%D8%A3%D9%85%D9%8A%D9%86+%D8%A7%D9%84%D8%A5%D8%AC%D8%A8%D8%A7%D8%B1%D9%8A%22+OR+%22%D8%A7%D9%84%D8%AA%D8%BA%D8%B7%D9%8A%D8%A9+%D8%A7%D9%84%D8%B5%D8%AD%D9%8A%D8%A9%22+OR+%22%D8%A7%D9%84%D9%85%D8%B3%D8%A7%D8%B9%D8%AF%D8%A9+%D8%A7%D9%84%D8%B7%D8%A8%D9%8A%D8%A9%22+OR+%22%D8%A7%D9%84%D8%AA%D8%B9%D9%88%D9%8A%D8%B6+%D8%B9%D9%86+%D8%A7%D9%84%D9%85%D8%B1%D8%B6%22+OR+%22%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+%D8%A7%D9%84%D9%85%D8%B2%D9%85%D9%86%D8%A9%22%29+site%3Asante.gov.ma) |
| Les maladies et leur surveillance | [maladie, épidémie, surveillance épidémiologique, maladies transmissibles, maladies non transmissibles](https://www.google.com/search?q=%28maladie+OR+%C3%A9pid%C3%A9mie+OR+%22surveillance+%C3%A9pid%C3%A9miologique%22+OR+%22maladies+transmissibles%22+OR+%22maladies+non+transmissibles%22%29+site%3Asante.gov.ma) | [الأمراض، الأوبئة، الأمراض المعدية، الأمراض السارية، اليقظة الوبائية](https://www.google.com/search?q=%28%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+OR+%D8%A7%D9%84%D8%A3%D9%88%D8%A8%D8%A6%D8%A9+OR+%22%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+%D8%A7%D9%84%D9%85%D8%B9%D8%AF%D9%8A%D8%A9%22+OR+%22%D8%A7%D9%84%D8%A3%D9%85%D8%B1%D8%A7%D8%B6+%D8%A7%D9%84%D8%B3%D8%A7%D8%B1%D9%8A%D8%A9%22+OR+%22%D8%A7%D9%84%D9%8A%D9%82%D8%B8%D8%A9+%D8%A7%D9%84%D9%88%D8%A8%D8%A7%D8%A6%D9%8A%D8%A9%22%29+site%3Asante.gov.ma) |
| Les textes juridiques | [loi, décret, arrêté du ministre de la santé, dahir, exercice de la médecine](https://www.google.com/search?q=%28loi+OR+d%C3%A9cret+OR+%22arr%C3%AAt%C3%A9+du+ministre+de+la+sant%C3%A9%22+OR+dahir+OR+%22exercice+de+la+m%C3%A9decine%22%29+site%3Asante.gov.ma) | [قرار لوزير الصحة، مزاولة الطب، هيئة الأطباء، مرسوم، ظهير شريف](https://www.google.com/search?q=%28%22%D9%82%D8%B1%D8%A7%D8%B1+%D9%84%D9%88%D8%B2%D9%8A%D8%B1+%D8%A7%D9%84%D8%B5%D8%AD%D8%A9%22+OR+%22%D9%85%D8%B2%D8%A7%D9%88%D9%84%D8%A9+%D8%A7%D9%84%D8%B7%D8%A8%22+OR+%22%D9%87%D9%8A%D8%A6%D8%A9+%D8%A7%D9%84%D8%A3%D8%B7%D8%A8%D8%A7%D8%A1%22+OR+%D9%85%D8%B1%D8%B3%D9%88%D9%85+OR+%22%D8%B8%D9%87%D9%8A%D8%B1+%D8%B4%D8%B1%D9%8A%D9%81%22%29+site%3Asante.gov.ma) |

Pour aller plus loin :

- **Croisez deux familles** : un sujet et un type de document (`tuberculose guide`, `infirmiers décret`, `مهنيو الصحة مرسوم`).
- **Cherchez aussi en arabe** : on y trouve d'autres fichiers, surtout des lois et des arrêtés.
- **Rien sur votre sujet ? Cherchez le sujet plus large** : l'anémie est dans le programme national de nutrition, la coqueluche dans la vaccination, la BPCO avec l'asthme et le tabac.
- **Hors des sites marocains, ajoutez « Maroc » ou « المغرب »**, sinon la France et la Belgique répondent à la place.
- **Méfiez-vous des mots à double sens** : « sanitaire » désigne aussi la plomberie, « croissance » l'économie. Ajoutez « santé ».

La liste complète, avec 58 sujets du médecin généraliste, est dans [`data/search-words.yml`](https://github.com/achma-learning/msps-data/blob/main/data/search-words.yml).

## Des outils pour le navigateur

### MSPS helper : ce lien est-il déjà dans le wiki ?

Sur les sites du Ministère, et dans les résultats de Google, ce script ajoute une étiquette à côté de chaque document, avec une couleur et un mot :

| Étiquette | Couleur | Sens |
|---|---|---|
| **nouveau** | rouge | pas encore trouvé : à signaler |
| **en attente** | jaune | déjà trouvé par le robot du lundi, attend l'accord du propriétaire ; un clic ouvre la liste |
| **wiki** | vert | déjà catalogué ; un clic ouvre sa page |
| **archive DRH** | violet | document des RH, déjà dans l'archive privée du propriétaire |
| **DRH ?** | blanc, bord violet | document des RH, mais la liste de l'archive n'est pas chargée |
| **lien mort** | blanc, bord gris | document des RH dont le lien est cassé sur le site : rien à enregistrer |
| **écarté** | gris | déjà vu et laissé de côté (appel d'offres, revue de presse, copie…) |

Un petit panneau, en bas à gauche, compte les documents de chaque couleur et **copie leurs liens** en un clic, prêts à coller dans une [demande d'ajout](contribuer.md). Le bouton « – » le réduit à une petite icône *wiki*, avec le nombre de nouveaux documents ; un clic le rouvre, et votre choix est gardé d'une page à l'autre. Le bouton 🔁 relit toutes les listes (et, sur le site des RH, cherche aussi du nouveau dans toutes ses pages). La version installée est écrite en bas du panneau. Le bouton 🔼 ouvre la dernière version du script dans l'extension : confirmer, puis recharger la page. Le script répare aussi les liens `auth-`. Il lit la [liste des adresses connues](adresses.json) de ce wiki et, sur GitHub, la liste publique des documents en attente ; il n'envoie rien sur les pages que vous visitez.

??? note "La liste DRH (propriétaire seulement)"
    L'archive DRH est privée, donc sa liste n'est publiée nulle part. Sur drh.sante.gov.ma, cliquer sur *Connecter GitHub* dans le panneau : le script demande la liste à GitHub avec la connexion déjà ouverte dans ce navigateur. Aucun mot de passe ni jeton n'est demandé ou gardé, et un autre visiteur ne reçoit rien. Ensuite les listes se relisent seules, une fois par jour. Il lit aussi la liste de `msps-waiting-room`, pour ouvrir la copie gardée d'un document en attente.

    Le bouton *Chercher sur tout le site* lit alors les listes du site des RH l'une après l'autre (une soixantaine de pages, une à deux minutes) et montre les fichiers que l'archive n'a pas encore. Il ne démarre que sur un clic, s'arrête si le site refuse une page, et ne lit que le premier écran de chaque liste, où sont les plus récents.

    Si GitHub se déconnecte (environ deux semaines sans l'utiliser), les dernières listes servent toujours ; le panneau l'écrit et l'icône prend un bord orange. Se reconnecter à GitHub suffit.

    Si GitHub ne répond pas ou si le navigateur bloque les cookies tiers : *Choisir les fichiers*, puis `fichiers.csv` et `fichiers-lies.csv` (*Releases* de `drh-sante-docs`, « Listes DRH »). La liste reste dans votre navigateur.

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

