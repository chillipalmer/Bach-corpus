"""MusicXML / MEI / other music21-readable formats -> Event.

Voice identity: `p{part}` or `p{part}v{voice}` when the part has explicit <voice> layers.
Lyrics (first verse), ornaments, articulations, fermatas and ties are carried over.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .events import Event, midi_from_spelling

ORN = {"Trill": "trill", "Mordent": "mordent", "InvertedMordent": "mordent_upper", "Turn": "turn",
       "InvertedTurn": "inverted_turn", "Shake": "trill"}


def _f(x) -> Fraction:
    return Fraction(x).limit_denominator(10**6)


def stream_to_events(score, transcription_id: str) -> list[Event]:
    from music21 import chord, expressions, note, stream

    events: list[Event] = []
    seq = 0
    for pi, part in enumerate(score.parts, 1):
        for el in part.recurse().getElementsByClass((note.Note, note.Rest, chord.Chord)):
            m = el.getContextByClass(stream.Measure)
            v = el.getContextByClass(stream.Voice)
            vid = f"p{pi}" + (f"v{v.id}" if v is not None and v.activeSite is m else "")
            onset_q = _f(el.getOffsetInHierarchy(score))
            dur_q = _f(el.duration.quarterLength)
            is_grace = el.duration.isGrace
            ms = _f(m.getOffsetInHierarchy(score)) if m is not None else Fraction(0)
            pitches = [None] if isinstance(el, note.Rest) else list(el.pitches)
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
    return events


def parse_music21(path: str | Path, transcription_id: str) -> tuple[list[Event], dict]:
    from music21 import converter

    score = converter.parse(str(path))
    return stream_to_events(score, transcription_id), {"warnings": []}
