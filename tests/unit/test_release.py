"""Release tooling: the tier guard and the data dictionary stay in step with the data."""

import csv
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("build_release", ROOT / "scripts/release/build_release.py")
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

DICT = (ROOT / "docs/DATA_DICTIONARY.md").read_text()
DOCUMENTED = set(re.findall(r"`([A-Za-z_0-9]+)`", DICT))


def header(rel: str, delimiter: str = ",") -> list[str]:
    with open(ROOT / rel, newline="", encoding="utf-8") as fh:
        return next(csv.reader(fh, delimiter=delimiter))


def test_dictionary_documents_every_event_column():
    ev = sorted((ROOT / "data/canonical/events").glob("*.tsv"))[0]
    cols = ev.read_text().splitlines()[0].split("\t")
    assert not set(cols) - DOCUMENTED


def test_dictionary_documents_report_and_release_columns():
    for rel in ("reports/bulk/transcriptions.csv", "reports/bulk/movements.csv", "reports/bulk/coverage.csv",
                "reports/omr/omr_works.csv", "catalogue/crosswalk_chorales.csv"):
        assert not set(header(rel)) - DOCUMENTED, rel
    assert not set(br.WORK_FIELDS + br.OMR_FIELDS) - DOCUMENTED


def test_dictionary_documents_harmony_columns():
    section = DICT.split("## Harmony (")[1].split("## Raw files")[0]
    named = set(re.findall(r"`([A-Za-z_0-9]+)`", section))
    assert not set(header("data/harmony/H00001.tsv", "\t")) - named
    assert not set(header("data/harmony/index.csv") + header("data/harmony/alignments.csv")) - named


def test_guard_rejects_unlisted_or_restricted_harmony():
    assert br.guard(["data/harmony/H99999.tsv"], {}, {}, {})
    assert br.guard(["data/harmony/H00001.tsv"], {}, {}, {})  # raw file has no open manifest row
    assert br.guard(["data/harmony/H00001.tsv"], {}, {}, br.load_manifests()) == []


def test_dictionary_documents_catalogue_and_manifest_fields():
    for rel in ("catalogue/works.jsonl", "catalogue/versions.jsonl", "catalogue/movements.jsonl",
                "sources/manifests/mutopia.jsonl"):
        keys = set()
        for line in (ROOT / rel).read_text().splitlines():
            keys |= set(json.loads(line))
        assert not keys - DOCUMENTED, rel


def test_guard_rejects_restricted_material():
    cfg = {"restricted_sources": ["tobi"]}
    trans = {"T1": {"tier": "restricted_local", "source": "music21"},
             "T2": {"tier": "open_core", "source": "tobi"},
             "T3": {"tier": "open_core", "source": "sapp370"}}
    manifests = {"x": [{"archive_path": "data/raw/x/a.krn", "tier": "restricted_local", "source_id": "x",
                        "sha256": ""}]}
    files = ["data/restricted/raw/a.krn", "data/canonical/events/T1.tsv", "data/canonical/events/T2.tsv",
             "data/derived/voices_musicxml/T9.mxl", "data/raw/x/a.krn", "data/raw/y/b.krn"]
    problems = br.guard(files, cfg, trans, manifests)
    assert len(problems) == len(files)
    assert br.guard(["data/canonical/events/T3.tsv"], cfg, trans, manifests) == []


def test_repository_passes_release_guard():
    assert br.main(["--check"]) == 0
