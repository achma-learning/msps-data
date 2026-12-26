"""One spelling per address, so the same file is never taken for a new one.

The ministry's sites write one address in several ways: `auth-www.` or `www.`, %20 or a space, `é` as one
character or as `e` + accent, capitals or not. `key()` gives them all the same key. The userscript
docs/assets/msps-helper.user.js holds the same function in JavaScript; tests/test_urlkey.py checks that both agree.
"""
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SKIPPED = ROOT / "data" / "sharepoint_skipped.txt"


def key(url):
    """`host/path` in lower case, without scheme, `auth-`, `www.`, `#…` or a final slash. The query is kept,
    except SharePoint's `?csf=1…`, because some sites name the file there (`?page_id=148`)."""
    p = urlsplit((url or "").strip())
    host = p.netloc.lower().removeprefix("auth-").removeprefix("www.")
    query = "" if p.query.startswith("csf=1") else p.query
    path = unicodedata.normalize("NFC", unquote(p.path)).lower().rstrip("/")
    return host + path + (f"?{unquote(query).lower()}" if query else "")


def catalogue_keys(docs):
    """key -> id of the entry, for every official address and every mirror. A merged duplicate points to the kept entry."""
    out = {}
    for d in docs:
        for u in [d.get("url")] + [m["url"] for m in d.get("mirrors") or []]:
            if u:
                out.setdefault(key(u), d.get("duplicate_of") or d["id"])
    return out


def skipped_keys(path=SKIPPED):
    """Files reviewed and left out on purpose (`url | reason` lines)."""
    if not path.exists():
        return set()
    return {key(l.split(" | ")[0]) for l in path.read_text(encoding="utf-8").splitlines() if l.startswith("http")}
