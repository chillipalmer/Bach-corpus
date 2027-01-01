"""Build the Tobi's Notenarchiv layer (open tier since 2026-12-13, see sources/permissions) and its manifest.

    python scripts/tobi/make_tobi_config.py

Inputs: sources/tobi/downloads.jsonl (written by scripts/tobi/fetch.py: one row per downloaded zip).
Outputs:
- sources/manifests/tobi.jsonl: one row per extracted MusicXML file (what the pipeline reads), plus one
  row per file-set index (sets/<bwv>.json: all of a work's files in order, used to compare a whole work
  against the OMR layer, which reads a BGA section as one stream).
- tobi/tobi.yaml: pipeline config. Every catalogued work that had no transcription (acquisition_status
  "none") and has Tobi files gets one movement per Tobi file, in file order, titled as Tobi's page labels
  it. Transcription IDs come from T600001+ and stay stable between runs.
- catalogue/works.jsonl, catalogue/movements.jsonl: those works and movements.
The OMR cross-check (a Tobi file set added to each OMR movement) is wired in scripts/omr/make_omr_config.py.
Then:  bachcorpus pilot tobi/tobi.yaml --jobs 4
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/tobi"
DOWNLOADS = ROOT / "sources/tobi/downloads.jsonl"
MANIFEST = ROOT / "sources/manifests/tobi.jsonl"
CONFIG = ROOT / "tobi/tobi.yaml"
CAT = ROOT / "catalogue"
SOURCE = {"url": "https://tobis-notenarchiv.de (Bach-Archiv)",
          "commit": "http-download",
          "licence": ("Public Domain (permission from the maintainer of Tobi's Notenarchiv, 2026-12-13; "
            "any use, attribution not required)"),
          "tier": "open_core", "lineage": "tobi-capella"}


# Instrument part extracts duplicate a part of the full score in the same work (e.g. BWV_1023_Vl next to
# BWV_1023): left out everywhere. Other lettered suffixes are alternative versions (BWV_0581_alt,
# BWV_0714_Neumeister, BWV_0243_a_Es ...): kept as their own movements, but left out of the file set
# used to compare a whole work, which holds only the plain files when there are any.
PART_EXTRACT = re.compile(r"_(Vl|vl|Fl|VdG)$")
VARIANT = re.compile(r"_[A-Za-z][\w-]*$")
# BWV_0037_1, BWV_0037-1, and BWV 248's <part>-<number in the whole work>: BWV_0248-6-64
MOVEMENT_NO = re.compile(r"^BWV_(?:Anh_)?\d+[a-zA-Z]?(?:_|-(?:[1-6]-)?)(\d+)")
FILL_MARK = "Tobi's Notenarchiv adds"
STUB = "Stub: only chorale movements"
# Every file with <transpose> is converted to concert pitch. Parts where the file's own value is wrong or missing,
# as file -> {part number: semitones from written to sounding}. Each was found by testing all twelve shifts of every
# part against the notes sounding with it (docs/phase1/10-tobi-layer.md).
PART_SHIFTS = {
    "BWV_0053": {1: -3},            # bells: written D and G for B and E; the file says +4
    "BWV_0056_05": {3: -7},         # horn part doubling the soprano a fifth up; no <transpose>
    "BWV_0060_01": {1: 2},          # horn in unison with the alto's chorale, not an octave below it
    "BWV_0067_07": {3: -12},        # tenor written in a plain treble clef
    "BWV_0069_06": {4: 2},          # timpani in D; no <transpose>, unlike the trumpets
    "BWV_0195_06": {2: 0},          # timpani already at sounding pitch; the file says -5
}
# Works that are open elsewhere with only a movement or a chorale or two, and works still without a score
# (2027-01-01): each file goes to its own movement number, like the stubs.
PARTIAL = {"232", "70", "115", "153", "154", "155", "156", "164", "176", "180", "1068",
           "36a", "36c", "69a", "80a", "1046a", "1056"}


def natkey(s: str):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]


def load(name):
    return [json.loads(x) for x in (CAT / f"{name}.jsonl").read_text().splitlines()]


def save(name, rows):
    rows.sort(key=lambda r: r["id"])
    (CAT / f"{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def file_sets(parts: bool = False) -> dict[str, list[dict]]:
    """bwv -> list of {path, label, url} for each extracted MusicXML file, in natural file order."""
    rows = {}
    for x in DOWNLOADS.read_text().splitlines():
        r = json.loads(x)
        rows[r["url"]] = r
    by_bwv: dict[str, list[dict]] = {}
    for r in rows.values():
        for m in r["members"]:
            if PART_EXTRACT.search(Path(m).stem) and not parts:
                continue
            by_bwv.setdefault(r["bwv"], []).append({"path": m, "label": r["label"], "url": r["url"],
                                                    "zip_sha256": r["sha256"], "acquired_at": r["acquired_at"]})
    for v in by_bwv.values():
        v.sort(key=lambda f: natkey(Path(f["path"]).name))
    return by_bwv


def write_manifest(sets: dict[str, list[dict]]) -> set[str]:
    """Every extracted file gets a row (part extracts too: they are archived, just not used)."""
    out = []
    every = file_sets(parts=True)
    for bwv, files in sorted(sets.items(), key=lambda kv: natkey(kv[0])):
        for f in every[bwv]:
            p = RAW / f["path"]
            out.append({"source_id": "tobi", "url": f["url"], "commit": SOURCE["commit"], "path": f["path"],
                        "archive_path": str(p.relative_to(ROOT)), "sha256": sha(p), "bytes": p.stat().st_size,
                        "zip_sha256": f["zip_sha256"], "licence": SOURCE["licence"], "tier": SOURCE["tier"],
                        "bwv": bwv, "acquired_at": f["acquired_at"], "adapter": "http-index/0.1"})
        files = [f for f in files if not PART_EXTRACT.search(Path(f["path"]).stem)]
        plain = [f for f in files if not VARIANT.search(Path(f["path"]).stem)] or files
        idx = RAW / "sets" / f"{bwv}.json"
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text(json.dumps({"bwv": bwv, "files": [f"../{f['path']}" for f in plain]}, indent=1))
        out.append({"source_id": "tobi", "url": SOURCE["url"], "commit": SOURCE["commit"],
                    "path": f"sets/{bwv}.json", "archive_path": str(idx.relative_to(ROOT)), "sha256": sha(idx),
                    "bytes": idx.stat().st_size, "licence": SOURCE["licence"], "tier": SOURCE["tier"], "bwv": bwv,
                    "note": "file-set index built by scripts/tobi/make_tobi_config.py", "adapter": "http-index/0.1"})
    MANIFEST.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
    return {r["path"] for r in out}


def pitch_options(path: str) -> dict:
    shifts = PART_SHIFTS.get(Path(path).stem)
    if shifts:
        return {"sounding_pitch": True, "part_shifts": shifts}
    return {"sounding_pitch": True} if b"<transpose" in (RAW / path).read_bytes() else {}


def title_of(f: dict, n: int) -> str:
    lab = f["label"].split(" | ")[0].strip()
    lab = re.sub(r"^BWV [^/]+/\s*", "", lab).strip()
    name = Path(f["path"]).stem
    return f"{lab} [{name}]" if lab else f"Tobi file {name}"


def open_elsewhere() -> dict[str, bool]:
    """work id -> has an open, non-arrangement transcription outside the Tobi layer."""
    out: dict[str, bool] = {}
    for f in ("reports/bulk/bulk_results.json", "reports/omr/omr_results.json"):
        p = ROOT / f
        if not p.exists():
            continue
        for m in json.loads(p.read_text())["movements"]:
            w = m["movement_id"].split(".")[0]
            out[w] = out.get(w, False) or any(t.get("tier") == "open_core" and not t.get("arrangement")
                                              and t.get("source") != "tobi" for t in m["transcriptions"])
    return out


def fill_work(work, files, have_mv, movements, old_t, old_item, next_t, cfg_mvs):
    """Works that already have movements (cantatas with only their chorales; works held only in restricted
    sources): each plain, numbered Tobi file n goes to movement M<n>, as an added transcription when that
    movement exists, else as a new movement; a file without a movement number (one file for the whole work)
    becomes movement M00 "Complete work". Alternative versions and part extracts are left out."""
    used = set()
    for f in files:
        stem = Path(f["path"]).stem
        if VARIANT.search(stem):
            continue
        m = MOVEMENT_NO.match(stem)
        n = int(m.group(1)) if m else 0
        mid = f"{work['id']}.V1.M{n:02d}"
        if mid in used:  # a second file for the same number (e.g. BWV_0001_6_2): an alternative setting
            continue
        used.add(mid)
        tid = old_item.get(f["path"]) or old_t.get(mid)
        if tid is None:
            tid, next_t = f"T{next_t:06d}", next_t + 1
        title = title_of(f, n) if n else f"Complete work (one Tobi file) [{stem}]"
        cfg_mvs.append({"id": mid, "bwv": work["bwv"], "title": title, "nominal_voices": None,
                        "transcriptions": [{"id": tid, "source": "tobi", "item": f["path"],
                                            "format": "musicxml", "lineage": "tobi-capella",
                                            **pitch_options(f["path"])}]})
        if mid not in have_mv:
            movements.append({"id": mid, "version_id": f"{work['id']}.V1", "order": n, "title": title,
                              "nominal_voices": None, "other_ids": {"tobi": stem}})
            have_mv.add(mid)
    return next_t


def main():
    sets = file_sets()
    write_manifest(sets)
    old = yaml.safe_load(CONFIG.read_text()) if CONFIG.exists() else {"movements": []}
    old_t = {mv["id"]: mv["transcriptions"][0]["id"] for mv in old["movements"]}
    old_item = {mv["transcriptions"][0]["item"]: mv["transcriptions"][0]["id"] for mv in old["movements"]}
    next_t = max([int(t[1:]) for t in old_t.values()] + [600000]) + 1
    works, movements = load("works"), load("movements")
    have_mv = {mv["id"] for mv in movements}
    cfg_mvs, n_works, n_fill = [], 0, 0
    elsewhere = open_elsewhere()
    for work in works:
        files = sets.get(work["bwv"])
        if not files:
            continue
        notes = work.get("notes", "")
        ours = notes.startswith("Transcribed from Tobi's Notenarchiv")
        if work["bwv"] in PARTIAL or not (work.get("acquisition_status") == "none" or ours):
            stub = notes.startswith(STUB)
            if stub or work["bwv"] in PARTIAL or FILL_MARK in notes or not elsewhere.get(work["id"], False):
                next_t = fill_work(work, files, have_mv, movements, old_t, old_item, next_t, cfg_mvs)
                n_fill += 1
                add = (f"{FILL_MARK} the movements other sources lack (open tier, 2026-12-13); movements follow "
                       "Tobi's files.")
                if notes.startswith("Seeded"):
                    work["notes"] = ("Transcribed from Tobi's Notenarchiv, one movement per file by its number. "
                                     "Grade Unverified until checked against an independent source.")
                elif notes.startswith("Transcribed from"):
                    pass
                elif stub or notes.startswith("Pilot stub"):
                    work["notes"] = "Chorale movements from the chorale corpora. " + add
                elif FILL_MARK not in notes:
                    work["notes"] = (notes + " " + add).strip()
                work["acquisition_status"] = "complete"
            continue
        n_works += 1
        for n, f in enumerate(files, 1):
            mid = f"{work['id']}.V1.M{n:02d}"
            tid = old_t.get(mid)
            if tid is None:
                tid, next_t = f"T{next_t:06d}", next_t + 1
            title = title_of(f, n)
            cfg_mvs.append({"id": mid, "bwv": work["bwv"], "title": title, "nominal_voices": None,
                            "transcriptions": [{"id": tid, "source": "tobi", "item": f["path"],
                                                "format": "musicxml", "lineage": "tobi-capella",
                                                **pitch_options(f["path"])}]})
            if mid not in have_mv:
                movements.append({"id": mid, "version_id": f"{work['id']}.V1", "order": n, "title": title,
                                  "nominal_voices": None,
                                  "other_ids": {"tobi": Path(f["path"]).stem}})
        work["acquisition_status"] = "complete"
        work["notes"] = ("Transcribed from Tobi's Notenarchiv (open tier by permission, 2026-12-13). Movements "
                         "follow Tobi's files, so a movement may hold several numbers or an alternative version. "
                         "Grade Unverified until checked against an independent source.")
    cfg = {"version": 1,
           "description": "Tobi's Notenarchiv layer: works with no other transcription, and movements other "
                          "sources lack",
           "sources": {"tobi": SOURCE}, "movements": sorted(cfg_mvs, key=lambda x: x["id"]),
           "report_dir": "reports/tobi", "results_file": "tobi_results.json"}
    CONFIG.parent.mkdir(exist_ok=True)
    CONFIG.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    save("works", works)
    save("movements", movements)
    print(n_works, "works,", n_fill, "filled works,", len(cfg_mvs), "movements")


if __name__ == "__main__":
    main()
