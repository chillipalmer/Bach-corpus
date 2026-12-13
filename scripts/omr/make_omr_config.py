"""Build the OMR transcription layer: omr/omr.yaml (pipeline config) and catalogue entries.

    python scripts/omr/make_omr_config.py omr/blb_map.yaml

For every work in the map with an OMR page set (data/raw/omr_homr/<bwv>/index.json, listed in
sources/manifests/omr_homr.jsonl) this adds one movement "<work>.V1.M01 Complete work (OMR page set)":
the BGA section is read as one stream; splitting it into movements is a later step. Transcription IDs
come from the range T500001+ (reserved for OMR, so they never collide with the bulk IDs) and are kept
stable between runs. Then run:  bachcorpus pilot omr/omr.yaml --jobs 4
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "omr" / "omr.yaml"
CAT = ROOT / "catalogue"
SOURCE = {"url": "https://digital.blb-karlsruhe.de (Bach-Gesellschaft Ausgabe, shelfmark DonMusDr 3032)",
          "commit": "homr-0.7.1",
          "licence": "Public Domain Mark 1.0 (scans); OMR output CC BY-SA 4.0 (this project)",
          "tier": "open_core", "lineage": "omr:homr"}
TOBI = {"url": "https://tobis-notenarchiv.de (Bach-Archiv)", "commit": "http-download",
        "licence": ("Public Domain (permission from the maintainer of Tobi's Notenarchiv, 2026-12-13; "
            "any use, attribution not required)"), "tier": "open_core",
        "lineage": "tobi-capella"}
MV_TITLE = "Complete work (OMR page set; movements not yet split)"


def load(name):
    return [json.loads(x) for x in (CAT / f"{name}.jsonl").read_text().splitlines()]


def save(name, rows):
    rows.sort(key=lambda r: r["id"])
    (CAT / f"{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def main(map_path: Path):
    m = yaml.safe_load(map_path.read_text())
    manifest = {json.loads(x)["path"] for x in (ROOT / "sources/manifests/omr_homr.jsonl").read_text().splitlines()}
    old = yaml.safe_load(CONFIG.read_text()) if CONFIG.exists() else {"movements": []}
    old_t = {mv["id"]: mv["transcriptions"][0]["id"] for mv in old["movements"]}
    next_t = max([int(t[1:]) for t in old_t.values()] + [500000]) + 1
    # Tobi's file sets (open tier) as cross-checks; IDs from T690001+ (see scripts/tobi)
    tobi_mf = ROOT / "sources/manifests/tobi.jsonl"
    tobi_sets = {json.loads(x)["path"] for x in tobi_mf.read_text().splitlines()} if tobi_mf.exists() else set()
    old_x = {mv["id"]: t["id"] for mv in old["movements"] for t in mv["transcriptions"] if t["source"] == "tobi"}
    next_x = max([int(t[1:]) for t in old_x.values()] + [690000]) + 1
    works, movements = load("works"), load("movements")
    by_bwv = {w["bwv"]: w for w in works}
    have_mv = {mv["id"] for mv in movements}
    cfg_mvs = []
    for w in m["works"]:
        rel = f"{w['bwv']}/index.json"
        if rel not in manifest:
            continue
        idx = json.loads((ROOT / "data/raw/omr_homr" / rel).read_text())
        work = by_bwv.get(w["bwv"])
        if work is None:
            sys.exit(f"BWV {w['bwv']} has no catalogue entry")
        mid = f"{work['id']}.V1.M01"
        tid = old_t.get(mid)
        if tid is None:
            tid, next_t = f"T{next_t:06d}", next_t + 1
        missing = [p["page_order"] for p in idx["pages"] if not p.get("file")]
        t = {"id": tid, "source": "omr_homr", "item": rel, "format": "omr-pages", "lineage": "omr:homr"}
        trs = [t]
        if f"sets/{w['bwv']}.json" in tobi_sets:  # independent check: Tobi's files for the work, end to end
            ttid = old_x.get(mid)
            if ttid is None:
                ttid, next_x = f"T{next_x:06d}", next_x + 1
            trs.append({"id": ttid, "source": "tobi", "item": f"sets/{w['bwv']}.json", "format": "musicxml-set",
                        "lineage": "tobi-capella"})
        cfg_mvs.append({"id": mid, "bwv": w["bwv"], "title": MV_TITLE, "nominal_voices": None,
                        "bga": {"volume": w["bga"], "section": w["label"],
                                "pages": [idx["pages"][0]["page_label"], idx["pages"][-1]["page_label"]],
                                "pages_without_output": missing},
                        "transcriptions": trs})
        if mid not in have_mv:
            movements.append({"id": mid, "version_id": f"{work['id']}.V1", "order": 1, "title": MV_TITLE,
                              "nominal_voices": None,
                              "other_ids": {"bga": f"BGA {w['bga']}: {w['label']}"}})
        if work.get("acquisition_status") == "none":
            work["acquisition_status"] = "complete"
            work["notes"] = ("Transcribed by OMR (homr) from the Bach-Gesellschaft Ausgabe, BGA "
                             f"{w['bga']}; grade Unverified until checked against an independent source."
                             + (" Bach's arrangement of another composer's concerto." if w.get("arrangement") else ""))
    cfg = {"version": 1,
           "description": "OMR layer: homr transcriptions of Bach-Gesellschaft pages (BLB Karlsruhe scans)",
           "sources": {"omr_homr": SOURCE, **({"tobi": TOBI} if tobi_sets else {})},
           "movements": sorted(cfg_mvs, key=lambda x: x["id"]),
           "report_dir": "reports/omr", "results_file": "omr_results.json"}
    CONFIG.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    save("works", works)
    save("movements", movements)
    print(len(cfg_mvs), "OMR movements")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
