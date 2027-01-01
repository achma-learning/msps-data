---
title: Refresh the figures of the DRH userscript
due: 01-05
who: owner
---
On 1 January the userscript [`drh.sante---userscript`](https://github.com/achma-learning/drh.sante---userscript) starts counting the year that has just ended as complete, even if its last contests are missing.

**Your part, about 5 minutes.** The site refuses automated browsers, so only your own browser can do it:
1. Open the contests page of [drh.sante.gov.ma](https://drh.sante.gov.ma/Pages/Accueil.aspx), click « Assistant DRH », then « Lire tous les concours ».
2. Tab « Données », then « Exporter en CSV (Excel) ».
3. Give the file to your AI assistant with the sentence: « do the January refresh, issue at hand ».

**The assistant's part** (task T048 of the userscript):
1. Read `AGENTS.md` in both DRH repositories, then « Adding new data, in order » in the private one (`METHODS.md` §9).
2. Add the new contests, copy their notices (from a computer in Morocco), read them, compare the posts.
3. Export, run `node snapshot/embed.js` in the userscript, raise `@version`, run the tests, open the pull requests.
4. Renew what goes stale in the script: `CLOSING`, `EAP_NOTICES`, `GST`.

A finished year never goes down unless a notice proves a double count. Names stay in the private repository: nothing from it is pasted here.
