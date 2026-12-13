"""Index Tobi's Notenarchiv (tobis-notenarchiv.de) Bach archive: one row per MusicXML zip.

    python scripts/tobi/crawl_index.py            # writes sources/tobi/index.csv

Walks the WordPress pages under /wp/bach-archiv/ (index pages only, no score downloads) and records,
for every table row with an "XML" link, the zip URL, the BWV number taken from the file name, and the
row label (movement number and title as Tobi's page gives them). One zip can serve several rows
(e.g. BWV_0001_3_4.zip for movements 3 and 4); those labels are joined with " | ".
Licence: published as CC BY-NC-SA 4.0; the maintainer allowed this project any use without attribution
(2026-12-13, sources/permissions/2026-12-13-tobi.md), so open tier.
"""
from __future__ import annotations

import csv
import html
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
START = "https://tobis-notenarchiv.de/wp/bach-archiv/"
OUT = ROOT / "sources" / "tobi" / "index.csv"
UA = "bach-corpus-indexer/0.1 (research corpus; polite crawl)"
FILE_RE = re.compile(r"BWV_(Anh_)?0*(\d+[a-zA-Z]?)")


def get(url: str) -> str:
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                print("FAIL", url, e, file=sys.stderr)
                return ""
            time.sleep(2 ** attempt)
    return ""


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_content = 0
        self.links: list[str] = []
        self.rows: list[tuple[str, list[str]]] = []
        self.heading = ""
        self._h = None
        self._cell = None
        self._cells: list[str] = []
        self._hrefs: list[str] = []
        self._in_tr = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "div" and "entry-content" in (a.get("class") or ""):
            self.in_content = 1
        elif tag == "div" and self.in_content:
            self.in_content += 1
        if not self.in_content:
            return
        if tag in ("h2", "h3", "h4"):
            self._h = ""
        elif tag == "br":
            if self._h is not None:
                self._h += " / "
            if self._cell is not None:
                self._cell += " / "
        elif tag == "tr":
            self._in_tr, self._cells, self._hrefs = True, [], []
        elif tag == "td" and self._in_tr:
            self._cell = ""
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if self._in_tr:
                self._hrefs.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "div" and self.in_content:
            self.in_content -= 1
        if tag in ("h2", "h3", "h4") and self._h is not None:
            self.heading, self._h = " ".join(self._h.split()), None
        elif tag == "td" and self._cell is not None:
            self._cells.append(" ".join(self._cell.split()))
            self._cell = None
        elif tag == "tr" and self._in_tr:
            self._in_tr = False
            label = self._cells[0] if self._cells else ""
            self.rows.append((self.heading, label, list(self._hrefs)))

    def handle_data(self, data):
        if self._h is not None:
            self._h += data
        if self._cell is not None:
            self._cell += data


def norm(u: str) -> str:
    return u.strip("\"' ").split("#")[0].replace("http://", "https://").replace("://www.", "://")


def main():
    queue, seen, rows = [START], set(), {}
    while queue:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        p = Page()
        p.feed(get(url))
        for h in p.links:
            h = norm(h)
            if h.startswith(START) and "/en/" not in h and h not in seen:
                queue.append(h)
        for heading, label, hrefs in p.rows:
            for h in hrefs:
                h = norm(h)
                if not h.lower().endswith(".zip"):
                    continue
                stem = h.rsplit("/", 1)[1][:-4]
                m = FILE_RE.search(stem)
                if not m:
                    continue
                bwv = ("Anh." if m.group(1) else "") + m.group(2)
                r = rows.setdefault(h, {"bwv": bwv, "stem": stem, "url": h, "labels": [], "heading": heading,
                                        "page": url})
                lab = html.unescape(label)
                if lab and lab not in r["labels"]:
                    r["labels"].append(lab)
        time.sleep(0.3)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["bwv", "stem", "url", "label", "heading", "page"])
        for r in sorted(rows.values(), key=lambda r: r["url"]):
            w.writerow([r["bwv"], r["stem"], r["url"], " | ".join(r["labels"]), r["heading"], r["page"]])
    print(len(seen), "pages,", len(rows), "zips ->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
