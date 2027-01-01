**MSPS helper** est le script pour navigateur du wiki [msps-data](https://achma-learning.github.io/msps-data/).

Sur les sites du Ministère de la Santé (Maroc) et dans les résultats de Google, il ajoute une étiquette à côté de chaque document : **nouveau** (rouge, pas encore trouvé), **en attente** (jaune, attend l'accord du propriétaire), **wiki** (vert, déjà catalogué, un clic ouvre sa page), **archive DRH** (violet, dans l'archive privée des RH) ou **écarté** (gris, déjà vu, laissé de côté). Un panneau, en bas à gauche, copie les liens nouveaux en un clic et, sur le site des RH, peut chercher du nouveau dans toutes les listes ; et les liens cassés `auth-` sont réparés.

## Installer

1. Installer l'extension [Tampermonkey](https://www.tampermonkey.net/). Dans Chrome, ouvrir ensuite les détails de l'extension et activer **Autoriser les scripts utilisateur**.
2. Ouvrir **[msps-helper.user.js](https://achma-learning.github.io/msps-data/assets/msps-helper.user.js)**, puis cliquer sur *Installer*. Le fichier joint ci-dessous est le même.

**Mises à jour :** elles arrivent seules, même si le script a été installé depuis le fichier joint, car il vérifie sa version sur le site du wiki.

Guide : [Chercher sur le web](https://achma-learning.github.io/msps-data/recherche-avancee/#des-outils-pour-le-navigateur). Le script lit la liste des adresses connues du wiki et, sur GitHub, la liste publique des documents en attente ; il n'envoie rien sur les pages visitées. Projet non officiel.

_In English: a userscript that shows which Ministry of Health documents are already in the wiki, and copies the links of the new ones. Later versions install themselves._
