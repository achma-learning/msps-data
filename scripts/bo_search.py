#!/usr/bin/env python3
"""Bulletin Officiel Search (https://bo.ai.mmsp.gov.ma): build search links, or query the index.

The State's AI search in the Bulletin officiel. It is run by the Ministry of AI,
Digital Transition and Administrative Reform and listed on https://ai.mmsp.gov.ma/.
It indexes the **Arabic edition** of the BO page by page. On 2026-12-24 that was
7,742 issues and 392,211 pages, up to at least BO 7503 of 27 April 2026.

How the search works (read from the app's code and checked with real queries on
2026-12-24; details in search.md):

- ``q`` may be repeated, up to 12 terms of up to 256 characters each. The terms
  are joined by OR: the result is the union of the terms.
- A term of 1 or 2 words is matched exactly, as a phrase. Accents and the hamza
  are ignored. A term of 3 words or more goes to the semantic engine, which
  matches by meaning and is less reliable.
- ``filters`` is a JSON object:
  - ``text``: required words, joined by AND (an intersection);
  - ``date``: ``{"preset": "last12Months" | "last5Years" | "allDates"}`` or
    ``{"mode": "custom", "from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}``;
  - ``source``: one or more issue files, such as ``["BO_7503_Ar.pdf"]``.
- ``sort=recent`` sorts by date, newest first. Without it, results are sorted by
  relevance.
- ``page=N`` gives page N of the results, 20 per page.
- ``searched=1`` runs the search when the link is opened.
- With no ``q`` and a ``source`` filter, the link lists every page of those
  issues, in page order: a way to read an issue page by page. The index runs
  from ``BO_1_Ar.pdf`` (7 pages, dated 1 February 1913) to ``BO_7503_Ar.pdf``.
  Supplements are named like ``BO_7002-bis_Ar.pdf``.

Usage:
    python3 scripts/bo_search.py url "وزير الصحة" --recent
    python3 scripts/bo_search.py url medecin sante --must inter --from 2000-01-01 --to 2002-02-02
    python3 scripts/bo_search.py search "الأمراض العقلية" --from 1959-01-01 --to 1959-12-31
    python3 scripts/bo_search.py url --source BO_1000_Ar.pdf --source BO_1004_Ar.pdf
    python3 scripts/bo_search.py decode 'https://bo.ai.mmsp.gov.ma/?q=...&filters=...'

``url`` only prints a link to open in a browser; it makes no request. ``decode``
prints a copied link in readable form: its terms, its filters as JSON, its sort
and its page.
``search`` sends one request to the public API and prints the issue number, date
and page of each result. Use it sparingly: it is a public service. Each result
is a lead. The official copy is the BO issue itself, on sgg.gov.ma or the PDF the
app opens. Write down its number, date and page.
"""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
import uuid

SITE = "https://bo.ai.mmsp.gov.ma/"
API = "https://bo.ai.mmsp.gov.ma/api"
USECASE = "bulletinOfficiel"
MAX_TERMS, MAX_TERM_LENGTH, PAGE_SIZE = 12, 256, 20
PRESETS = ("last12Months", "last5Years", "allDates")


def check_terms(terms):
    terms = [t for t in terms if t]
    if len(terms) > MAX_TERMS:
        raise ValueError(f"at most {MAX_TERMS} terms")
    if any(len(t) > MAX_TERM_LENGTH for t in terms):
        raise ValueError(f"a term has at most {MAX_TERM_LENGTH} characters")
    return terms


def issue_file(number, bis=False):
    """The file name of one BO issue in the index, e.g. 2429 -> BO_2429_Ar.pdf."""
    return f"BO_{number}{'-bis' if bis else ''}_Ar.pdf"


def decode_url(url):
    """The search a link holds, read the way the app reads it."""
    qs = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query, keep_blank_values=True)
    try:
        filters = json.loads(qs.get("filters", ["{}"])[0])
    except ValueError:
        filters = {}
    page = qs.get("page", ["1"])[0]
    return {"terms": [t for t in qs.get("q", []) if t], "filters": filters,
            "sort": "recent" if qs.get("sort", [""])[0] == "recent" else "pertinence",
            "page": int(page) if page.isdigit() and int(page) > 0 else 1}


def ui_filters(must=(), date_from=None, date_to=None, preset=None, sources=()):
    """The ``filters`` object, in the form the app's own links use."""
    f = {}
    if date_from or date_to:
        f["date"] = {"mode": "custom", "from": date_from or "", "to": date_to or ""}
    elif preset:
        if preset not in PRESETS:
            raise ValueError(f"preset is one of {PRESETS}")
        f["date"] = {"preset": preset}
    if must:
        f["text"] = list(must)
    if sources:
        f["source"] = list(sources)
    return f


def build_url(terms, must=(), date_from=None, date_to=None, preset=None, sources=(), recent=False, page=1):
    """A link that opens the search, built as the app builds its own links."""
    params = [("q", t) for t in check_terms(terms)]
    f = ui_filters(must, date_from, date_to, preset, sources)
    if f:
        params.append(("filters", json.dumps(f, ensure_ascii=False, separators=(",", ":"))))
    if recent:
        params.append(("sort", "recent"))
    if page > 1:
        params.append(("page", str(page)))
    params.append(("searched", "1"))
    return SITE + "?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote_plus)


def api_body(terms, must=(), date_from=None, date_to=None, preset=None, sources=(), recent=False, page=1):
    """The body the app posts to /api/search. The app turns a date preset into dates before sending."""
    filters = {}
    if date_from or date_to:
        filters["date"] = {"from": date_from, "to": date_to}
    elif preset in ("last12Months", "last5Years"):
        end = time.strftime("%Y-%m-%d")
        y = int(end[:4]) - (1 if preset == "last12Months" else 5)
        filters["date"] = {"from": f"{y}{end[4:]}", "to": end}
    if sources:
        filters["source"] = list(sources)
    body = {"usecase": USECASE, "keywords": check_terms(terms), "filters": filters,
            "mandatories": list(must), "limit": PAGE_SIZE, "offset": (page - 1) * PAGE_SIZE}
    if recent:
        body["sort_by"] = "recent"
    return body


def search(body, timeout=90):
    req = urllib.request.Request(
        API + "/search", data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "X-Citizen-Session": uuid.uuid4().hex, "User-Agent": "msps-data (bo_search.py)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("url", "search", "decode"))
    ap.add_argument("terms", nargs="*", help="search terms, joined by OR (at most 12); for decode, the link")
    ap.add_argument("--must", action="append", default=[], help="required word, joined by AND; may be repeated")
    ap.add_argument("--from", dest="date_from", help="YYYY-MM-DD")
    ap.add_argument("--to", dest="date_to", help="YYYY-MM-DD")
    ap.add_argument("--preset", choices=PRESETS)
    ap.add_argument("--source", action="append", default=[], help="issue file, e.g. BO_7503_Ar.pdf")
    ap.add_argument("--recent", action="store_true", help="newest first (default: relevance)")
    ap.add_argument("--page", type=int, default=1)
    a = ap.parse_args(argv)
    if a.mode == "decode":
        print(json.dumps(decode_url(a.terms[0]), ensure_ascii=False, indent=2))
        return 0
    if not (a.terms or a.must or a.source or a.date_from or a.date_to):
        ap.error("give a term, a required word, a date or an issue (--source)")
    kw = dict(must=a.must, date_from=a.date_from, date_to=a.date_to, preset=a.preset,
              sources=a.source, recent=a.recent, page=a.page)
    if a.mode == "url":
        print(build_url(a.terms, **kw))
        return 0
    j = search(api_body(a.terms, **kw))
    r = j.get("routing") or {}
    print(f"total {j.get('total')} pages · lexical {r.get('lexical_keywords')} · semantic {r.get('semantic_queries')}"
          f" · AND {r.get('mandatories')}")
    for x in j.get("results", []):
        m = x.get("metadata", {})
        text = " ".join((x.get("text") or "").split())
        print(f"{m.get('source', '?'):<20} {m.get('date', '?')}  p. {m.get('page_number')}/{m.get('total_pages')}  {text[:90]}")
    print(build_url(a.terms, **kw))
    return 0


if __name__ == "__main__":
    sys.exit(main())
