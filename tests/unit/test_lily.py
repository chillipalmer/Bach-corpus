import shutil
from fractions import Fraction
from pathlib import Path

import pytest

from bachcorpus.compare import compare
from bachcorpus.kern import parse_kern

FIX = Path(__file__).parents[1] / "fixtures"
pytestmark = pytest.mark.skipif(shutil.which("lilypond") is None, reason="LilyPond not installed")


def test_lilypond_matches_kern_fixture():
    from bachcorpus.lily import parse_ly

    ly, meta = parse_ly(FIX / "two_voice.ly", "L")
    assert not meta["errors"]
    kern, _ = parse_kern(FIX / "two_voice.krn", "K")
    c = compare(kern, ly, allow_transposition=False)
    assert c["pitch_onset_agreement"] == 1.0
    assert c["spelling_agreement"] == 1.0
    assert c["duration_agreement"] == 1.0
    lnotes = [e for e in ly if not e.is_rest]
    assert any("trill" in e.ornaments for e in lnotes)
    assert sum(e.fermata for e in lnotes) == 2
    assert max(e.end for e in ly) == Fraction(1, 4) + 3 * Fraction(3, 4)
    # the << \\ >> passage creates temporary voices: they must be flagged, not trusted
    assert {e.voice_source for e in lnotes if e.onset >= Fraction(1) and e.onset < Fraction(7, 4)} >= {"ambiguous"}
