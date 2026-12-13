"""Repository rules that CI enforces on every push."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [ROOT / p for p in out.splitlines()]


def manifest_rows():
    rows = []
    for mf in (ROOT / "sources/manifests").glob("*.jsonl"):
        rows += [json.loads(x) for x in mf.read_text().splitlines()]
    return rows


def test_no_restricted_data_tracked():
    bad = [p for p in tracked_files() if "data/restricted" in p.as_posix() or "data/cache" in p.as_posix()]
    assert not bad, bad
    restricted_paths = {r["archive_path"] for r in manifest_rows() if r["tier"] != "open_core"}
    tracked = {p.relative_to(ROOT).as_posix() for p in tracked_files()}
    assert not restricted_paths & tracked


def test_tracked_raw_files_match_manifest_checksums():
    rows = {r["archive_path"]: r for r in manifest_rows()}
    for p in tracked_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("data/raw/"):
            assert rel in rows, f"{rel} has no manifest entry"
            assert rows[rel]["tier"] == "open_core"
            assert hashlib.sha256(p.read_bytes()).hexdigest() == rows[rel]["sha256"], rel


def test_derived_open_outputs_only_from_open_transcriptions():
    tiers = {}
    for res in (ROOT / "reports/pilot/pilot_results.json", ROOT / "reports/bulk/bulk_results.json",
                ROOT / "reports/omr/omr_results.json",  # OMR layer: its own transcription ids (T5xxxxx)
                ROOT / "reports/tobi/tobi_results.json"):  # Tobi layer (T6xxxxx)
        if res.exists():  # the bulk run (later) overrides the pilot run
            tiers.update({t["id"]: t.get("tier") for m in json.loads(res.read_text())["movements"]
                          for t in m["transcriptions"]})
    for p in tracked_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("data/canonical/", "data/derived/")):
            tid = p.name.split(".")[0]
            assert tiers.get(tid) == "open_core", rel
