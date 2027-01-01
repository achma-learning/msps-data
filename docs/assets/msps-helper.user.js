// ==UserScript==
// @name         MSPS helper
// @namespace    https://github.com/achma-learning/msps-data
// @version      1.3.0
// @description  Sur les sites du Ministère de la Santé (Maroc) : montre par une couleur et un mot où est déjà chaque document (wiki msps-data, archive DRH, en attente) et lesquels sont nouveaux, copie les nouveaux liens, répare les liens « auth- ».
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
   The DRH archive is private: its list is never published. « Connecter GitHub » asks github.com for it with the
   sign-in this browser already has, so there is no password or token here: anyone else gets « not found ». Or the
   owner picks its CSV files by hand. The addresses stay in the extension's storage, out of reach of the pages.
   Never write a DRH address or a token in this file: it is public. */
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
  const DRH = /(^|[.-])drh\.sante\.gov\.ma$/;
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
        return r.responseText.split('\n').filter(Boolean).map(line => JSON.parse(line).url);
      }),
    ]);
    return { page: issue.page, keys: new Set([...issue.urls, ...more].map(key)) };
  }

  /* Addresses of the files really saved, in data/fichiers.csv or data/fichiers-lies.csv of the DRH archive. */
  function savedIn(csv) {
    const rows = csv.replace(/^\ufeff/, '').split(/\r?\n/).filter(Boolean)
      .map(line => [...line.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(m => m[1]?.replace(/""/g, '"') ?? m[2]));
    const head = rows.shift() || [], state = head.indexOf('etat'), url = head.indexOf('adresse');
    return state < 0 || url < 0 ? [] : rows.filter(c => c[state] === 'ok' && /^https?:/.test(c[url])).map(c => c[url]);
  }

  /* Read only when a page has a DRH link: the list is long. */
  let drhSaved;
  const drhList = () => drhSaved ??= (v => v && { at: v.at, keys: new Set(v.keys) })(GM_getValue('drh', null));

  /* Added to the list already there: the archive only grows. Returns false if nothing was read. */
  function keepDrh(csvs) {
    const urls = csvs.flatMap(savedIn);
    if (!urls.length) return false;
    GM_setValue('drh', { at: Date.now(), keys: [...new Set([...(drhList()?.keys || []), ...urls.map(key)])] });
    drhSaved = undefined; trouble = false;
    return true;
  }

  /* The two private files, with this browser's GitHub sign-in. Rejects with 'access' (GitHub says no) or 'network'. */
  const fromGithub = () => Promise.all(DRH_FILES.map(url => new Promise((resolve, reject) => {
    const failed = () => reject('network');
    GM_xmlhttpRequest({
      method: 'GET', url, timeout: 30000, onerror: failed, ontimeout: failed,
      onload: r => (r.status === 200 && savedIn(r.responseText).length ? resolve(r.responseText) : reject(r.status >= 500 || r.status === 429 ? 'network' : 'access')),
    });
  })));

  // One color AND one word for each place, so it can be read without seeing colors: [word, text, background, border, title]
  const LOOK = {
    new: ['nouveau', '#fff', '#b3001b', '#b3001b', 'Nulle part encore : ni wiki, ni archive DRH, ni attente'],
    waiting: ['en attente', '#5c3b00', '#ffe3a3', '#c98a00', 'Déjà trouvé : attend votre coche (copie dans msps-waiting-room)'],
    known: ['wiki', '#0b5d3b', '#e3f3ea', '#0b5d3b', 'Déjà dans le wiki msps-data : ouvrir sa page'],
    drh: ['archive DRH', '#fff', '#5b3fa8', '#5b3fa8', 'Déjà dans votre archive privée drh-sante-docs'],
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

  function stateOf(k, url) {
    if (list.known[k]) return 'known';
    if (waiting?.keys.has(k)) return 'waiting';
    if (DRH.test(new URL(url).hostname)) {
      if (!drhList()) return 'unsure';
      if (drhList().keys.has(k)) return 'drh';
    }
    return list.skippedSet.has(k) ? 'skipped' : 'new';
  }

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
        const mark = badge(state, state === 'known' ? `${list.site}documents/${list.known[k]}/` : state === 'waiting' ? waiting.page : '');
        link.after(mark);
        badges.push(mark);
      }
      if (!found.has(k)) found.set(k, { state, url, title: titleOf(link, url), link });
    }
    if (found.size) draw();
  }

  function rescan() {
    badges.forEach(b => b.remove());
    badges = []; seen = new WeakSet(); jump = -1;
    found.clear();
    scan();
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

  function makePanel() {
    const host = el('div');   // on the left: the DRH userscript has its button and panel on the right
    host.style.cssText = 'all:initial;position:fixed;left:16px;bottom:16px;z-index:2147483647';
    const root = host.attachShadow({ mode: 'closed' });
    const css = new CSSStyleSheet();
    css.replaceSync(`
      div { width: 292px; box-sizing: border-box; padding: 12px 14px; border-radius: 8px; border-left: 4px solid #b3001b;
        background: #fff; color: #1d1d1d; box-shadow: 0 4px 22px rgba(0,0,0,.28); font: 14px/1.4 system-ui, sans-serif; }
      div.none { border-color: #0b5d3b; } div.unsure { border-color: #5b3fa8; }
      ul { list-style: none; margin: 8px 0 0; padding: 0; font-size: 13px; } li { margin: 4px 0; }
      li i { display: inline-block; min-width: 74px; margin-right: 8px; padding: 0 6px; border: 1px solid; border-radius: 9px; text-align: center; font: 600 11px/16px system-ui, sans-serif; }
      small:not(:empty) { margin-top: 8px; }
      button.drh { border-color: #5b3fa8; color: #5b3fa8; } button.drh.main { background: #5b3fa8; color: #fff; } button:disabled { opacity: .6; cursor: wait; }
      small a { color: #1a5fa0; }
      p { margin: 0 74px 0 0; } b { font-size: 16px; } small { display: block; color: #555; font-size: 13px; }
      button { font: inherit; cursor: pointer; margin: 10px 6px 0 0; padding: 5px 10px; border: 1px solid #b3001b; border-radius: 5px; background: #fff; color: #b3001b; }
      button.main { background: #b3001b; color: #fff; }
      button.close, button.min, a.update { position: absolute; top: 6px; right: 8px; margin: 0; padding: 2px 7px; border: 0; color: #555; font-size: 17px; }
      button.min { right: 34px; } a.update { right: 60px; padding-top: 4px; font-size: 14px; text-decoration: none; }
      button.icon { position: relative; display: block; width: 52px; height: 52px; margin: 0; padding: 5px 0 0; border: 0; border-radius: 13px;
        background: linear-gradient(#12805a, #0b5d3b); color: #fff; font: 600 11px/14px system-ui, sans-serif; text-align: center; box-shadow: 0 3px 12px rgba(0,0,0,.32); }
      button.icon svg { display: block; margin: 0 auto; }
      button.icon b { position: absolute; top: -7px; right: -7px; box-sizing: border-box; min-width: 22px; padding: 0 5px; border: 2px solid #fff; border-radius: 11px;
        background: #b3001b; font: 700 12px/18px system-ui, sans-serif; } button.icon b.unsure { background: #5b3fa8; }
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
      GM_setValue('github', { at: Date.now(), ok: !!GM_getValue('github', null)?.ok });
      try {
        keepDrh(await fromGithub());
        GM_setValue('github', { at: Date.now(), ok: true });
        rescan();
      } catch (why) {
        if (quiet) return;   // the list already there still serves
        trouble = true;
        if (why === 'access') note.replaceChildren('GitHub ne montre pas l’archive à ce navigateur. ',
          el('a', { textContent: 'Se connecter à GitHub', href: `https://github.com/login?return_to=${encodeURIComponent(DRH_REPO)}`, target: '_blank', rel: 'noopener noreferrer' }),
          ' avec le compte de l’archive, puis cliquer encore ici. Si cela ne suffit pas : « Choisir les fichiers ».');
        else note.textContent = 'GitHub ne répond pas. Réessayez plus tard, ou « Choisir les fichiers ».';
      } finally { github.disabled = false; }
    };
    github.onclick = () => connect(false);
    /* Once connected, the list is read again by itself, at most once a day, when a page has a DRH link. */
    const refresh = () => {
      const last = GM_getValue('github', null);
      if (last?.ok && Date.now() - last.at > 24 * 3600 * 1000) connect(true);
    };
    const box = el('div', {}, el('p', {}, count), places, note, copy, next, github, drh, file,
      el('button', { className: 'close', textContent: '×', title: 'Fermer', ariaLabel: 'Fermer', onclick: () => host.remove() }));
    const min = el('button', { className: 'min', textContent: '–', title: 'Réduire', ariaLabel: 'Réduire', onclick: () => fold(true) });
    // A plain link: the extension recognises a .user.js file and opens its own update page. Same sign and words as the DRH userscript.
    const version = typeof GM_info === 'undefined' ? '' : ` (version installée : ${GM_info.script.version})`;
    const update = el('a', { className: 'update', textContent: '🔼', title: `Mettre à jour le script${version}`, ariaLabel: 'Mettre à jour le script', href: UPDATE, target: '_blank', rel: 'noopener noreferrer' });
    box.append(update, min);
    /* Folded: a small icon like a phone app's, with the number of new documents. The choice is kept for the next pages. */
    const number = el('b'), icon = el('button', { className: 'icon', onclick: () => fold(false) }, bookIcon(), 'wiki', number);
    const fold = (small, click = true) => {
      box.hidden = small; icon.hidden = !small;
      if (click) { GM_setValue('small', small); (small ? icon : min).focus({ preventScroll: true }); }
    };
    fold(GM_getValue('small', false), false);
    const fresh = () => [...found.values()].filter(f => f.state === 'new');
    copy.onclick = () => {
      const part = (title, all) => (all.length ? `${title}, trouvés sur ${location.href} :\n` + all.map(f => `- ${f.title} | ${f.url}`).join('\n') + '\n' : '');
      const isDrh = f => DRH.test(new URL(f.url).hostname);
      GM_setClipboard([part('Documents absents du wiki msps-data', fresh().filter(f => !isDrh(f))),
        part('Documents absents de l’archive DRH (drh-sante-docs, jamais dans le wiki)', fresh().filter(isDrh))].filter(Boolean).join('\n'));
      copy.textContent = 'Copié';
      setTimeout(() => { copy.textContent = 'Copier les liens'; }, 1500);
    };
    next.onclick = () => {
      const all = fresh();
      jump = (jump + 1) % all.length;
      all[jump].link.scrollIntoView({ block: 'center' });
    };
    root.append(box, icon);
    document.documentElement.append(host);
    return { box, count, places, note, copy, next, github, refresh, drh, icon, number, fresh };
  }

  function draw() {
    panel ||= makePanel();
    const states = [...found.values()].map(f => f.state), n = s => states.filter(x => x === s).length;
    const fresh = n('new'), unsure = n('unsure');
    panel.box.className = fresh ? '' : unsure ? 'unsure' : 'none';
    panel.count.textContent = fresh ? `${fresh} ${fresh > 1 ? 'nouveaux documents' : 'nouveau document'}`
      : unsure ? `${unsure} ${unsure > 1 ? 'documents' : 'document'} DRH à vérifier` : 'Rien de nouveau';
    panel.number.textContent = fresh || (unsure ? '?' : '');
    panel.number.hidden = !fresh && !unsure;
    panel.number.className = fresh ? '' : 'unsure';
    panel.icon.title = panel.icon.ariaLabel = `MSPS helper : ${panel.count.textContent}. Ouvrir`;
    panel.places.replaceChildren(...Object.entries(LOOK).filter(([state]) => n(state)).map(([state, [word, color, background, border]]) => {
      const mark = el('i', { textContent: word });
      mark.style.cssText = `color:${color};background:${background};border-color:${border}`;
      return el('li', {}, mark, String(n(state)));
    }));
    const onDrh = [...found.values()].some(f => DRH.test(new URL(f.url).hostname)), mine = onDrh && drhList();
    panel.github.hidden = panel.drh.hidden = !onDrh;
    const connected = GM_getValue('github', null)?.ok;
    panel.github.textContent = connected ? 'Actualiser la liste DRH' : 'Connecter GitHub';
    panel.github.title = connected ? 'Relire la liste de l’archive privée, avec votre connexion GitHub' : 'Lire la liste de l’archive privée avec la connexion GitHub de ce navigateur. Aucun mot de passe n’est demandé ni gardé.';
    if (!trouble) panel.note.textContent = [mine && `Liste DRH du ${new Date(mine.at).toLocaleDateString('fr-FR')} : ${mine.keys.size} fichiers.`,
      !waiting && 'Liste d’attente injoignable : un « nouveau » est peut-être déjà en attente.'].filter(Boolean).join(' ');
    panel.copy.hidden = panel.next.hidden = !fresh;
    if (onDrh) panel.refresh();
  }

  fixAuthLinks();
  Promise.all([loadList(), loadWaiting().catch(() => null)]).then(([data, wait]) => {
    waiting = wait;
    list = { ...data, skippedSet: new Set(data.skipped) };
    scan();
    let timer;
    new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(scan, 400); })
      .observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
  }, () => console.warn('MSPS helper: la liste du wiki est injoignable, rechargez la page plus tard.'));
})();
