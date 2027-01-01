"""MusicXML / MEI / other music21-readable formats -> Event.

Voice identity: `p{part}` or `p{part}v{voice}` when the part has explicit <voice> layers.
Lyrics (first verse), ornaments, articulations, fermatas and ties are carried over.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

from .events import Event, midi_from_spelling

ORN = {"Trill": "trill", "Mordent": "mordent", "InvertedMordent": "mordent_upper", "Turn": "turn",
       "InvertedTurn": "inverted_turn", "Shake": "trill"}


def _f(x) -> Fraction:
    return Fraction(x).limit_denominator(10**6)


def written_to_sounding(xml: str, overrides: dict[int, int] | None = None) -> dict[str, list[tuple[int, int]]]:
    """Part id -> [(bar position in the part, semitones from written to sounding pitch)], read from the file's own
    <transpose> elements. (music21 also guesses a transposition from the MIDI program: a soprano part with the
    baritone saxophone's program would drop 21 semitones, so its instruments are not used.)
    Horns sound below their written notes; some files (Capella) give only the letter shift upwards (horn in D
    as +2, not -10), so an upward shift of a horn is taken an octave lower, unless its clef already says so.
    Pure octave shifts are left out: they sit on continuo, cello and tenor parts that are already at the pitch
    the rest of the corpus uses (the 8-foot line, the tenor's own octave), and only tell a player to double lower.
    overrides: part number (1-based, file order) -> semitones, for parts where the file is wrong or silent."""
    root = ET.fromstring(xml.encode("utf-8"))
    names = {p.get("id"): p.findtext("part-name") or "" for p in root.iter("score-part")}
    out: dict[str, list[tuple[int, int]]] = {pid: [] for pid in names}
    for number, part in enumerate(root.iter("part"), 1):
        pid = part.get("id")
        if number in (overrides or {}):
            out[pid] = [(0, overrides[number])] if overrides[number] else []
            continue
        low_clef = any(c.text == "-1" for c in part.iter("clef-octave-change"))
        for k, measure in enumerate(part.iter("measure")):
            for t in measure.iter("transpose"):
                n = int(t.findtext("chromatic") or 0) + 12 * int(t.findtext("octave-change") or 0)
                if n > 0 and not low_clef and re.search(r"\b(corn[oi]|horns?)\b", names.get(pid, ""), re.I):
                    n -= 12
                if n % 12 == 0:
                    n = 0
                out[pid].append((k, n))
    return out


def _file_part_ids(parts, pids: list[str]) -> list[str]:
    """The file's part id for each music21 part. music21 keeps file order; it splits a part with several staves
    into "P1-Staff1", "P1-Staff2", ... and gives the others their name as id."""
    out, i = [], -1
    for part in parts:
        m = re.fullmatch(r"(.+)-Staff\d+", str(part.id))
        if not (m and i >= 0 and m.group(1) == pids[i]):
            i += 1
        if m and m.group(1) != pids[i]:
            raise ValueError(f"part {part.id} does not follow the file's part order")
        out.append(pids[i])
    if i != len(pids) - 1:
        raise ValueError("music21 parts do not match the file's parts")
    return out


def stream_to_events(score, transcription_id: str, transposes: dict[str, list[tuple[int, int]]] | None = None,
                     warnings: list[str] | None = None) -> list[Event]:
    from music21 import chord, expressions, interval, note, stream

    events: list[Event] = []
    seq = 0
    shifted: dict[tuple[int, int], int] = {}
    pids = _file_part_ids(score.parts, list(transposes)) if transposes else []
    for pi, part in enumerate(score.parts, 1):
        changes = transposes[pids[pi - 1]] if transposes else []
        bar_no = {id(m): k for k, m in enumerate(part.getElementsByClass(stream.Measure))} if changes else {}
        for el in part.recurse().getElementsByClass((note.Note, note.Rest, chord.Chord)):
            m = el.getContextByClass(stream.Measure)
            v = el.getContextByClass(stream.Voice)
            vid = f"p{pi}" + (f"v{v.id}" if v is not None and v.activeSite is m else "")
            onset_q = _f(el.getOffsetInHierarchy(score))
            dur_q = _f(el.duration.quarterLength)
            is_grace = el.duration.isGrace
            ms = _f(m.getOffsetInHierarchy(score)) if m is not None else Fraction(0)
            pitches = [None] if isinstance(el, note.Rest) else list(el.pitches)
            shift = next((n for k, n in reversed(changes) if k <= bar_no.get(id(m), 0)), 0)
            if shift and pitches != [None]:
                pitches = [p.transpose(interval.Interval(shift)) for p in pitches]
                shifted[pi, shift] = shifted.get((pi, shift), 0) + len(pitches)
            for p in pitches:
                ev = Event(
                    transcription_id=transcription_id, seq=seq, part_id=f"p{pi}", staff=None,
                    voice_id=vid, voice_source="explicit",
                    measure_label=str(m.number) if m is not None else None,
                    measure_index=m.number if m is not None else 0,
                    onset=onset_q / 4, duration=Fraction(0) if is_grace else dur_q / 4,
                    metric_position=(onset_q - ms) / 4, is_rest=p is None, is_grace=is_grace,
                    is_chord_member=len(pitches) > 1, provenance=f"part {pi} measure {m.number if m else '?'}",
                )
                if p is not None:
                    ev.step, ev.octave = p.step, p.octave
                    ev.alter = int(p.accidental.alter) if p.accidental is not None else 0
                    ev.midi = midi_from_spelling(ev.step, ev.alter, ev.octave)
                    if el.tie is not None:
                        ev.tie = el.tie.type
                    ev.ornaments = [ORN.get(type(x).__name__, "ornament") for x in el.expressions
                                    if isinstance(x, expressions.Ornament)]
                    ev.fermata = any(isinstance(x, expressions.Fermata) for x in el.expressions)
                    ev.articulations = [type(a).__name__.lower() for a in el.articulations]
                    if el.lyrics:
                        ev.lyric = el.lyrics[0].text
                events.append(ev)
                seq += 1
    if warnings is not None:
        warnings += [f"part {pi}: transposing instrument: written pitch shifted {n:+d} semitones to concert pitch "
                     f"({k} notes)" for (pi, n), k in shifted.items()]
    return events


_FRACTION_TUPLET = re.compile(r"<actual-notes>\s*(\d+)\s*</actual-notes>(\s*)"
                              r"<normal-notes>\s*(\d+)/(\d+)\s*</normal-notes>")


def _fix_fraction_tuplets(text: str) -> tuple[str, int]:
    """Some converters (CapToMusic.py, used by Tobi's Notenarchiv) write <normal-notes>3/2</normal-notes>,
    which MusicXML does not allow (an integer is required) and music21 cannot read. actual a, normal b/c is
    the same ratio as actual a*c, normal b, so it is rewritten that way. The raw file is not changed."""
    def sub(m):
        a, sp, b, c = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
        return f"<actual-notes>{a * c}</actual-notes>{sp}<normal-notes>{b}</normal-notes>"
    return _FRACTION_TUPLET.subn(sub, text)


def parse_music21(path: str | Path, transcription_id: str, sounding_pitch: bool = False,
                  overrides: dict[int, int] | None = None) -> tuple[list[Event], dict]:
    from music21 import converter

    path = Path(path)
    warnings: list[str] = []
    if path.suffix.lower() in (".xml", ".musicxml"):
        text = path.read_text(encoding="utf-8", errors="replace")
        fixed, n = _fix_fraction_tuplets(text)
        transposes = written_to_sounding(text, overrides) if sounding_pitch else None
        if n:
            warnings.append(f"{n} tuplet ratio(s) with a fractional normal-notes value rewritten as integers")
            score = converter.parseData(fixed, format="musicxml")
            return stream_to_events(score, transcription_id, transposes, warnings), {"warnings": warnings}
        score = converter.parse(str(path))
        return stream_to_events(score, transcription_id, transposes, warnings), {"warnings": warnings}
    score = converter.parse(str(path))
    return stream_to_events(score, transcription_id), {"warnings": warnings}
