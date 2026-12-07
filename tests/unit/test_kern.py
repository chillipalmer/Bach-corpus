from fractions import Fraction
from pathlib import Path

from bachcorpus.kern import parse_kern, parse_pitch, parse_recip

FIX = Path(__file__).parents[1] / "fixtures"


def test_recip():
    assert parse_recip("4c")[0] == Fraction(1, 4)
    assert parse_recip("8.c")[0] == Fraction(3, 16)
    assert parse_recip("4..c")[0] == Fraction(7, 16)
    assert parse_recip("0c")[0] == Fraction(2)
    assert parse_recip("3%2c")[0] == Fraction(2, 3)
    assert parse_recip("12c")[0] == Fraction(1, 12)


def test_pitch():
    assert parse_pitch("4c") == ("C", 0, 4)
    assert parse_pitch("4cc#") == ("C", 1, 5)
    assert parse_pitch("4BB-") == ("B", -1, 2)
    assert parse_pitch("4F##") == ("F", 2, 3)


def test_fixture_voices_and_time():
    ev, meta = parse_kern(FIX / "two_voice.krn", "T")
    assert not meta["warnings"]
    notes = [e for e in ev if not e.is_rest]
    voices = {e.voice_id for e in notes}
    assert voices == {"k1", "k2", "k2.1"}  # split creates a sub-voice, main line keeps its id
    # pickup: 1/4 before bar 1; total length = pickup + 3 bars of 3/4
    assert max(e.end for e in ev) == Fraction(1, 4) + 3 * Fraction(3, 4)
    tie_start = [e for e in notes if e.tie == "start"]
    assert len(tie_start) == 1 and tie_start[0].spelled == "B4"
    assert any(e.ornaments == ["trill"] for e in notes)
    assert sum(e.fermata for e in notes) == 2
    grace = [e for e in notes if e.is_grace]
    assert len(grace) == 1 and grace[0].duration == 0
    sub = [e.spelled for e in notes if e.voice_id == "k2.1"]
    assert sub == ["A4", "B4", "C#5"]
