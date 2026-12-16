#!/usr/bin/env python3
"""Save web pages of the catalogue as PDF (entries with `snapshot: true` and no `file`).

Some MSPS content is not a file but a web page: CAPM safety alerts, Sehati health
articles. This renders each page in headless Chromium (Playwright), hides the site's
menus, header and footer, and stores the PDF as archive/<theme>/<id>.pdf with the same
backup fields as scripts/archive_files.py (`file, size, sha256, archived`).

Usage:  python3 scripts/snapshot_pages.py [--only ID ...] [--jobs 4]
Needs:  pip install playwright && playwright install chromium (or set CHROMIUM_PATH to an existing Chrome/Chromium)
"""
import argparse, asyncio, datetime, hashlib, os, sys
from pathlib import Path

import yaml
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "documents.yml"
HIDE = """
header, footer, nav, .navbar, .menu, #menu, .header, .footer, .top-bar, .topbar, .breadcrumb,
.social, .share, .cookie, #cookie, .modal, .scroll-top, iframe, .owl-carousel, .bandeau, .Nav,
.navigation, #header, #footer { display: none !important; }
body { background: #fff !important; }
a[href]:after { content: none !important; }
"""


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


async def snap(browser, d, sem):
    async with sem:
        rel = Path("archive") / d["theme"] / f"{d['id']}.pdf"
        (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
        page = await browser.new_page(viewport={"width": 1100, "height": 1400})
        try:
            r = await page.goto(d["url"], wait_until="networkidle", timeout=90_000)
            if not r or r.status >= 400:
                raise RuntimeError(f"HTTP {r.status if r else '?'}")
            await page.add_style_tag(content=HIDE)
            await page.emulate_media(media="screen")
            await page.pdf(path=str(ROOT / rel), format="A4", print_background=True,
                           margin={"top": "12mm", "bottom": "12mm", "left": "10mm", "right": "10mm"})
        finally:
            await page.close()
        return dict(file=rel.as_posix(), size=(ROOT / rel).stat().st_size, sha256=sha256(ROOT / rel),
                    archived=datetime.date.today().isoformat())


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    data = yaml.safe_load(CAT.read_text(encoding="utf-8"))
    todo = [d for d in data["documents"] if d.get("snapshot") and not d.get("file") and not d.get("duplicate_of")
            and (not a.only or d["id"] in a.only)]
    print(f"{len(todo)} page(s) to save")
    sem = asyncio.Semaphore(a.jobs)
    ok = fail = 0
    async with async_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH") or ("/opt/pw-browsers/chromium" if Path("/opt/pw-browsers/chromium").exists() else None)
        browser = await p.chromium.launch(executable_path=exe)
        results = await asyncio.gather(*(snap(browser, d, sem) for d in todo), return_exceptions=True)
        await browser.close()
    for d, r in zip(todo, results):
        if isinstance(r, Exception):
            d["archive_error"] = str(r)[:200]; fail += 1
            print(f"ERR {d['id']}: {r}", file=sys.stderr)
        else:
            d.update(r); d.pop("archive_error", None); ok += 1
    CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(f"done: {ok} saved, {fail} failed")


if __name__ == "__main__":
    asyncio.run(main())
