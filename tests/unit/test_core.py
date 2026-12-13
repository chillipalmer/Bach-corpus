import json
from fractions import Fraction
from pathlib import Path

import jsonschema
import pytest

from bachcorpus.acquire import effective_tier
from bachcorpus.compare import compare
from bachcorpus.events import Event
from bachcorpus.fingerprint import intervals, melody
from bachcorpus.mscx import tpc_to_spelling
from bachcorpus.validate import validate

ROOT = Path(__file__).parents[2]


def ev(voice, onset, dur, midi, step="C", alter=0, octave=4, tie=None, seq=0):
    return Event("T", seq, voice, None, voice, "explicit", "1", 1, Fraction(onset), Fraction(dur),
                 Fraction(0), False, step=step, alter=alter, octave=octave, midi=midi, tie=tie)


@pytest.mark.parametrize("tpc,expected", [(0, ("C", 0)), (-1, ("F", 0)), (6, ("F", 1)), (-2, ("B", -1)),
                                          (5, ("B", 0)), (13, ("F", 2)), (-9, ("B", -2))])
def test_tpc(tpc, expected):
    assert tpc_to_spelling(tpc) == expected


@pytest.mark.parametrize("licence,tier", [
    ("Public Domain", "open_core"), ("CC0-1.0", "open_core"),
    ("Creative Commons Attribution-ShareAlike 3.0", "open_core"),
    ("CC BY-NC-SA 4.0", "restricted_local"), ("UNMARKED", "restricted_local"),
    ("Creative Commons Share-Alike 4.0", "restricted_local"),  # ambiguous wording: needs review
])
def test_effective_tier(licence, tier):
    assert effective_tier("open_core", licence) == tier


def test_validate_overlap_and_tie():
    events = [ev("v1", 0, "1/2", 60, seq=0), ev("v1", "1/4", "1/4", 62, step="D", seq=1),
              ev("v2", 0, "1/4", 55, step="G", octave=3, tie="start", seq=2)]
    r = validate(events, nominal_voices=2)
    assert r["overlaps"] == 1 and r["broken_ties"] == 1 and not r["ok"]


def test_compare_voice_mapping_and_unison():
    a = [ev("S", 0, "1/4", 67, step="G"), ev("A", 0, "1/4", 60), ev("S", "1/4", "1/4", 64, step="E"),
         ev("A", "1/4", "1/4", 64, step="E")]  # unison on beat 2
    b = [ev("s1v1", 0, "1/4", 67, step="G"), ev("s1v2", 0, "1/4", 60),
         ev("s1v2", "1/4", "1/4", 64, step="E"), ev("s1v1", "1/4", "1/4", 64, step="E")]
    c = compare(a, b)
    assert c["pitch_onset_agreement"] == 1.0
    assert c["voice_consistency"] == 1.0
    assert c["voice_mapping"] == {"S": "s1v1", "A": "s1v2"}


def test_compare_detects_transposition():
    a = [ev("v", i, 1, 60 + i) for i in range(5)]
    b = [ev("v", i, 1, 62 + i) for i in range(5)]
    assert compare(a, b)["transposition"] == 2


def test_fingerprint_ignores_tie_continuations():
    events = [ev("S", 0, "1/4", 60, tie="start"), ev("S", "1/4", "1/4", 60, tie="stop"),
              ev("S", "1/2", "1/4", 62, step="D")]
    assert intervals(melody(events, "S")) == (2,)


def test_catalogue_matches_schema():
    schema = json.loads((ROOT / "catalogue/schema/catalogue.schema.json").read_text())
    for name, ref in (("works", "work"), ("versions", "version"), ("movements", "movement")):
        sub = {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": f"#/$defs/{ref}"}
        for line in (ROOT / "catalogue" / f"{name}.jsonl").read_text().splitlines():
            jsonschema.validate(json.loads(line), sub)


def test_compare_tolerates_timeline_drift():
    # B has one extra quarter of rest after note 4: exact onsets fail afterwards, alignment recovers.
    pitches = [60, 64, 62, 67, 65, 59, 71, 60, 69, 66, 63, 72, 57, 61, 68, 70, 58, 74, 55, 73] * 2
    a = [ev("v", Fraction(i, 4), Fraction(1, 4), m, seq=i) for i, m in enumerate(pitches)]
    b = [ev("v", Fraction(i, 4) + (Fraction(1, 4) if i >= 4 else 0), Fraction(1, 4), m, seq=i)
         for i, m in enumerate(pitches)]
    c = compare(a, b)
    assert c["strict_agreement"] <= 0.2
    assert c["pitch_onset_agreement"] == 1.0 and c["alignment"] == "drift-tolerant" and c["drift_segments"] == 2


def test_fractional_tuplet_ratio_is_rewritten():
    from bachcorpus.m21 import _fix_fraction_tuplets
    text = "<actual-notes>2</actual-notes>\n<normal-notes>3/2</normal-notes>"
    fixed, n = _fix_fraction_tuplets(text)
    assert n == 1 and fixed == "<actual-notes>4</actual-notes>\n<normal-notes>3</normal-notes>"
