"""Events -> voice-separated MusicXML (derived representation).

One MusicXML part per contrapuntal voice. Spelling, exact durations, ties, ornaments and fermatas are
carried over; barring follows the measure starts implied by the events. Notes that cross a barline in
the source keep their identity in the event table; in this rendering music21 may split them with ties,
which is a notational (not musical) change. Staff layout and beaming of the source are not reproduced.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from .events import Event

ORN = {"trill": "Trill", "trill_half": "Trill", "mordent": "Mordent", "mordent_half": "Mordent",
       "mordent_upper": "InvertedMordent", "mordent_upper_half": "InvertedMordent", "turn": "Turn",
       "inverted_turn": "InvertedTurn"}


def _meter_from_events(events: list[Event]) -> str | None:
    for e in events:
        if e.time_sig and e.time_sig not in ("None", ""):
            return e.time_sig
    starts = sorted({e.onset - e.metric_position for e in events if e.metric_position is not None})
    lengths = [b - a for a, b in zip(starts, starts[1:], strict=False)]
    if not lengths:
        return None
    common = max(set(lengths), key=lengths.count)
    for den in (4, 8, 16, 2):
        num = common * den
        if num.denominator == 1:
            return f"{num.numerator}/{den}"
    return None


def events_to_score(events: list[Event], title: str = ""):
    from music21 import duration, expressions, metadata, meter, note, stream, tie

    by_voice: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        if not e.is_rest:
            by_voice[e.voice_id].append(e)
    order = sorted(by_voice, key=lambda v: -sum(x.midi or 0 for x in by_voice[v]) / len(by_voice[v]))
    score = stream.Score()
    score.metadata = metadata.Metadata(title=title)
    ts = _meter_from_events(events)
    pickup = min((e.metric_position for e in events if e.onset == 0 and e.metric_position), default=None)
    for vid in order:
        part = stream.Part(id=vid)
        part.partName = vid
        if ts:
            part.insert(0, meter.TimeSignature(ts))
        seen: set[tuple[Fraction, int]] = set()
        for e in sorted(by_voice[vid], key=lambda x: (x.onset, x.midi)):
            if (e.onset, e.midi) in seen:
                continue
            seen.add((e.onset, e.midi))
            n = note.Note()
            n.pitch.step, n.pitch.octave = e.step, e.octave
            if e.alter:
                n.pitch.accidental = e.alter
            if e.is_grace:
                n.duration = duration.Duration(0.25).getGraceDuration()
            else:
                n.duration = duration.Duration(Fraction(e.duration * 4))
            if e.tie:
                n.tie = tie.Tie(e.tie)
            for o in e.ornaments:
                cls = getattr(expressions, ORN.get(o, ""), None)
                if cls:
                    n.expressions.append(cls())
            if e.fermata:
                n.expressions.append(expressions.Fermata())
            if e.lyric:
                n.addLyric(e.lyric)
            part.insert(float(e.onset * 4), n)
        part.makeRests(fillGaps=True, inPlace=True, timeRangeFromBarDuration=False)
        score.insert(0, part)
    if pickup:
        score.metadata.addCustom("bachcorpus-pickup-offset", str(pickup))
    return score


def write_musicxml(events: list[Event], path: Path, title: str = "") -> list[str]:
    warnings: list[str] = []
    score = events_to_score(events, title)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        score.makeNotation(inPlace=True)
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"makeNotation failed: {exc}")
    score.write("mxl" if str(path).endswith(".mxl") else "musicxml", fp=str(path))
    return warnings
