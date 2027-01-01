// ==UserScript==
// @name         MSPS helper
// @namespace    https://github.com/achma-learning/msps-data
// @version      1.5.0
// @description  Sur les sites du Ministère de la Santé (Maroc) : montre par une couleur et un mot où est déjà chaque document (wiki msps-data, archive DRH, en attente) et lesquels sont nouveaux, copie les nouveaux liens, cherche du nouveau dans les autres pages du site des RH, répare les liens « auth- ».
// @author       achma-learning
// @homepageURL  https://achma-learning.github.io/msps-data/recherche-avancee/
// @updateURL    https://achma-learning.github.io/msps-data/assets/msps-helper.user.js
// @downloadURL  https://achma-learning.github.io/msps-data/assets/msps-helper.user.js
// @match        *://*.sante.gov.ma/*
// @match        *://*.capm-sante.ma/*
// @match        *://*.sehati.gov.ma/*
// @match        *://*.santejeunes.ma/*
// @match        *://*.inh.ma/*
// @match        *://*.ammps.gov.ma/*
// @match        *://www.google.com/search*
// @match        *://www.google.co.ma/search*
// @match        *://www.google.fr/search*
// @connect      achma-learning.github.io
// @connect      github.com
// @connect      api.github.com
// @connect      raw.githubusercontent.com
// @grant        GM_xmlhttpRequest
// @grant        GM_getValue
// @grant        GM_setValue
// @grant        GM_setClipboard
// @run-at       document-idle
// @noframes
// ==/UserScript==

/* It reads three public lists: the wiki's known addresses (adresses.json, built by hooks/generate_pages.py), and
   the documents waiting for the owner's tick (the weekly issue, and the overflow that has no room in it).
   Nothing about the pages you visit is sent anywhere.
   The DRH archive and the waiting room are private: their lists are never published. « Connecter GitHub » asks
   github.com for them with the sign-in this browser already has, so there is no password or token here: anyone else gets « not found ». Or the
   owner picks the DRH files by hand. The addresses stay in the extension's storage, out of reach of the pages.
   « Chercher sur tout le site » reads the lists of the DRH site, on a click only, one page at a time, as a visitor would.
   Never write the address of a DRH document or a token in this file: it is public. */
(() => {
  'use strict';

  const LIST = 'https://achma-learning.github.io/msps-data/adresses.json';
  const UPDATE = 'https://achma-learning.github.io/msps-data/assets/msps-helper.user.js';   // same as @downloadURL
  const REPO = 'achma-learning/msps-data';
  const ISSUES = `https://api.github.com/repos/${REPO}/issues?state=open&creator=github-actions%5Bbot%5D&per_page=100`;
  const ISSUE_TITLE = 'Nouveaux documents du Ministère à ajouter au wiki';   // TITLE in new-documents.yml
  const OVERFLOW = `https://raw.githubusercontent.com/${REPO}/main/data/new-documents-waiting.jsonl`;
  const DRH_REPO = 'https://github.com/achma-learning/drh-sante-docs';
  const DRH_FILES = ['fichiers.csv', 'fichiers-lies.csv'].map(f => `${DRH_REPO}/raw/main/data/${f}`);
  const ROOM_REPO = 'https://github.com/achma-learning/msps-waiting-room';
  const DRH = /(^|[.-])drh\.sante\.gov\.ma$/;
  /* Lists of the DRH site: the search starts here, then follows the links to other lists (PAGE). */
  const START = ['EAP_D', 'Concours_Ex_C', 'Concours_', 'AAC_D', 'AC_D', 'MA_D', 'Circulaires', 'Publications-DRH', 'Guideetprocedure',
    ...['Tanger-Tétouan-Al-Houceima', 'Oriental', 'Fés-Meknès', 'Rabat-Salé-Kénitra', 'Béni-Mellal-Khenifra', 'Casablanca-Settat', 'Marrakech-Safi',
      'Drâa-Tafilalet', 'Souss-Massa', 'Guelmim-Oued-Noun', 'Laâyoune-Saguia-al-Hamra', 'Dakhla-Oued-Ed-Dahab'].map(r => `ConcoursRegion/${r}`)];
  const PAGE = /^\/pages\/((?:concoursregion\/[^/]+|concours[^/]*|eap_[^/]+|a?ac_d[^/]*|ma_d[^/]*|circulaires|publications-drh|guideetprocedure))\.aspx$/i;
  const MAX_PAGES = 100;
  const MAX_AGE = 6 * 3600 * 1000;
  const MINISTRY = /(^|\.)(sante\.gov\.ma|capm-sante\.ma|sehati\.gov\.ma|santejeunes\.ma|inh\.ma|ammps\.gov\.ma)$/;
  const FILE = /\.(pdf|docx?|xlsx?|pptx?)$/i;

  /* Same rule as key() in scripts/urlkey.py; tests/test_urlkey.py compares the two. */
  function key(url) {
    const decode = s => { try { return decodeURIComponent(s); } catch { return s; } };
    const p = new URL(url);
    const host = p.host.replace(/^auth-/, '').replace(/^www\./, '');
    const query = p.search.slice(1).startsWith('csf=1') ? '' : p.search.slice(1);
    const path = decode(p.pathname).normalize('NFC').toLowerCase().replace(/\/+$/, '');
    return host + path + (query ? '?' + decode(query).toLowerCase() : '');
  }

  /* The document a link leads to, or null. Google wraps some results in /url?q=… */
  function documentOf(link) {
    let u;
    try { u = new URL(link.href); } catch { return null; }
    if (/(^|\.)google\./.test(u.hostname) && u.pathname === '/url') {
      try { u = new URL(u.searchParams.get('q') || u.searchParams.get('url')); } catch { return null; }
    }
    return MINISTRY.test(u.hostname) && FILE.test(u.pathname) ? u.href.replace('//auth-', '//') : null;
  }

  /* The name of the DRH list a link leads to, or null. The pages in _Ts repeat another list. */
  function pageIn(href, base) {
    let u;
    try { u = new URL(href, base); } catch { return null; }
    if (u.hostname !== new URL(base).hostname) return null;
    let path;
    try { path = decodeURIComponent(u.pathname).normalize('NFC'); } catch { return null; }
    const name = path.match(PAGE)?.[1];
    return name && !/_ts$/i.test(name) ? name : null;
  }

  function el(tag, props = {}, ...children) {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...children);
    return node;
  }

  function fixAuthLinks() {
    for (const attr of ['href', 'src', 'action'])
      for (const node of document.querySelectorAll(`[${attr}*="//auth-"]`))
        node.setAttribute(attr, node.getAttribute(attr).replace(/\/\/auth-(?=[\w.-]*sante\.gov\.ma)/, '//'));
  }

  /* The answer of `url` read by `read`, kept 6 hours under `name`; an older copy if the site does not answer. */
  function load(name, url, read) {
    const saved = GM_getValue(name, null);
    if (saved && Date.now() - saved.at < MAX_AGE) return Promise.resolve(saved.data);
    return new Promise((resolve, reject) => {
      const failed = () => (saved ? resolve(saved.data) : reject());
      GM_xmlhttpRequest({
        method: 'GET', url, timeout: 20000, onerror: failed, ontimeout: failed,
        onload: r => {
          try {
            const data = read(r);
            GM_setValue(name, { at: Date.now(), data });
            resolve(data);
          } catch { failed(); }
        },
      });
    });
  }

  const loadList = () => load('list', LIST, r => {
    const data = JSON.parse(r.responseText);
    if (!data.known) throw 0;
    return data;
  });

  /* Addresses in the weekly issue (text written by render_item() in scripts/new_documents.py). */
  function waitingIn(body) {
    return [...body.matchAll(/^- \[[ xX]\] .*?\]\(<([^>]+)>\)/gm)].map(m => m[1]);
  }

  /* The issue is what counts: without the overflow, the list is still right most weeks. */
  async function loadWaiting() {
    const [issue, more] = await Promise.all([
      load('waiting', ISSUES, r => {
        if (r.status !== 200) throw 0;
        const found = JSON.parse(r.responseText).find(i => i.title === ISSUE_TITLE);
        return found ? { page: found.html_url, urls: waitingIn(found.body || '') } : { page: '', urls: [] };
      }),
      load('waiting-more', OVERFLOW, r => {
        if (r.status === 404) return [];   // the file exists only when the issue is full
        if (r.status !== 200) throw 0;
        return (r.responseText || '').split('\n')   // empty most weeks: Tampermonkey may then give no text at all
          .filter(Boolean).map(line => JSON.parse(line).url);
      }).catch(() => []),
    ]);
    return { page: issue.page, keys: new Set([...issue.urls, ...more].map(key)) };
  }

  /* A CSV text as a list of { column: value }. */
  function rowsOf(csv) {
    const rows = csv.replace(/^\ufeff/, '').split(/\r?\n/).filter(Boolean)
      .map(line => [...line.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(m => m[1]?.replace(/""/g, '"') ?? m[2]));
    const head = rows.shift() || [];
    return rows.map(cells => Object.fromEntries(head.map((name, i) => [name, cells[i] ?? ''])));
  }

  /* Addresses of the files really saved, in data/fichiers.csv or data/fichiers-lies.csv of the DRH archive. */
  function savedIn(csv) {
    return rowsOf(csv).filter(r => r.etat === 'ok' && /^https?:/.test(r.adresse)).map(r => r.adresse);
  }

  /* Links that the DRH archive tried in vain: broken on the ministry's site, so nothing to save. */
  function deadIn(csv) {
    return rowsOf(csv).filter(r => r.etat && r.etat !== 'ok' && /^https?:/.test(r.adresse)).map(r => r.adresse);
  }

  /* Documents still waiting, in list.csv of the waiting room, with their private copy if there is one. */
  function roomIn(csv) {
    return rowsOf(csv).filter(r => r.status === 'waiting' && /^https?:/.test(r.url)).map(r => ({ url: r.url, title: r.title, file: r.file }));
  }

  /* Read only when a page has a DRH link: the list is long. */
  let drhSaved;
  const drhList = () => drhSaved ??= (v => v && { at: v.at, keys: new Set(v.keys), dead: new Set(v.dead) })(GM_getValue('drh', null));

  /* Added to the list already there: the archive only grows. Returns false if nothing was read. */
  function keepDrh(csvs) {
    const urls = csvs.flatMap(savedIn);
    if (!urls.length) return false;
    const before = drhList();
    GM_setValue('drh', { at: Date.now(), keys: [...new Set([...(before?.keys || []), ...urls.map(key)])],
      dead: [...new Set([...(before?.dead || []), ...csvs.flatMap(deadIn).map(key)])] });
    drhSaved = undefined; trouble = false;
    return true;
  }

  /* A file of a private repository, with this browser's GitHub sign-in. Rejects with 'access' (GitHub says no) or 'network'. */
  const privateFile = (url, good) => new Promise((resolve, reject) => {
    const failed = () => reject('network');
    GM_xmlhttpRequest({
      method: 'GET', url, timeout: 30000, onerror: failed, ontimeout: failed,
      onload: r => (r.status === 200 && good.test(r.responseText) ? resolve(r.responseText) : reject(r.status >= 500 || r.status === 429 ? 'network' : 'access')),
    });
  });

  /* What the two private repositories hold. All or nothing: a list is replaced only by a complete answer. */
  async function readGithub() {
    const [room, ...drh] = await Promise.all([privateFile(`${ROOM_REPO}/raw/main/list.csv`, /^\ufeff?title,url,/),
      ...DRH_FILES.map(url => privateFile(url, /^\ufeff?fichier,etat,/))]);
    keepDrh(drh);
    GM_setValue('room', Object.fromEntries(roomIn(room).map(d => [key(d.url), d])));
    privateRoom = undefined;
  }
  let privateRoom;
  const roomList = () => privateRoom ??= GM_getValue('room', {});

  /* The connection: { ok: it worked once, lost: GitHub has said no since, next: time of the next reading }.
     A lost connection never removes a list: the last one still serves, and the panel says so. */
  const link = () => GM_getValue('github', null) || {};
  const HOUR = 3600 * 1000;

  // One color AND one word for each place, so it can be read without seeing colors: [word, text, background, border, title]
  const LOOK = {
    new: ['nouveau', '#fff', '#b3001b', '#b3001b', 'Nulle part encore : ni wiki, ni archive DRH, ni attente'],
    waiting: ['en attente', '#5c3b00', '#ffe3a3', '#c98a00', 'Déjà trouvé : attend votre coche (copie dans msps-waiting-room)'],
    known: ['wiki', '#0b5d3b', '#e3f3ea', '#0b5d3b', 'Déjà dans le wiki msps-data : ouvrir sa page'],
    drh: ['archive DRH', '#fff', '#5b3fa8', '#5b3fa8', 'Déjà dans votre archive privée drh-sante-docs'],
    dead: ['lien mort', '#444', '#fff', '#8a8a8a', 'Lien cassé sur le site du Ministère : rien à enregistrer'],
    unsure: ['DRH ?', '#5b3fa8', '#fff', '#5b3fa8', 'Document des RH : chargez la liste DRH pour savoir s’il est déjà dans votre archive'],
    skipped: ['écarté', '#444', '#e8e8e8', '#8a8a8a', 'Déjà vu, laissé hors du wiki'],
  };

  function badge(state, page) {
    const [text, color, background, border, title] = LOOK[state];
    const node = el(page ? 'a' : 'span', { textContent: text, title });
    if (page) Object.assign(node, { href: page, target: '_blank', rel: 'noopener' });
    node.style.cssText = `all:initial;display:inline-block;margin:0 6px;padding:0 7px;border:1px solid ${border};border-radius:9px;vertical-align:middle;` +
      `font:600 11px/16px system-ui,sans-serif;color:${color};background:${background};${page ? 'cursor:pointer;' : ''}`;
    return node;
  }

  const titleOf = (link, url) => {
    const text = link.textContent.replace(/[\s\u200b]+/g, ' ').replace(/^[ =>-]+/, '').trim();
    return text.length > 8 ? text : decodeURI(url).split('/').pop();
  };

  let gone = new Set(GM_getValue('gone', []));   // links that the last search found broken (404)

  function stateOf(k, url) {
    if (list.known[k]) return 'known';
    if (waiting?.keys.has(k)) return 'waiting';
    if (DRH.test(new URL(url).hostname)) {
      if (!drhList()) return 'unsure';
      if (drhList().keys.has(k)) return 'drh';
      if (drhList().dead.has(k) || gone.has(k)) return 'dead';
    }
    return list.skippedSet.has(k) ? 'skipped' : roomList()[k] ? 'waiting' : 'new';
  }

  const onDrhSite = DRH.test(location.hostname);
  const found = new Map();   // key -> { state, url, title, link }
  let seen = new WeakSet(), badges = [], list, waiting, panel, jump = -1, trouble = false;   // trouble: the panel shows an error, kept until the next try

  function scan() {
    fixAuthLinks();
    for (const link of document.querySelectorAll('a[href], area[href]')) {
      if (seen.has(link)) continue;
      const url = documentOf(link);
      if (!url) continue;
      seen.add(link);
      const k = key(url), state = stateOf(k, url);
      if (link.tagName === 'A') {
        const mark = badge(state, state === 'known' ? `${list.site}documents/${list.known[k]}/` : state === 'waiting' ? waiting?.page : '');
        link.after(mark);
        badges.push(mark);
      }
      if (!found.has(k)) found.set(k, { state, url, title: titleOf(link, url), link });
    }
    if (found.size || onDrhSite) draw();
  }

  function rescan() {
    badges.forEach(b => b.remove());
    badges = []; seen = new WeakSet(); jump = -1;
    found.clear();
    scan();
  }

  /* One list of the DRH site, first screen only: { links } or { why }. « refused » = the site says no, so the search stops. */
  async function readPage(name, signal) {
    const url = new URL(`/Pages/${name.split('/').map(encodeURIComponent).join('/')}.aspx`, location.origin).href;
    try {
      const res = await fetch(url, { credentials: 'same-origin', signal: AbortSignal.any([signal, AbortSignal.timeout(30000)]) });
      if ([401, 403, 429].includes(res.status)) return { why: 'refused' };
      if (res.status === 404) return { why: 'missing' };
      if (!res.ok) return { why: 'failed' };
      const text = await res.text();
      if (pageIn(res.url, url)?.toLowerCase() !== name.toLowerCase()) return { why: 'failed' };   // sent to another page
      if (!/\/pages\//i.test(text)) return { why: 'refused' };   // no menu of the site: a firewall's page
      const doc = new DOMParser().parseFromString(text, 'text/html');
      return { links: [...doc.querySelectorAll('a[href], area[href]')].map(a => {
        try { return { href: new URL(a.getAttribute('href'), res.url).href, textContent: a.textContent }; } catch { return null; }
      }).filter(Boolean) };
    } catch { return { why: 'failed' }; }
  }

  /* True only if the site says that the file does not exist. Asks for the headers, not the file. */
  async function isGone(url, signal) {
    if (new URL(url).origin !== location.origin) return false;
    try { return (await fetch(url, { method: 'HEAD', credentials: 'same-origin', signal: AbortSignal.any([signal, AbortSignal.timeout(20000)]) })).status === 404; } catch { return false; }
  }

  /* Reads the lists one after the other, with a pause: the server is fragile. Stops at the first refusal, or after 3 failures in a row. */
  async function searchSite(signal, progress) {
    const queue = [...START], asked = new Set(queue.map(n => n.toLowerCase())), docs = new Map(), failed = [];
    let read = 0, missing = 0, row = 0, stop = '', name;
    while ((name = queue.shift())) {
      progress(read + failed.length + missing, read + failed.length + missing + queue.length + 1);
      const page = await readPage(name, signal);
      if (signal.aborted) { stop = 'user'; queue.unshift(name); break; }
      if (page.why === 'refused') { stop = 'refused'; queue.unshift(name); break; }
      if (page.why === 'missing') missing++;
      else if (page.why) { failed.push(name); if (++row === 3) { stop = 'failed'; break; } }
      else {
        read++; row = 0;
        for (const link of page.links) {
          const url = documentOf(link), list = url ? null : pageIn(link.href, location.href);
          if (url && !docs.has(key(url))) docs.set(key(url), { url, title: titleOf(link, url), page: name });
          if (list && !asked.has(list.toLowerCase()) && asked.size < MAX_PAGES) { asked.add(list.toLowerCase()); queue.push(list); }
        }
      }
      await new Promise(ok => setTimeout(ok, 400));
    }
    // only what is new is kept: it stays in the extension's storage, and leaves the list once it is saved
    const before = gone;
    gone = new Set();   // asked again each time: a file can come back
    let fresh = [...docs].filter(([k, d]) => stateOf(k, d.url) === 'new');
    if (stop) gone = before;
    else if (fresh.length <= 30) {   // more than that: the archive's list is late, not the site's links
      for (const [k, d] of fresh) {
        if (signal.aborted) break;
        if (await isGone(d.url, signal)) gone.add(k);
        await new Promise(ok => setTimeout(ok, 400));
      }
    }
    GM_setValue('gone', [...gone]);
    fresh = fresh.filter(([k]) => !gone.has(k));
    return { at: Date.now(), read, missing, stop, dead: gone.size, unread: [...failed, ...queue], total: docs.size, docs: fresh.map(([, d]) => d) };
  }

  /* An open book. Built node by node: Google refuses innerHTML. */
  function bookIcon() {
    const make = (tag, props) => {
      const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [name, value] of Object.entries(props)) node.setAttribute(name, value);
      return node;
    };
    const svg = make('svg', { viewBox: '0 0 24 24', width: 26, height: 26, fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linejoin': 'round', 'aria-hidden': 'true' });
    svg.append(make('path', { d: 'M12 6.5C10 5 7 4.5 3 4.5v13c4 0 7 .5 9 2 2-1.5 5-2 9-2v-13c-4 0-7 .5-9 2zM12 6.5v13' }));
    return svg;
  }

  const outside = (text, href) => el('a', { textContent: text, href, target: '_blank', rel: 'noopener noreferrer' });
  const signIn = () => outside('Se connecter à GitHub', `https://github.com/login?return_to=${encodeURIComponent(DRH_REPO)}`);

  function copyLinks(button, all, where) {
    const part = (title, docs) => (docs.length ? `${title}, trouvés sur ${where} :\n` + docs.map(f => `- ${f.title} | ${f.url}`).join('\n') + '\n' : '');
    const isDrh = f => DRH.test(new URL(f.url).hostname), label = button.textContent;
    GM_setClipboard([part('Documents absents du wiki msps-data', all.filter(f => !isDrh(f))),
      part('Documents absents de l’archive DRH (drh-sante-docs, jamais dans le wiki)', all.filter(isDrh))].filter(Boolean).join('\n'));
    button.textContent = 'Copié'; button.disabled = true;
    setTimeout(() => { button.textContent = label; button.disabled = false; }, 1500);
  }

  /* « Chercher sur tout le site »: the part of the panel shown on the DRH site. The last result is kept from page to page. */
  function makeSearch() {
    const go = el('button', { className: 'site', textContent: 'Chercher sur tout le site', title: 'Lit les listes du site des RH l’une après l’autre (une à deux minutes) et montre les fichiers que vous n’avez pas encore.' });
    const take = el('button', { className: 'site', textContent: 'Copier cette liste' });
    const say = el('small', { role: 'status' }), names = el('ol'), section = el('section', {}, go, take, say, names);
    let running = null;
    const show = () => {
      section.hidden = !onDrhSite;
      if (running || !onDrhSite) return;
      const last = GM_getValue('search', null);
      const docs = (last?.docs || []).filter(d => stateOf(key(d.url), d.url) === 'new');
      take.hidden = !docs.length;
      take.onclick = () => copyLinks(take, docs, `le site des RH (recherche du ${new Date(last.at).toLocaleDateString('fr-FR')})`);
      names.replaceChildren(...docs.map(d => el('li', {}, outside(d.title, d.url), el('span', { textContent: ` (${d.page})` }))));
      if (!last) { say.textContent = ''; return; }
      const plural = (n, one, many) => `${n} ${n > 1 ? many : one}`;
      const why = { refused: 'Le site a refusé une page : arrêt, sans insister. ', failed: 'Le site ne répond plus : arrêt. ', user: 'Recherche arrêtée. ' }[last.stop] || '';
      say.replaceChildren(el('b', { textContent: docs.length ? plural(docs.length, 'nouveau fichier', 'nouveaux fichiers') : 'Aucun nouveau fichier' }),
        ` sur ${plural(last.read, 'page lue', 'pages lues')} (${new Date(last.at).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' })}). `,
        el('strong', { textContent: why }), last.unread.length ? el('span', { textContent: `${plural(last.unread.length, 'page non lue', 'pages non lues')}. `, title: last.unread.join('\n') }) : '',
        last.dead ? `${plural(last.dead, 'lien mort laissé', 'liens morts laissés')} de côté. ` : '',
        last.missing ? `${plural(last.missing, 'lien du site ne mène', 'liens du site ne mènent')} à rien. ` : '', 'Seul le premier écran de chaque liste est lu.');
    };
    go.onclick = async () => {
      if (running) { running.abort(); return; }
      if (!drhList()) { say.textContent = 'Connectez d’abord GitHub : sans la liste de l’archive, tout paraîtrait nouveau.'; return; }
      running = new AbortController();
      go.textContent = 'Arrêter'; take.hidden = true; names.replaceChildren();
      const result = await searchSite(running.signal, (done, all) => { say.textContent = `Lecture de la page ${done + 1} sur ${all}… Gardez cette page ouverte.`; });
      running = null;
      go.textContent = 'Chercher sur tout le site';
      // a search cut short does not erase what the last one found
      if (result.stop) result.docs = [...new Map([...(GM_getValue('search', null)?.docs || []), ...result.docs].map(d => [d.url, d])).values()];
      if (result.read) GM_setValue('search', result);
      rescan();
      show();
      if (!result.read) say.textContent = result.stop === 'user' ? 'Recherche arrêtée.' : result.stop === 'refused' ? 'Le site a refusé la première page : arrêt, sans insister.' : 'Le site ne répond pas. Réessayez plus tard.';
    };
    return { section, show, run: () => running || go.onclick() };
  }

  function makePanel() {
    const host = el('div');   // on the left: the DRH userscript has its button and panel on the right
    host.style.cssText = 'all:initial;position:fixed;left:16px;bottom:16px;z-index:2147483647';
    const root = host.attachShadow({ mode: 'closed' });
    const css = new CSSStyleSheet();
    css.replaceSync(`
      div { width: 320px; box-sizing: border-box; padding: 12px 14px; border-radius: 8px; border-left: 4px solid #b3001b;
        background: #fff; color: #1d1d1d; box-shadow: 0 4px 22px rgba(0,0,0,.28); font: 14px/1.4 system-ui, sans-serif; }
      div.none { border-color: #0b5d3b; } div.unsure { border-color: #5b3fa8; }
      ul { list-style: none; margin: 8px 0 0; padding: 0; font-size: 13px; } li { margin: 4px 0; }
      li i { display: inline-block; min-width: 74px; margin-right: 8px; padding: 0 6px; border: 1px solid; border-radius: 9px; text-align: center; font: 600 11px/16px system-ui, sans-serif; }
      small:not(:empty) { margin-top: 8px; }
      button.drh { border-color: #5b3fa8; color: #5b3fa8; } button.drh.main { background: #5b3fa8; color: #fff; } button:disabled { opacity: .6; cursor: wait; }
      section { margin-top: 10px; padding-top: 2px; border-top: 1px solid #ddd; } section small { margin-top: 8px; }
      ol { margin: 6px 0 0; padding: 0; list-style: none; max-height: 150px; overflow: auto; font-size: 13px; } ol li { margin: 0 0 6px; overflow-wrap: anywhere; } ol a { color: #b3001b; } ol span { color: #555; }
      button.site { border-color: #1a5fa0; color: #1a5fa0; }
      small a { color: #1a5fa0; }
      p { margin: 0 132px 0 0; } b { font-size: 16px; } small { display: block; color: #555; font-size: 13px; }
      button { font: inherit; cursor: pointer; margin: 10px 6px 0 0; padding: 5px 10px; border: 1px solid #b3001b; border-radius: 5px; background: #fff; color: #b3001b; }
      button.main { background: #b3001b; color: #fff; }
      button.close, button.min, a.update { position: absolute; top: 6px; right: 8px; margin: 0; padding: 2px 7px; border: 0; color: #555; font-size: 17px; }
      button.min { right: 34px; } a.update { right: 60px; padding-top: 4px; font-size: 14px; text-decoration: none; }
      button.again { position: absolute; top: 8px; right: 90px; width: 48px; height: 24px; margin: 0; padding: 0; border: 1.5px solid #1a5fa0; border-radius: 6px; font-size: 15px; line-height: 1; }
      footer { margin-top: 10px; color: #666; font: 11px/1.3 ui-monospace, Consolas, Menlo, monospace; text-align: right; }
      button.icon { position: relative; display: block; width: 52px; height: 52px; margin: 0; padding: 5px 0 0; border: 0; border-radius: 13px;
        background: linear-gradient(#12805a, #0b5d3b); color: #fff; font: 600 11px/14px system-ui, sans-serif; text-align: center; box-shadow: 0 3px 12px rgba(0,0,0,.32); }
      button.icon svg { display: block; margin: 0 auto; }
      button.icon b { position: absolute; top: -7px; right: -7px; box-sizing: border-box; min-width: 22px; padding: 0 5px; border: 2px solid #fff; border-radius: 11px;
        background: #b3001b; font: 700 12px/18px system-ui, sans-serif; } button.icon b.unsure { background: #5b3fa8; }
      button.icon.lost { outline: 3px solid #f0a000; outline-offset: 1px; } small strong { color: #8a4b00; }
      button:focus-visible, a:focus-visible { outline: 2px solid #1a6fb5; outline-offset: 2px; }
      [hidden], button.icon[hidden] { display: none; }`);
    root.adoptedStyleSheets = [css];
    const count = el('b'), places = el('ul'), note = el('small', { role: 'status' });
    const copy = el('button', { className: 'main', textContent: 'Copier les liens' });
    const next = el('button', { textContent: 'Voir' });
    const file = el('input', { type: 'file', accept: '.csv', multiple: true, hidden: true });
    const drh = el('button', { className: 'drh', textContent: 'Choisir les fichiers', title: 'Sans GitHub : choisir fichiers.csv et fichiers-lies.csv (dossier data de drh-sante-docs). Rien n’est envoyé : la liste reste dans ce navigateur.', onclick: () => file.click() });
    file.onchange = async () => {
      const csvs = await Promise.all([...file.files].map(f => f.text()));
      file.value = '';
      if (!keepDrh(csvs)) { trouble = true; note.textContent = 'Aucune adresse lue. Choisissez fichiers.csv et fichiers-lies.csv, dans le dossier data de drh-sante-docs.'; return; }
      rescan();
    };
    const github = el('button', { className: 'drh main' });
    const connect = async quiet => {
      github.disabled = true;
      const before = link();
      GM_setValue('github', { ...before, next: Date.now() + HOUR });   // another tab does not ask at the same time
      try {
        await readGithub();
        GM_setValue('github', { ok: true, lost: false, next: Date.now() + 24 * HOUR });
        trouble = false;
        rescan();
      } catch (why) {
        // lost: asked again at the next page after 10 minutes, so signing in to GitHub is enough
        if (why === 'access' && before.ok) { GM_setValue('github', { ok: true, lost: true, next: Date.now() + HOUR / 6 }); trouble = false; draw(); }
        else if (!quiet) {
          trouble = true;
          if (why === 'access') note.replaceChildren('GitHub ne montre pas l’archive à ce navigateur. ', signIn(), ' avec votre compte, puis cliquer encore ici. Si cela ne suffit pas : « Choisir les fichiers ».');
          else note.textContent = 'GitHub ne répond pas. Réessayez plus tard.';
        }
      } finally { github.disabled = false; }
    };
    github.onclick = () => connect(false);
    let asked = false;   // a list kept by version 1.3.0 has no dead links: read again at once, one time
    const refresh = () => {
      const old = !asked && GM_getValue('drh', null) && !GM_getValue('drh', null).dead;
      if (link().ok && (Date.now() > link().next || old)) { asked = true; connect(true); }
    };
    const site = makeSearch();
    const box = el('div', {}, el('p', {}, count), places, note, copy, next, github, drh, file, site.section,
      el('button', { className: 'close', textContent: '×', title: 'Fermer', ariaLabel: 'Fermer', onclick: () => host.remove() }));
    // Everything again in one click: the public lists, the private ones, then, on the HR site, the search. Two buttons wide on purpose (owner).
    const again = el('button', { className: 'again', textContent: '🔁', title: onDrhSite ? 'Actualiser les listes, puis chercher sur tout le site' : 'Actualiser les listes', ariaLabel: onDrhSite ? 'Actualiser les listes, puis chercher sur tout le site' : 'Actualiser les listes' });
    again.onclick = async () => {
      again.disabled = true;
      for (const name of ['list', 'waiting', 'waiting-more']) if (GM_getValue(name, null)) GM_setValue(name, { ...GM_getValue(name, null), at: 0 });   // too old: asked again, but still there if the site does not answer
      await readLists().then(rescan, () => {});
      if (link().ok || (onDrhSite && !drhList())) await connect(false);
      if (onDrhSite && drhList()) await site.run();
      again.disabled = false; again.textContent = '✓';
      setTimeout(() => { again.textContent = '🔁'; }, 1500);
    };
    const min = el('button', { className: 'min', textContent: '–', title: 'Réduire', ariaLabel: 'Réduire', onclick: () => fold(true) });
    // A plain link: the extension recognises a .user.js file and opens its own update page. Same sign and words as the DRH userscript.
    const version = typeof GM_info === 'undefined' ? '' : ` (version installée : ${GM_info.script.version})`;
    const update = el('a', { className: 'update', textContent: '🔼', title: `Mettre à jour le script${version}`, ariaLabel: 'Mettre à jour le script', href: UPDATE, target: '_blank', rel: 'noopener noreferrer' });
    box.append(again, update, min);
    if (typeof GM_info !== 'undefined') box.append(el('footer', { textContent: `MSPS helper v${GM_info.script.version}` }));
    /* Folded: a small icon like a phone app's, with the number of new documents. The choice is kept for the next pages. */
    const number = el('b'), icon = el('button', { className: 'icon', onclick: () => fold(false) }, bookIcon(), 'wiki', number);
    const fold = (small, click = true) => {
      box.hidden = small; icon.hidden = !small;
      if (click) { GM_setValue('small', small); (small ? icon : min).focus({ preventScroll: true }); }
    };
    fold(GM_getValue('small', false), false);
    const fresh = () => [...found.values()].filter(f => f.state === 'new');
    copy.onclick = () => copyLinks(copy, fresh(), location.href);
    next.onclick = () => {
      const all = fresh();
      jump = (jump + 1) % all.length;
      // the document may be in a folded part of the page: unfold it
      for (let node = all[jump].link; node; node = node.parentElement) if (getComputedStyle(node).display === 'none') node.style.display = 'revert';
      all[jump].link.scrollIntoView({ block: 'center' });
    };
    root.append(box, icon);
    document.documentElement.append(host);
    return { box, count, places, note, copy, next, github, refresh, site, drh, icon, number, fresh };
  }

  function draw() {
    panel ||= makePanel();
    const states = [...found.values()].map(f => f.state), n = s => states.filter(x => x === s).length;
    const fresh = n('new'), unsure = n('unsure');
    panel.box.className = fresh ? '' : unsure ? 'unsure' : 'none';
    panel.count.textContent = fresh ? `${fresh} ${fresh > 1 ? 'nouveaux documents' : 'nouveau document'}`
      : unsure ? `${unsure} ${unsure > 1 ? 'documents' : 'document'} DRH à vérifier` : found.size ? 'Rien de nouveau' : 'Aucun document ici';
    panel.number.textContent = fresh || (unsure ? '?' : '');
    panel.number.hidden = !fresh && !unsure;
    panel.number.className = fresh ? '' : 'unsure';
    panel.icon.title = panel.icon.ariaLabel = `MSPS helper : ${panel.count.textContent}. Ouvrir`;
    panel.places.replaceChildren(...Object.entries(LOOK).filter(([state]) => n(state)).map(([state, [word, color, background, border]]) => {
      const mark = el('i', { textContent: word });
      mark.style.cssText = `color:${color};background:${background};border-color:${border}`;
      return el('li', {}, mark, String(n(state)));
    }));
    const onDrh = onDrhSite || [...found.values()].some(f => DRH.test(new URL(f.url).hostname)), mine = onDrh && drhList();
    panel.drh.hidden = !onDrh;
    const { ok, lost } = link();
    panel.github.hidden = !(onDrh || lost || n('waiting'));
    panel.github.textContent = lost ? 'Reconnecter GitHub' : ok ? 'Actualiser les listes privées' : 'Connecter GitHub';
    panel.github.title = 'Lire les listes de l’archive DRH et de la salle d’attente avec la connexion GitHub de ce navigateur. Aucun mot de passe n’est demandé ni gardé.';
    panel.icon.classList.toggle('lost', !!lost);
    if (lost) panel.icon.title = panel.icon.ariaLabel = `GitHub est déconnecté. ${panel.icon.title}`;
    const copies = [...found].filter(([k, f]) => f.state === 'waiting' && roomList()[k]?.file).map(([k]) => roomList()[k]);
    if (!trouble) panel.note.replaceChildren(
      ...(lost ? [el('strong', { textContent: '⚠ GitHub est déconnecté.' }), ' Les dernières listes lues servent toujours. ', signIn(), ', puis « Reconnecter GitHub ». '] : []),
      mine ? `Liste DRH du ${new Date(mine.at).toLocaleDateString('fr-FR')} : ${mine.keys.size} fichiers. ` : '',
      waiting ? '' : 'Liste d’attente injoignable : un « nouveau » est peut-être déjà en attente. ',
      // private addresses: only here, in the closed panel, never in the page
      ...copies.slice(0, 5).flatMap(d => [outside(`Copie gardée : ${d.title}`, `${ROOM_REPO}/blob/main/${encodeURI(d.file)}`), ' ']));
    panel.copy.hidden = panel.next.hidden = !fresh;
    panel.site.show();
    panel.refresh();
  }

  const readLists = () => Promise.all([loadList(), loadWaiting().catch(() => null)]).then(([data, wait]) => {
    waiting = wait;
    list = { ...data, skippedSet: new Set(data.skipped) };
  });

  fixAuthLinks();
  readLists().then(() => {
    scan();
    let timer;
    new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(scan, 400); })
      .observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
  }, () => console.warn('MSPS helper: la liste du wiki est injoignable, rechargez la page plus tard.'));
})();
