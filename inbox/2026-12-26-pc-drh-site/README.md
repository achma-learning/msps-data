# Inbox : tour du site de la DRH (drh.sante.gov.ma), 2026-12-26

Pour la session cloud, à sa demande. **À ne pas fusionner tel quel.**

- `inventory.tsv` : 3250 lignes, 2799 adresses différentes. Colonnes : page, titre affiché, adresse, état, type.
- `files/` et `manifest.json` : 13 documents (17.4 Mo), octet pour octet.
- `pages/` : pages HTML des listes. La page Concours « médical » n'y est pas (voir « Noms »).

## Pages

Des 17 adresses demandées, 9 répondent. Pages suivantes parcourues jusqu'à la dernière.

- **404 (8 adresses demandées et 5 sous-pages) :** `/sites/Ar`, `/Pages/plan_site.aspx`, `/Publications/Pages/Guideetprocedure.aspx`, `/Publications/Bulletins/Pages/default.aspx`, `/Medicaments/PHCS/Pages/default.aspx`, `/Medicaments/Pharmacovigilance/Pages/default.aspx`, `/Pages/améliorations.aspx`, `/aide/Pages/default.aspx`, `/Pages/Concours_Ex.aspx`, `/Pages/EAP.aspx`, `/Pages/MA.aspx`, `/Pages/AC.aspx`, `/Pages/AAC.aspx`. Les pages Guideetprocedure, Bulletins, PHCS, Pharmacovigilance, améliorations et aide n'existent donc plus à ces adresses.
- **E-GRH** ne donne que le Guide PortalV.
- **Ajouté :** les sous-pages des mêmes rubriques, CAP, Caps, Bibliotheque, Doléances et Organigramme.
- **Annonces :** l'accueil en liste 378. J'ai ouvert les 79 dont le titre ne parle ni de concours, ni de mutation, ni de candidature, etc. **Les 299 autres ne sont pas dans l'inventaire.**

## Types

- résultat ou liste de noms : 1881
- avis de concours : 1097
- circulaire : 103
- autre (à vérifier, noms possibles) : 64
- autre (avis) : 64
- autre (texte juridique) : 11
- guide : 10
- autre : 10
- formulaire : 8
- autre (règlement) : 1
- note : 1

Le type vient du texte du lien, de la colonne et du nom du fichier. **Je n'ai pas ouvert les fichiers non téléchargés** : c'est un tri, pas une vérification.

## Fichiers à regarder

- `03_` : guide des CAP 2021. `25_` : circulaire n° 45 du 26 juillet 2021. `27_`, `28_` : lettres sur les élections des CAP (Institut Pasteur, CHU).
- `21_`, `22_`, `26_` : communiqués de 2023 et 2021.
- `04_`, `07_` à `11_` : textes juridiques de la page Bibliotheque. Ce ne sont pas tous des textes du ministère (la Constitution, par exemple) : à toi de juger s'ils entrent dans le wiki.

## Non envoyés

Numéros entiers du Bulletin officiel. Trois d'entre eux (2372, 5962, 5140) contiennent des noms de particuliers sans rapport avec la santé, parfois avec date de naissance ou matricule ; le quatrième (5958) est retenu par prudence. Mieux vaut citer le texte utile que republier le numéro.

- https://drh.sante.gov.ma/bibliothque_Texte_Regl_juridique/BO_2372_ar_SGFP.PDF (Statut Général de la Fonction Publique)
- https://drh.sante.gov.ma/bibliothque_Texte_Regl_juridique/BO_5958_Fr-%20services%20deconcentres%20MS.pdf (services déconcentrés du MS)
- https://drh.sante.gov.ma/bibliothque_Texte_Regl_juridique/BO_5962_Ar_modif%20du%20SGFP.PDF (Modificatif du Statut Général de la Fonction Publique)
- https://drh.sante.gov.ma/bibliothque_Texte_Regl_juridique/Statut%20du%20personnel%20des%20CHU.pdf (Statut du personnel des CHU)

Concours, EAP, MA, AC, AAC : rien n'est téléchargé. À décider par le propriétaire : les liens « formulaire » et « circulaire » de ces pages (circulaires d'examens), que je n'ai pas ouverts. Aucun titre n'annonce un règlement ou un programme d'examen.

Deux liens de 2017 vers www.sante.gov.ma (« Note d'information » et « Suite ») répondent 404.

## Doublons (même sha256, ou même adresse)

- https://drh.sante.gov.ma/Circulaires/Circulaire%20N%C2%B029-DRH-2025%20en%20date%20du%2024%20f%C3%A9vrier%202025%20relative%20aux%20d%C3%A9corations%20royales%20au%20titre%20de%20l'ann%C3%A9e%202025.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/03_culaire N°29-DRH-2025 en date du 24 février 2025 relative aux décorations royales au titre de l'année 2025.pdf
- https://drh.sante.gov.ma/Circulaires/Circulaire%20n%C2%B001-DRH-2025%20relative%20aux%20d%C3%A9corations%20royales%20au%20titre%20de%20l'ann%C3%A9e%202026.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/02_Circulaire n°01-DRH-2025 relative aux décorations royales au titre de l'année 2026.pdf
- https://drh.sante.gov.ma/Circulaires/Circulaire%20n%C2%B0123-DRH-2025%20relative%20%C3%A0%20la%20mission%20sanitaire%20au%20titre%20de%20l'ann%C3%A9e%202025.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/04_Circulaire n°123-DRH-2025 relative à la mission sanitaire au titre de l'année 2025.pdf
- https://drh.sante.gov.ma/Circulaires/Circulaire%20n%C2%B048-DRH-2026%20en%20date%20du%2020%20Juillet%202026%20relative%20%C3%A0%20la%20mission%20sanitaire%20au%20tirtre%20de%20l'ann%C3%A9e%202027-.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/01_ulaire n°48-DRH-2026 en date du 20 Juillet 2026 relative à la mission sanitaire au tirtre de l'année 2027-.pdf
- https://drh.sante.gov.ma/Circulaires/Circulaire-n%C2%B002-DRH-2024%20Relative%20aux%20D%C3%A9corations%20Royales%20au%20titre%20de%20l'ann%C3%A9e%202024.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/05_Circulaire-n°02-DRH-2024 Relative aux Décorations Royales au titre de l'année 2024.pdf
- https://drh.sante.gov.ma/DOCUMENTS_DRH/Guide%20PortalV%20(1).pdf : déjà dans le wiki: guide-portail-rh-portal-sante
- https://drh.sante.gov.ma/Documents/2021/Annonces/circulaires%20CAP/circulaire%20n%C2%B025-22%20du%2027%20avril%202021-Election%20CAP%20des%20repr%C3%A9sentants%20des%20fonctionnaires%20du%20MS.pdf?csf=1&e=Ekcgjk : doublon: 2026-12-26-pc-drh-circulaires/files/11_circulaire n°25-22 du 27 avril 2021-Election CAP des représentants des fonctionnaires du MS.pdf
- https://drh.sante.gov.ma/Documents/2021/Annonces/circulaires%20CAP/circulaireCap-election%20de%20srepr%C3%A9sentants%20des%20enseignants%20chercheurs%20en%20m%C3%A9decine,%20en%20pharmacie,%20et%20m%C3%A9decine%20dentaire.pdf?csf=1&e=VnXYFt : doublon: 2026-12-26-pc-drh-circulaires/files/12_-Cap-Election des représentants des enseignants chercheurs en médecine, en pharmacie, et médecine dentaire.pdf
- https://drh.sante.gov.ma/Documents/2021/cap/textes%20juridiques/Circulaire%20n%C2%B0%2026-22%20du%2027%20Avril%202021-Election%20CAP%20des%20repr%C3%A9sentants%20des%20enseignants%20chercheurs%20en%20m%C3%A9decine,%20en%20pharmacie,%20et%20m%C3%A9decine%20dentaire.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/12_-Cap-Election des représentants des enseignants chercheurs en médecine, en pharmacie, et médecine dentaire.pdf
- https://drh.sante.gov.ma/Documents/2021/cap/textes%20juridiques/circulaire%20n%C2%B025-22%20du%2027%20avril%202021-Election%20CAP%20des%20repr%C3%A9sentants%20des%20fonctionnaires%20du%20MS.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/11_circulaire n°25-22 du 27 avril 2021-Election CAP des représentants des fonctionnaires du MS.pdf
- https://drh.sante.gov.ma/Documents/2022/mission%20sanitaire%20pelerinage%202022.pdf?csf=1&e=mfvGfF : doublon: 2026-12-26-pc-drh-circulaires/files/09_mission sanitaire pelerinage 2022.pdf
- https://drh.sante.gov.ma/Documents/2023/central/mission%20sanitaire%202024.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/06_Circulaire n°134-DRH-2023 relative à la mission sanitaire au titre de l'année 2024ssion sanitaire 2024.pdf
- https://drh.sante.gov.ma/Documents/2023/d%C3%A9corations/circulaire%20N%C2%B02-22-DRH-2023.pdf?csf=1&e=EdS3Pr : doublon: 2026-12-26-pc-drh-circulaires/files/08_circulaire N°2-22-DRH-2023.pdf
- https://drh.sante.gov.ma/Documents/2024/central/pelerinage%202025.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/04_Circulaire n°123-DRH-2025 relative à la mission sanitaire au titre de l'année 2025.pdf
- https://drh.sante.gov.ma/Documents/2025/Circulaires/decoration%20royales-2025.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/03_culaire N°29-DRH-2025 en date du 24 février 2025 relative aux décorations royales au titre de l'année 2025.pdf
- https://drh.sante.gov.ma/Documents/2026/Circulaire%20n%C2%B001-DRH-2025%20relative%20aux%20d%C3%A9corations%20royales%20au%20titre%20de%20l'ann%C3%A9e%202026.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/02_Circulaire n°01-DRH-2025 relative aux décorations royales au titre de l'année 2026.pdf
- https://drh.sante.gov.ma/Documents/2026/circulaire%20n%C2%B048-DRH-2026.pdf : doublon: 2026-12-26-pc-drh-circulaires/files/01_ulaire n°48-DRH-2026 en date du 20 Juillet 2026 relative à la mission sanitaire au tirtre de l'année 2027-.pdf
- https://drh.sante.gov.ma/PublicationDRH/Bilan%20de%20la%20Direction%20des%20Ressources%20Humaines%20au%20titre%20de%20l'ann%C3%A9e%20%202014.pdf : doublon: 2026-12-26-pc-drh-publications/files/04_Bilan de la Direction des Ressources Humaines au titre de l'année  2014.pdf
- https://drh.sante.gov.ma/PublicationDRH/Guide%20des%20procedures%20des%20actes%20de%20GRH%20Ar.pdf : doublon: 2026-12-26-pc-drh-publications/files/02_Guide des procedures des actes de GRH Ar.pdf
- https://drh.sante.gov.ma/PublicationDRH/Guide%20des%20procedures%20des%20actes%20de%20GRH%20Fr.pdf : doublon: 2026-12-26-pc-drh-publications/files/01_Guide des procedures des actes de GRH Fr.pdf
- https://drh.sante.gov.ma/PublicationDRH/Projet%20final%20-Version%20final%2022-6-15%20(1).pdf : doublon: 2026-12-26-pc-drh-publications/files/03_Projet final -Version final 22-6-15 (1).pdf
- https://drh.sante.gov.ma/PublicationDRH/Strat%C3%A9gie%20de%20d%C3%A9veloppement%20DRH.pdf : doublon: 2026-12-26-pc-drh-publications/files/05_Stratégie de développement DRH.pdf

## Noms

- Un nom de fichier du site ressemble à un prénom : il est masqué dans l'inventaire, et sa page HTML n'est pas jointe.
- Les autres titres et noms de fichiers ont été passés en revue par mots : je n'ai pas vu d'autre nom de personne.
- Les pages des 13 fichiers ont été regardées en petites images (sauf la Constitution) : pas de liste de personnes vue, seulement des signataires. Ce n'est pas une lecture complète.
