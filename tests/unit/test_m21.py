"""MusicXML transposition: only the file's own <transpose> counts, and horns sound below their written notes."""

from bachcorpus.m21 import parse_music21, written_to_sounding


def part(pid, name, program, transpose, step="C"):
    t = f"<transpose><chromatic>{transpose}</chromatic></transpose>" if transpose else ""
    head = (f'<score-part id="{pid}"><part-name>{name}</part-name><score-instrument id="{pid}-I">'
            f"<instrument-name>{name}</instrument-name></score-instrument><midi-instrument id=\"{pid}-I\">"
            f"<midi-channel>1</midi-channel><midi-program>{program}</midi-program></midi-instrument></score-part>")
    body = (f'<part id="{pid}"><measure number="1"><attributes><divisions>1</divisions><time><beats>4</beats>'
            f"<beat-type>4</beat-type></time>{t}</attributes><note><pitch><step>{step}</step><octave>5</octave>"
            "</pitch><duration>4</duration><type>whole</type></note></measure></part>")
    return head, body


def score(tmp_path):
    # program 68 is the baritone saxophone, for which music21 guesses a transposition of -21
    parts = [part("P1", "Tromba I.", 57, 2), part("P2", "Corno da caccia.", 61, 2), part("P3", "Soprano I.", 68, 0),
             part("P4", "Oboe d'amore.", 69, -3)]
    xml = ('<?xml version="1.0"?><score-partwise version="2.0"><part-list>' + "".join(h for h, _ in parts)
           + "</part-list>" + "".join(b for _, b in parts) + "</score-partwise>")
    p = tmp_path / "s.musicxml"
    p.write_text(xml)
    return p


def test_sounding_pitch(tmp_path):
    p = score(tmp_path)
    assert written_to_sounding(p.read_text()) == {"P1": [(0, 2)], "P2": [(0, -10)], "P3": [], "P4": [(0, -3)]}
    ev, meta = parse_music21(p, "T", sounding_pitch=True)
    assert [e.spelled for e in ev] == ["D5", "D4", "C5", "A4"]
    assert sum("concert pitch" in w for w in meta["warnings"]) == 3


def test_overrides_octaves_and_low_clef(tmp_path):
    p = score(tmp_path)
    assert written_to_sounding(p.read_text(), {2: 2, 3: -7, 4: 0}) == {
        "P1": [(0, 2)], "P2": [(0, 2)], "P3": [(0, -7)], "P4": []}
    xml = p.read_text().replace("<chromatic>-3<", "<chromatic>-12<")
    assert written_to_sounding(xml)["P4"] == [(0, 0)]
    clef = "<clef><sign>G</sign><line>2</line><clef-octave-change>-1</clef-octave-change></clef>"
    low = p.read_text().replace("</time>", "</time>" + clef)
    assert written_to_sounding(low)["P2"] == [(0, 2)]


def test_written_pitch_is_the_default(tmp_path):
    ev, meta = parse_music21(score(tmp_path), "T")
    assert [e.spelled for e in ev] == ["C5"] * 4 and not meta["warnings"]


def test_tobi_movement_numbers():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "tobi_config", Path(__file__).resolve().parents[2] / "scripts/tobi/make_tobi_config.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for stem, n in {"BWV_0037-2": 2, "BWV_0248-6-64": 64, "BWV_0248-1-06-07": 6, "BWV_0036c_07-08": 7,
                    "BWV_0040_4-5": 4, "BWV_0232_10": 10}.items():
        assert int(mod.MOVEMENT_NO.match(stem).group(1)) == n
    assert mod.MOVEMENT_NO.match("BWV_0243_a_D") is None
