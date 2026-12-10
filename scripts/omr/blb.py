"""Polite client for the BLB Karlsruhe Visual Library (Bach-Gesellschaft Ausgabe, PDM 1.0).

Uses the OAI-PMH METS records (the library's harvesting interface) and the plain download endpoints.
At most one request per 1.5 s; responses are cached under data/cache/omr/blb so nothing is fetched twice.
"""
from __future__ import annotations

import hashlib
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://digital.blb-karlsruhe.de"
UA = "bach-corpus-research/0.1 (OMR of public-domain scans; max 1 request/s)"
BGA_ROOT = "7472838"  # multivolume record "Johann Sebastian Bach's Werke" (shelfmark DonMusDr 3032)
NS = {"mets": "http://www.loc.gov/METS/", "mods": "http://www.loc.gov/mods/v3",
      "xlink": "http://www.w3.org/1999/xlink"}
GAP = 1.5
_last = [0.0]


def fetch(url: str) -> bytes:
    dt = time.time() - _last[0]
    if dt < GAP:
        time.sleep(GAP - dt)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, "code", None)
            if attempt == 5 or (code is not None and code not in (429, 500, 502, 503, 504)):
                raise
            wait = 15 * 2 ** attempt
            sys.stderr.write(f"{url}: {e}; retry in {wait}s\n")
            time.sleep(wait)
    _last[0] = time.time()
    return data


def cached(url: str, path: Path) -> bytes:
    if path.exists() and path.stat().st_size > 0:
        return path.read_bytes()
    data = fetch(url)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    return data


def mets(ident: str, cache: Path) -> ET.Element:
    url = f"{BASE}/oai/?verb=GetRecord&metadataPrefix=mets&identifier={ident}"
    return ET.fromstring(cached(url, cache / "mets" / f"{ident}.xml"))


def volume_structure(ident: str, cache: Path) -> dict:
    """Pages (id, printed label, order) and the logical sections with the pages they span."""
    root = mets(ident, cache)
    pages = {}
    for d in root.iter(f"{{{NS['mets']}}}div"):
        if d.get("TYPE") == "page":
            pid = d.get("ID")[4:]
            pages[d.get("ID")] = {"page_id": pid, "label": d.get("ORDERLABEL") or "", "order": int(d.get("ORDER"))}
    links: dict[str, list[str]] = {}
    for sm in root.iter(f"{{{NS['mets']}}}smLink"):
        links.setdefault(sm.get(f"{{{NS['xlink']}}}from"), []).append(sm.get(f"{{{NS['xlink']}}}to"))
    sections = []

    def walk(d, depth, path):
        for c in d.findall("mets:div", NS):
            lab = c.get("LABEL") or ""
            sid = c.get("ID")
            pgs = sorted((pages[p] for p in links.get(sid, []) if p in pages), key=lambda x: x["order"])
            if c.get("TYPE") not in ("multivolume_work",):
                sections.append({"id": sid[3:], "type": c.get("TYPE"), "label": lab, "depth": depth,
                                 "path": path + [lab],
                                 "pages": [p["order"] for p in pgs]})
            walk(c, depth + 1, path + ([lab] if c.get("TYPE") != "multivolume_work" else []))

    for sm in root.iter(f"{{{NS['mets']}}}structMap"):
        if sm.get("TYPE") == "LOGICAL":
            walk(sm, 0, [])
    licence = root.find(".//mods:accessCondition", NS)
    return {"id": ident, "pages": sorted(pages.values(), key=lambda x: x["order"]), "sections": sections,
            "licence": licence.text if licence is not None else None,
            "licence_url": licence.get(f"{{{NS['xlink']}}}href") if licence is not None else None}


def bga_volumes(cache: Path) -> list[dict]:
    root = mets(BGA_ROOT, cache)
    out = []
    for d in root.iter(f"{{{NS['mets']}}}div"):
        if d.get("TYPE") == "volume":
            lab = d.get("LABEL")
            m = re.match(r"(\d+)(?:,(\d+))?", lab)
            out.append({"id": d.get("ID")[3:], "label": lab,
                        "bga": m.group(1) + (f"/{m.group(2)}" if m.group(2) else "")})
    return out


def page_image(page_id: str, cache: Path, size: str = "2000") -> Path:
    """Page scan as JPEG. `size` is a webcache width (e.g. 1000, 2000) or 'max'."""
    path = cache / "pages" / f"{page_id}_{size}.jpg"
    url = f"{BASE}/download/webcache/{size}/{page_id}" if size != "max" else f"{BASE}/download/webcache/0/{page_id}"
    cached(url, path)
    return path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
