"""Scale-up OMR (milestone M9b): homr on Bach-Gesellschaft pages from the BLB Karlsruhe copy.

    python scripts/omr/run_omr.py omr/blb_map.yaml [--only 525,526] [--dry-run]

For each work in the map: read the BLB METS record of the volume, take the pages of the mapped section,
download each page scan once (cached in data/cache/omr/blb, not committed; at most one request per 1.5 s),
crop it to the printed page (scripts/omr/prep.py) and run homr on it. Outputs:
  data/raw/omr_homr/<bwv>/p<NNN>.mxl          homr MusicXML per page (open tier, committed)
  data/raw/omr_homr/<bwv>/index.json          page order, scan ids, URLs and SHA-256, engine version
  sources/manifests/omr_homr.jsonl            one row per index.json (pipeline manifest)
  omr/blb_scans_manifest.csv                  every scan used: URL, SHA-256, bytes
Re-running skips pages already done.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import blb  # noqa: E402
import prep  # noqa: E402

CACHE = ROOT / "data/cache/omr/blb"
RAW = ROOT / "data/raw/omr_homr"
SCANS = ROOT / "omr/blb_scans_manifest.csv"
MANIFEST = ROOT / "sources/manifests/omr_homr.jsonl"
LICENCE = ("Public Domain Mark 1.0 (BGA scan, BLB Karlsruhe); OMR output by this project, "
           "CC BY-SA 4.0 as the rest of the open data")
PREP = {"crop": "largest bright region, 1% margin", "width_px": 2500, "grey": True}


def write_mxl(xml: Path, out: Path) -> None:
    container = ('<?xml version="1.0" encoding="UTF-8"?><container><rootfiles>'
                 '<rootfile full-path="score.musicxml"/></rootfiles></container>')
    tmp = out.with_suffix(".part")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/container.xml", container)
        z.write(xml, "score.musicxml")
    tmp.replace(out)


def leaf_sections(struct: dict) -> list[dict]:
    secs = struct["sections"]
    parents = {tuple(s["path"][:-1]) for s in secs}
    return [s for s in secs if tuple(s["path"]) not in parents and s["pages"]]


def run_page(img: Path, work_dir: Path) -> tuple[Path | None, str]:
    work_dir.mkdir(parents=True, exist_ok=True)
    local = work_dir / img.name
    if not local.exists():
        local.symlink_to(img.resolve())
    p = subprocess.run(["homr", local.name], cwd=work_dir, capture_output=True, text=True, timeout=1800)
    out = work_dir / f"{img.stem}.musicxml"
    log = [ln for ln in (p.stdout + p.stderr).splitlines() if "rror" in ln][-5:]
    return (out if out.exists() else None), "\n".join(log)


def scans_rows() -> dict[str, dict]:
    if not SCANS.exists():
        return {}
    return {r["page_id"]: r for r in csv.DictReader(open(SCANS, encoding="utf-8"))}


def save_scans(rows: dict[str, dict]) -> None:
    fields = ["bga", "volume_id", "page_order", "page_label", "page_id", "url", "sha256", "bytes", "licence"]
    with open(SCANS, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in sorted(rows.values(), key=lambda r: (r["bga"], int(r["page_order"]))):
            w.writerow(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map", type=Path)
    ap.add_argument("--only", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=2, help="homr processes in parallel")
    a = ap.parse_args()
    m = yaml.safe_load(a.map.read_text())
    only = set(filter(None, a.only.split(",")))
    homr_v = version("homr")
    scans = scans_rows()
    manifest = {}
    if MANIFEST.exists():
        for ln in MANIFEST.read_text().splitlines():
            r = json.loads(ln)
            manifest[r["path"]] = r
    for w in m["works"]:
        if (only and w["bwv"] not in only) or w.get("hold"):
            continue
        vol_id = str(m["volumes"][w["bga"]])
        st = blb.volume_structure(vol_id, CACHE)
        leaves = leaf_sections(st)
        sec = next(s for s in st["sections"] if s["id"] == str(w["section"]))
        by_order = {p["order"]: p for p in st["pages"]}
        # title/divider pages of a multi-part section sit in an unlabelled child section: leave them out
        blank = {o for s in st["sections"] if s["path"][:-1] == sec["path"] and not s["label"].strip()
                 for o in s["pages"]}
        sec = {**sec, "pages": [o for o in sec["pages"] if o not in blank]}
        if w.get("pages"):  # a section holding several works: the map gives this work's pages (checked by eye)
            lo, hi = w["pages"]
            sec = {**sec, "pages": [o for o in sec["pages"] if lo <= o <= hi]}
        others = [s for s in leaves if s["id"] != sec["id"] and s["path"][:len(sec["path"])] != sec["path"]]
        shared = {o for o in sec["pages"] if any(o in s["pages"] for s in others)}
        print(f"BWV {w['bwv']}: BGA {w['bga']} '{sec['label']}' pages {sec['pages'][0]}-{sec['pages'][-1]}"
              f" ({len(sec['pages'])}){' shared ' + str(sorted(shared)) if shared else ''}", flush=True)
        if a.dry_run:
            continue
        out_dir = RAW / w["bwv"]
        out_dir.mkdir(parents=True, exist_ok=True)
        pages, todo = [], []
        for o in sec["pages"]:
            pg = by_order[o]
            mxl = out_dir / f"p{o:03d}.mxl"
            url = f"{blb.BASE}/download/webcache/0/{pg['page_id']}"
            entry = {"page_order": o, "page_label": pg["label"], "page_id": pg["page_id"], "url": url,
                     "shared_with_other_section": o in shared, "file": mxl.name}
            pages.append(entry)
            if mxl.exists():
                continue
            img = blb.page_image(pg["page_id"], CACHE, "max")  # sequential: the polite rate limit applies
            clean = CACHE / "clean" / f"{pg['page_id']}.png"
            if not clean.exists():
                clean.parent.mkdir(parents=True, exist_ok=True)
                prep.crop_page(Image.open(img), PREP["width_px"]).save(clean)
            scans[pg["page_id"]] = {"bga": w["bga"], "volume_id": vol_id, "page_order": o,
                                    "page_label": pg["label"], "page_id": pg["page_id"], "url": url,
                                    "sha256": blb.sha256(img), "bytes": img.stat().st_size,
                                    "licence": st.get("licence") or ""}
            todo.append((entry, clean, mxl))
        save_scans(scans)

        def omr(job):
            entry, clean, mxl = job
            t0 = time.time()
            xml, log = run_page(clean, ROOT / "data/cache/omr/homr" / entry["page_id"])
            if xml is None:
                entry["error"] = log or "homr wrote no output"
                return f"  p{entry['page_order']} FAILED {entry['error'][:200]}"
            write_mxl(xml, mxl)
            return f"  p{entry['page_order']} ok {time.time() - t0:.0f}s"

        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            for msg in ex.map(omr, todo):
                print(msg, flush=True)
        for entry in pages:
            if not (out_dir / entry["file"]).exists():
                entry["file"] = None
            entry["scan_sha256"] = scans.get(entry["page_id"], {}).get("sha256")
        index = {"bwv": w["bwv"], "bga_volume": w["bga"], "bga_label": w["label"], "blb_volume_id": vol_id,
                 "blb_section_id": str(w["section"]), "note": w.get("note"),
                 "arrangement": bool(w.get("arrangement")),
                 "engine": f"homr {homr_v}", "preprocessing": PREP, "pages": pages,
                 "scan_licence": st.get("licence"), "scan_licence_url": st.get("licence_url")}
        idx = out_dir / "index.json"
        idx.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")
        for f in sorted(out_dir.iterdir()):  # every committed file of the work: index and page outputs
            rel = f"{w['bwv']}/{f.name}"
            prev = manifest.get(rel)
            digest = blb.sha256(f)
            if prev and prev["sha256"] == digest:
                continue
            manifest[rel] = {"source_id": "omr_homr", "url": f"{blb.BASE}/{vol_id}", "commit": f"homr-{homr_v}",
                             "path": rel, "archive_path": f.relative_to(ROOT).as_posix(),
                             "sha256": digest, "bytes": f.stat().st_size, "licence": LICENCE,
                             "tier": "open_core", "item": f"{w['bwv']}/index.json",
                             "acquired_at": datetime.now(UTC).isoformat(timespec="seconds"),
                             "adapter": "omr-blb-homr/0.1"}
        MANIFEST.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n"
                                    for r in sorted(manifest.values(), key=lambda r: r["path"])))

if __name__ == "__main__":
    main()
