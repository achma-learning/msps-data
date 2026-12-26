// ==UserScript==
// @name         MSPS helper
// @namespace    https://github.com/achma-learning/msps-data
// @version      1.0.0
// @description  Sur les sites du Ministère de la Santé (Maroc) : montre quels documents sont déjà dans le wiki msps-data et lesquels sont nouveaux, copie les nouveaux liens, répare les liens « auth- ».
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
// @grant        GM_xmlhttpRequest
// @grant        GM_getValue
// @grant        GM_setValue
// @grant        GM_setClipboard
// @run-at       document-idle
// @noframes
// ==/UserScript==

/* The only request goes to the wiki, for its list of known addresses (adresses.json, built by
   hooks/generate_pages.py). Nothing about the pages you visit is sent anywhere. */
(() => {
  'use strict';

  const LIST = 'https://achma-learning.github.io/msps-data/adresses.json';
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

  function loadList() {
    const saved = GM_getValue('list', null);
    if (saved && Date.now() - saved.at < MAX_AGE) return Promise.resolve(saved.data);
    return new Promise((resolve, reject) => {
      const failed = () => (saved ? resolve(saved.data) : reject());
      GM_xmlhttpRequest({
        method: 'GET', url: LIST, timeout: 20000, onerror: failed, ontimeout: failed,
        onload: r => {
          try {
            const data = JSON.parse(r.responseText);
            if (!data.known) throw 0;
            GM_setValue('list', { at: Date.now(), data });
            resolve(data);
          } catch { failed(); }
        },
      });
    });
  }

  const LOOK = {
    new: ['nouveau', '#fff', '#b3001b', 'Pas encore dans le wiki msps-data'],
    known: ['wiki', '#0b5d3b', '#e3f3ea', 'Déjà dans le wiki : ouvrir sa page'],
    skipped: ['écarté', '#444', '#e8e8e8', 'Déjà vu, laissé hors du wiki'],
  };

  function badge(state, page) {
    const [text, color, background, title] = LOOK[state];
    const node = el(page ? 'a' : 'span', { textContent: text, title });
    if (page) Object.assign(node, { href: page, target: '_blank', rel: 'noopener' });
    node.style.cssText = `all:initial;display:inline-block;margin:0 6px;padding:1px 7px;border-radius:9px;vertical-align:middle;` +
      `font:600 11px/16px system-ui,sans-serif;color:${color};background:${background};${page ? 'cursor:pointer;' : ''}`;
    return node;
  }

  const titleOf = (link, url) => {
    const text = link.textContent.replace(/[\s\u200b]+/g, ' ').replace(/^[ =>-]+/, '').trim();
    return text.length > 8 ? text : decodeURI(url).split('/').pop();
  };

  const seen = new WeakSet(), found = new Map();   // key -> { state, url, title, link }
  let list, panel, jump = -1;

  function scan() {
    fixAuthLinks();
    for (const link of document.querySelectorAll('a[href], area[href]')) {
      if (seen.has(link)) continue;
      const url = documentOf(link);
      if (!url) continue;
      seen.add(link);
      const k = key(url), id = list.known[k];
      const state = id ? 'known' : list.skippedSet.has(k) ? 'skipped' : 'new';
      if (link.tagName === 'A') link.after(badge(state, id && `${list.site}documents/${id}/`));
      if (!found.has(k)) found.set(k, { state, url, title: titleOf(link, url), link });
    }
    if (found.size) draw();
  }

  function makePanel() {
    const host = el('div');
    host.style.cssText = 'all:initial;position:fixed;right:16px;bottom:16px;z-index:2147483647';
    const root = host.attachShadow({ mode: 'closed' });
    const css = new CSSStyleSheet();
    css.replaceSync(`
      div { width: 250px; box-sizing: border-box; padding: 12px 14px; border-radius: 8px; border-left: 4px solid #b3001b;
        background: #fff; color: #1d1d1d; box-shadow: 0 4px 22px rgba(0,0,0,.28); font: 14px/1.4 system-ui, sans-serif; }
      div.none { border-color: #0b5d3b; }
      p { margin: 0 24px 0 0; } b { font-size: 16px; } small { display: block; color: #555; font-size: 13px; }
      button { font: inherit; cursor: pointer; margin: 10px 6px 0 0; padding: 5px 10px; border: 1px solid #b3001b; border-radius: 5px; background: #fff; color: #b3001b; }
      button.main { background: #b3001b; color: #fff; }
      button.close { position: absolute; top: 6px; right: 8px; margin: 0; padding: 2px 7px; border: 0; color: #555; font-size: 17px; }
      button:focus-visible { outline: 2px solid #1a6fb5; outline-offset: 2px; }
      [hidden] { display: none; }`);
    root.adoptedStyleSheets = [css];
    const count = el('b'), rest = el('small');
    const copy = el('button', { className: 'main', textContent: 'Copier les liens' });
    const next = el('button', { textContent: 'Voir' });
    const box = el('div', {}, el('p', {}, count, rest), copy, next,
      el('button', { className: 'close', textContent: '×', title: 'Fermer', ariaLabel: 'Fermer', onclick: () => host.remove() }));
    const fresh = () => [...found.values()].filter(f => f.state === 'new');
    copy.onclick = () => {
      GM_setClipboard(`Documents absents du wiki msps-data, trouvés sur ${location.href} :\n` +
        fresh().map(f => `- ${f.title} | ${f.url}`).join('\n') + '\n');
      copy.textContent = 'Copié';
      setTimeout(() => { copy.textContent = 'Copier les liens'; }, 1500);
    };
    next.onclick = () => {
      const all = fresh();
      jump = (jump + 1) % all.length;
      all[jump].link.scrollIntoView({ block: 'center' });
    };
    root.append(box);
    document.documentElement.append(host);
    return { box, count, rest, copy, next, fresh };
  }

  function draw() {
    panel ||= makePanel();
    const states = [...found.values()].map(f => f.state), n = s => states.filter(x => x === s).length;
    const fresh = n('new');
    panel.box.className = fresh ? '' : 'none';
    panel.count.textContent = fresh ? `${fresh} ${fresh > 1 ? 'nouveaux documents' : 'nouveau document'}` : 'Rien de nouveau';
    panel.rest.textContent = `${n('known')} déjà dans le wiki` + (n('skipped') ? `, ${n('skipped')} écarté(s)` : '');
    panel.copy.hidden = panel.next.hidden = !fresh;
  }

  fixAuthLinks();
  loadList().then(data => {
    list = { ...data, skippedSet: new Set(data.skipped) };
    scan();
    let timer;
    new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(scan, 400); })
      .observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
  }, () => console.warn('MSPS helper: la liste du wiki est injoignable, rechargez la page plus tard.'));
})();
