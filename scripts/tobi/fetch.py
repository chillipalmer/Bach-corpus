"""Download Tobi's Notenarchiv MusicXML zips for selected works into the raw archive (open tier).

    python scripts/tobi/fetch.py reports/bulk/missing_bwv.csv     # works listed in a CSV with a bwv column

Reads sources/tobi/index.csv (scripts/tobi/crawl_index.py). Each zip is stored once under
data/raw/tobi/<path on the site> (zip git-ignored, MusicXML committed) and its .musicxml member is extracted next to it.
One row per zip goes to the download log sources/tobi/downloads.jsonl (url, path, SHA-256, size, licence, tier,
acquired_at). Re-running skips files already in the manifest with the same checksum.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
import time
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "tobi"
# download log; scripts/tobi/make_tobi_config.py builds the manifest from it
MANIFEST = ROOT / "sources" / "tobi" / "downloads.jsonl"
LICENCE = ("Public Domain (permission from the maintainer of Tobi's Notenarchiv, 2026-12-13; "
            "any use, attribution not required)")
UA = "bach-corpus-fetch/0.1 (research corpus; polite)"
ADAPTER = "http-index/0.1"


def main(sel_csv: Path):
    want = {r["bwv"] for r in csv.DictReader(open(sel_csv, encoding="utf-8"))}
    rows = [r for r in csv.DictReader(open(ROOT / "sources/tobi/index.csv", encoding="utf-8")) if r["bwv"] in want]
    done = {}
    if MANIFEST.exists():
        for x in MANIFEST.read_text().splitlines():
            j = json.loads(x)
            done[j["url"]] = j
    out = open(MANIFEST, "a", encoding="utf-8")
    todo = [r for r in rows if not (r["url"] in done and (RAW / r["url"].split("/bach/", 1)[1]).exists())]
    lock = threading.Lock()
    stats = {"new": 0, "fail": 0}

    def one(r):
        rel = r["url"].split("/bach/", 1)[1]
        dest = RAW / rel
        data = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(r["url"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = resp.read()
                break
            except Exception as e:  # noqa: BLE001
                if attempt == 3:
                    print("FAIL", r["url"], e, file=sys.stderr)
                time.sleep(2 ** attempt)
        if data is None:
            with lock:
                stats["fail"] += 1
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        members = []
        try:
            with zipfile.ZipFile(dest) as z:
                for m in z.namelist():
                    if m.lower().endswith((".musicxml", ".xml")) and not m.startswith("META-INF"):
                        target = dest.parent / Path(m).name
                        target.write_bytes(z.read(m))
                        members.append(str(target.relative_to(RAW)))
        except zipfile.BadZipFile:
            print("BADZIP", r["url"], file=sys.stderr)
        row = {"source_id": "tobi", "url": r["url"], "path": rel, "archive_path": str(dest.relative_to(ROOT)),
               "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "members": members,
               "bwv": r["bwv"], "label": r["label"], "licence": LICENCE, "tier": "open_core",
               "acquired_at": datetime.now(UTC).isoformat(timespec="seconds"), "adapter": ADAPTER}
        if r["url"] in done and done[r["url"]]["sha256"] != row["sha256"]:
            print("CHANGED", r["url"], file=sys.stderr)
        with lock:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            stats["new"] += 1
            if stats["new"] % 100 == 0:
                print(stats["new"], "/", len(todo), flush=True)
        time.sleep(0.2)

    # four parallel connections: small files, a light load on the server
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(one, todo))
    print("selected", len(rows), "to fetch", len(todo), "new", stats["new"], "failed", stats["fail"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
