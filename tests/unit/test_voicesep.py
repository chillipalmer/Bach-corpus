from fractions import Fraction

from bachcorpus.events import Event
from bachcorpus.voicesep import separate


def ev(voice, onset, dur, midi, tie=None, seq=0):
    return Event("T", seq, voice, None, voice, "ambiguous", "1", 1, Fraction(onset), Fraction(dur),
                 Fraction(0), False, step="C", alter=0, octave=4, midi=midi, tie=tie)


def test_two_crossing_free_lines_are_separated_by_register():
    # Upper line in quarters around 72, lower line in halves around 55, all engraved in ONE voice.
    evs = [ev("v1", Fraction(i, 4), Fraction(1, 4), 72 + (i % 3), seq=i) for i in range(8)]
    evs += [ev("v1", Fraction(i, 2), Fraction(1, 2), 55 - i, seq=10 + i) for i in range(4)]
    out, meta = separate(evs, 2)
    upper = {e.midi for e in out if e.voice_id == "sep1"}
    lower = {e.midi for e in out if e.voice_id == "sep2"}
    assert upper == {72, 73, 74} and lower == {55, 54, 53, 52}
    assert meta["overflow_notes"] == 0
    assert all(e.voice_source == "inferred" and "[engraved voice v1]" in e.provenance for e in out)


def test_tie_continuation_follows_head():
    evs = [ev("a", 0, Fraction(1, 2), 60, tie="start", seq=0),
           ev("a", Fraction(1, 2), Fraction(1, 4), 60, tie="stop", seq=1),
           ev("b", 0, Fraction(1, 4), 76, seq=2), ev("b", Fraction(1, 4), Fraction(1, 4), 74, seq=3),
           ev("b", Fraction(1, 2), Fraction(1, 4), 72, seq=4)]
    out, _ = separate(evs, 2)
    tied = [e for e in out if e.midi == 60]
    assert len({e.voice_id for e in tied}) == 1 and tied[0].voice_id == "sep2"


def test_overflow_is_flagged():
    evs = [ev("a", 0, 1, m, seq=i) for i, m in enumerate((60, 64, 67))]
    out, meta = separate(evs, 2)
    assert meta["overflow_notes"] == 1
    assert sum("voicesep" in w for e in out for w in e.warnings) == 1
