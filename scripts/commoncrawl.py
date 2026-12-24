#!/usr/bin/env python3
"""Find and fetch old copies of a web page in Common Crawl, when web.archive.org does not answer.

From the cloud sandbox, web.archive.org resets the connection and index.commoncrawl.org gives no answer,
but data.commoncrawl.org serves byte ranges. That is enough: each crawl's `cluster.idx` is sorted by SURT
key, so a binary search with range requests finds the CDX block of a site, and each CDX line gives the
WARC file, offset and length of one capture (search.md, Carte Sanitaire, 2026-12-24).

  python3 scripts/commoncrawl.py lookup hits.tsv 'ma,gov,sante,cartesanitaire)/' CC-MAIN-2023-14 CC-MAIN-2021-43
  python3 scripts/commoncrawl.py fetch hits.tsv outdir/

`lookup` appends one line per capture to hits.tsv: crawl, tab, the CDX line (SURT key, timestamp, JSON).
The SURT key is the host reversed with commas, then `)` and the path, e.g. `ma,gov,sante,cartesanitaire)/fn`.
The crawl names are listed on https://data.commoncrawl.org/crawl-data/index.html.
`fetch` saves the body of every distinct HTTP 200 capture as `<timestamp>_<url>.<ext>` (ext from the
content type), skipping files already there. A page saved this way is turned into a PDF by hand
(entry with `snapshot: true`); never commit the raw HTML (CONTEXT.md §5).
"""
import gzip, json, os, re, sys, time, urllib.request, zlib

BASE = "https://data.commoncrawl.org/"
INDEX = BASE + "cc-index/collections/%s/indexes/"


def get(url, start=None, end=None, tries=5):
    for attempt in range(tries):
        try:
            headers = {"Range": f"bytes={start}-{end}"} if start is not None else {}
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                return r.read()
        except Exception as e:  # the server drops some requests: wait and retry
            err = e
            time.sleep(5 * (attempt + 1))
    raise err


def size(url):  # a one-byte range request: HEAD is refused (403) from the sandbox
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-0"}), timeout=60) as r:
        return int(r.headers["Content-Range"].rsplit("/", 1)[1])


def first_key(url, off, n):
    data = get(url, off, min(off + 16383, n - 1))
    if off > 0:
        data = data[data.find(b"\n") + 1:]
    return data.split(b"\n", 1)[0].decode("utf-8", "replace").split(" ", 1)[0]


def lookup(crawl, prefix):
    idx = INDEX % crawl + "cluster.idx"
    n = size(idx)
    lo, hi = 0, n
    while hi - lo > 65536:  # binary search on the sorted keys, 16 KB at a time
        mid = (lo + hi) // 2
        if first_key(idx, mid, n) < prefix:
            lo = mid
        else:
            hi = mid
    lines = get(idx, max(0, lo - 65536), min(n - 1, hi + 262144)).decode("utf-8", "replace").split("\n")[1:-1]
    prev, blocks = None, []
    for line in lines:
        key = line.split(" ", 1)[0]
        if key < prefix:
            prev = line
        elif key.startswith(prefix):
            blocks.append(line)
        else:
            break
    rows = []
    for block in ([prev] if prev else []) + blocks:  # the block before the first hit can hold hits too
        _, shard, off, length = block.split("\t")[:4]
        off, length = int(off), int(length)
        text = zlib.decompress(get(INDEX % crawl + shard, off, off + length - 1), 16 + zlib.MAX_WBITS)
        rows += [r for r in text.decode("utf-8", "replace").split("\n") if r.startswith(prefix)]
    return rows


def body_of(record):
    """The HTTP body of one decompressed WARC response record."""
    i = record.find(b"\r\n\r\n")
    m = re.search(rb"(?im)^content-length:\s*(\d+)", record[:i])
    http = record[i + 4:i + 4 + int(m.group(1))] if m else record[i + 4:]
    j = http.find(b"\r\n\r\n")
    head, body = http[:j].decode("latin-1").lower(), http[j + 4:]
    if "content-encoding: gzip" in head:
        try:
            body = gzip.decompress(body)
        except OSError:
            pass
    return body


def fetch(hits, outdir):
    os.makedirs(outdir, exist_ok=True)
    seen = set()
    for line in open(hits, encoding="utf-8"):
        _, rest = line.rstrip("\n").split("\t", 1)
        _, ts, js = rest.split(" ", 2)
        d = json.loads(js)
        if d.get("status") != "200" or "/robotstxt/" in d["filename"] or (d["url"], d.get("digest")) in seen:
            continue
        seen.add((d["url"], d.get("digest")))
        mime = (d.get("mime") or "") + " " + (d.get("mime-detected") or "")
        ext = next((e for e in ("pdf", "html", "json") if e in mime), "bin")
        name = ts + "_" + re.sub(r"[^A-Za-z0-9._-]+", "_", d["url"].split("://", 1)[1])[:150] + "." + ext
        path = os.path.join(outdir, name)
        if os.path.exists(path):
            continue
        off, length = int(d["offset"]), int(d["length"])
        record = zlib.decompress(get(BASE + d["filename"], off, off + length - 1), 16 + zlib.MAX_WBITS)
        open(path, "wb").write(body_of(record))
        print(name, flush=True)
        time.sleep(2)


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "lookup":
        with open(sys.argv[2], "a", encoding="utf-8") as out:
            for crawl in sys.argv[4:]:
                try:
                    rows = lookup(crawl, sys.argv[3])
                except Exception as e:
                    print(crawl, "ERROR", e, flush=True)
                    continue
                print(crawl, len(rows), flush=True)
                out.writelines(f"{crawl}\t{r}\n" for r in rows)
    elif len(sys.argv) == 4 and sys.argv[1] == "fetch":
        fetch(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
