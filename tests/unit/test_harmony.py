"""Harmony layer: RomanText parsing, placement on the score, the alignment check, and the released files."""

import csv
from fractions import Fraction as F
from pathlib import Path

import pytest

from bachcorpus.events import Event, midi_from_spelling, read_events
from bachcorpus.harmony import (
    FIELDS,
    BarMap,
    align,
    beat_fraction,
    beat_length,
    fit_elsewhere,
    normalise,
    parse_romantext,
    parse_time_sig,
    place,
    spell,
)

ROOT = Path(__file__).parents[2]
TRIADS = {"C": "CEG", "F": "FAC", "G": "GBD", "D": "DFA", "A": "ACE", "E": "EGB"}


def score(bars, first_label=1):
    """One bar per string; one triad per crotchet. A lower-case first letter means an unnumbered bar."""
    ev, t, label = [], F(0), first_label
    for i, bar in enumerate(bars):
        numbered, chords = bar[0].isupper(), bar.upper()
        for k, ch in enumerate(chords):
            for v, step in enumerate(TRIADS[ch]):
                ev.append(Event("T1", len(ev), "p", None, f"v{v}", "explicit", str(label) if numbered else None, i,
                                t + F(k, 4), F(1, 4), F(k, 4), False, step=step, alter=0, octave=4,
                                midi=midi_from_spelling(step, 0, 4)))
        t += F(len(chords), 4)
        label += numbered
    return ev


def test_parse_keys_pivots_phrases_variants_and_copies():
    h, meta = parse_romantext(
        "Composer: X\nAnalyst: Y\nTime Signature: 4/4\nNote: n\nm0 b4 C: I\nm1 V6/5 b2.5 vi G: ii || b3 V\n"
        "m1var1 IV\nm2 = m1\nm3 vii/o7 :||\n????\n")
    assert [(x.measure, x.beat, x.variant, x.key, x.written) for x in h] == [
        (0, "4", 0, "C", "I"), (1, "1", 0, "C", "V6/5"), (1, "2.5", 0, "C", "vi"), (1, "2.5", 0, "G", "ii"),
        (1, "3", 0, "G", "V"), (1, "1", 1, "C", "IV"), (2, "1", 0, "C", "V6/5"), (2, "2.5", 0, "C", "vi"),
        (2, "2.5", 0, "G", "ii"), (2, "3", 0, "G", "V"), (3, "1", 0, "G", "vii/o7")]
    assert [x.is_pivot for x in h[:5]] == [False, False, False, True, False]
    assert h[3].phrase_end and h[-1].phrase_end and not h[4].phrase_end
    assert meta["header"]["analyst"] == "Y" and len(meta["warnings"]) == 1


def test_beats():
    assert beat_fraction("2.66") == F(8, 3) and beat_fraction("1.75") == F(7, 4)
    assert beat_length(parse_time_sig("6/8")) == F(3, 8) and beat_length(parse_time_sig("3/8")) == F(3, 8)
    assert beat_length(parse_time_sig("Slow 3/8")) == F(1, 8) and beat_length(parse_time_sig("3/2")) == F(1, 2)


def test_spelling():
    assert normalise("vii/o4/3/V") == "viiø43/V"
    s = spell("V6/5/V", "Bb")
    assert (s["root"], s["bass"], s["applied_to"], s["inversion"]) == ("C", "E", "V", 1)
    assert spell("i", "b")["chord_tones"] == ["B", "D", "F#"]
    assert spell("I", "bb".capitalize())["root"] == "Bb"


def test_pickup_and_split_bar_keep_printed_numbers():
    ev = score(["g", "CFGC", "FGC", "g", "CFGC"])  # pickup; bar 2 split 3+1 at a repeat; bar 3
    h, _ = parse_romantext("m0 b4 C: V\nm1 I b2 IV b3 V b4 I\nm2 IV b2 V b3 I || b4 V\nm3 I b2 IV b3 V b4 I")
    placed, r = align(h, ev)
    assert r["status"] == "aligned" and r["method"] == "bar-numbers" and r["fit"] == 1
    assert [x.onset for x in placed] == [F(i, 4) for i in range(13)]
    assert placed[8].measure_index == 3 and sum(x.duration for x in placed) == F(13, 4)


def test_written_out_repeat_is_skipped():
    a, b = ["CFGC", "DADA"], ["EAEA", "FDGC", "CGCG", "AEAE"]
    ev = score(a + a + b)
    h, _ = parse_romantext("m1 C: I b2 IV b3 V b4 I\nm2 ii b2 vi b3 ii b4 vi\nm3 iii b2 vi b3 iii b4 vi\n"
                           "m4 IV b2 ii b3 V b4 I\nm5 I b2 V b3 I b4 V\nm6 vi b2 iii b3 vi b4 iii")
    placed, r = align(h, ev)
    assert r["method"] == "realigned" and r["status"] == "aligned" and r["fit"] == 1
    assert [placed[i].onset for i in (0, 4, 8)] == [0, 1, 4]
    assert placed[7].duration == F(1, 4)  # the skipped repeat is not given to the last chord before it


def test_misplaced_analysis_is_not_called_aligned_by_number():
    ev = score(["CFGC", "DADA", "EAEA", "FDGC"])
    h, _ = parse_romantext("m2 C: I b2 IV b3 V b4 I\nm3 ii b2 vi b3 ii b4 vi\nm4 iii b2 vi b3 iii b4 vi")
    placed, r = align(h, ev)
    assert r["method"] == "realigned" and placed[0].onset == 0


def test_fit_elsewhere_finds_offset_and_transposition():
    ev = score(["CFGC", "DADA", "EAEA"])
    h, _ = parse_romantext("m1 C: I b2 IV b3 V b4 I\nm2 ii b2 vi b3 ii b4 vi\nm3 iii b2 vi b3 iii b4 vi")
    placed, _ = place(h, BarMap(ev))
    for e in ev:
        e.onset += F(1, 4)
        e.midi += 2
    r = fit_elsewhere(placed, ev, 1.0)
    assert (r["offset"], r["transposition"], r["usable"]) == (F(1, 4), 2, True)


# --------------------------------------------------------------------------- released files

INDEX = list(csv.DictReader(open(ROOT / "data/harmony/index.csv", encoding="utf-8")))


def test_index_matches_files_and_catalogue():
    ids = [r["harmony_id"] for r in INDEX]
    assert len(ids) == len(set(ids)) == 504
    assert {p.stem for p in (ROOT / "data/harmony").glob("H*.tsv")} == set(ids)
    movements = {x.split('"')[3] for x in (ROOT / "catalogue/movements.jsonl").read_text().splitlines()}
    for r in INDEX:
        assert r["tier"] == "open_core" and r["attribution"] and r["licence"]
        assert r["status"] == "aligned"
        assert not r["movement_id"] or r["movement_id"] in movements


@pytest.mark.parametrize("hid", ["H00001", "H00121", "H01001", "H02001", "H02207", "H03001"])
def test_released_onsets_match_the_event_table(hid):
    ref = next(r for r in INDEX if r["harmony_id"] == hid)["reference_transcription"]
    events = read_events(ROOT / f"data/canonical/events/{ref}.tsv")
    bars = {e.measure_index: e.onset - e.metric_position for e in events}
    with open(ROOT / f"data/harmony/{hid}.tsv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    assert list(rows[0]) == FIELDS
    for r in rows:
        assert F(r["onset"]) == bars[int(r["measure_index"])] + F(r["metric_position"])
        assert F(r["duration"]) > 0


def test_moved_chorales_share_a_movement_with_the_cantata_file():
    import yaml

    movement = {}
    for cfg in ("bulk/bulk.yaml", "tobi/tobi.yaml"):
        loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
        for mv in yaml.load((ROOT / cfg).read_text(), Loader=loader)["movements"]:
            for t in mv["transcriptions"]:
                movement[t["id"]] = mv["id"]
    # Sapp chorale transcription -> the same chorale in Tobi's cantata
    for chorale, mid in {"T000248": "W00090.V1.M04", "T000352": "W00090.V1.M04", "T000336": "W00109.V1.M06",
                         "T000185": "W00081.V1.M07", "T000486": "W00081.V1.M01", "T000182": "W00700.V1.M05",
                         "T000351": "W00214.V1.M06"}.items():
        assert movement[chorale] == mid
