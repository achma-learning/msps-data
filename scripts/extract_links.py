#!/usr/bin/env python3
"""Extract document links from a saved sante.gov.ma HTML page.

Usage: python3 scripts/extract_links.py page.html --source "Guides & Manuels" --page-url URL >> out.jsonl

- Strips the buggy "auth-" host prefix (same fix as the Greasyfork userscript 569861).
- Resolves relative links against https://www.sante.gov.ma.
- Guesses the release year from /Documents/YYYY/ in the URL (fallback: 4-digit year in title).
"""
import argparse, html, json, re, sys
from urllib.parse import urljoin, unquote, quote

BASE = "https://www.sante.gov.ma/"
DOC_EXT = re.compile(r"\.(pdf|docx?|pptx?|xlsx?|png|jpe?g)(\?|$)", re.I)

def fix_auth(url: str) -> str:
    # https://auth-www.sante.gov.ma/... -> https://www.sante.gov.ma/...
    return re.sub(r"^(https?://)auth-", r"\1", url, flags=re.I)

def clean_title(raw: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    t = t.replace("​", "")
    t = re.sub(r"^\s*==>\s*", "", t)          # SharePoint list bullet
    t = re.sub(r"^Plan d'\s*", "", t)          # copy-paste leftover on the site
    return re.sub(r"\s+", " ", t).strip()

def year_of(url: str, title: str):
    m = re.search(r"/(?:Documents|PublishingImages)/(?:[^/]*/)?(20\d\d|19\d\d)/", unquote(url))
    if m:
        return int(m.group(1))
    m = re.findall(r"(?<!\d)(20[0-3]\d|19\d\d)(?!\d)", title + " " + unquote(url.rsplit("/", 1)[-1]))
    return int(m[-1]) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html_file")
    ap.add_argument("--source", required=True)
    ap.add_argument("--page-url", required=True)
    a = ap.parse_args()
    text = open(a.html_file, encoding="utf-8", errors="ignore").read()
    seen = set()
    for href, inner in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', text, re.S):
        url = fix_auth(urljoin(BASE, html.unescape(href).strip()))
        url = re.sub(r"\?csf=1.*$", "", url)  # SharePoint share-tracking params
        url = quote(unquote(url), safe=":/()',&=+$!*@;~")  # one consistent %-encoding (spaces, accents)
        if not DOC_EXT.search(url) or "sante.gov.ma" not in url or url in seen:
            continue
        seen.add(url)
        title = clean_title(inner) or unquote(url.rsplit("/", 1)[-1]).rsplit(".", 1)[0]
        print(json.dumps({"title": title, "url": url, "year": year_of(url, title),
                          "source": a.source, "source_page": a.page_url}, ensure_ascii=False))

if __name__ == "__main__":
    main()
