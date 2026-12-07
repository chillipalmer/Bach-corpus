"""Musical fingerprints for identifying the same movement across sources.

The melody fingerprint is the transposition-invariant interval sequence of one voice (normally the
soprano / top voice), with tied continuations merged and rests ignored. It survives re-barring,
different numbering schemes and transposition, which is exactly what the chorale crosswalk needs.
"""

from __future__ import annotations

from difflib import SequenceMatcher

from .events import Event


def melody(events: list[Event], voice_id: str) -> list[int]:
    seq = sorted((e for e in events if e.voice_id == voice_id and not e.is_rest and e.midi is not None
                  and not e.is_grace), key=lambda e: (e.onset, -e.midi))
    out: list[int] = []
    last_onset = None
    for e in seq:
        if e.tie in ("stop", "continue"):
            continue
        if last_onset == e.onset:  # chord within a voice: keep the top note
            continue
        out.append(e.midi)
        last_onset = e.onset
    return out


def intervals(pitches: list[int]) -> tuple[int, ...]:
    return tuple(b - a for a, b in zip(pitches, pitches[1:], strict=False))


def top_voice(events: list[Event]) -> str | None:
    """Voice with the highest mean pitch (used when the source does not label the soprano)."""
    acc: dict[str, list[int]] = {}
    for e in events:
        if not e.is_rest and e.midi is not None:
            acc.setdefault(e.voice_id, []).append(e.midi)
    if not acc:
        return None
    biggest = max(len(v) for v in acc.values())
    main = {k: v for k, v in acc.items() if len(v) >= 0.3 * biggest}  # ignore short sub-voices
    return max(main, key=lambda v: (sum(main[v]) / len(main[v]), len(main[v])))


def similarity(a: tuple[int, ...], b: tuple[int, ...]) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def bottom_voice(events: list[Event]) -> str | None:
    acc: dict[str, list[int]] = {}
    for e in events:
        if not e.is_rest and e.midi is not None:
            acc.setdefault(e.voice_id, []).append(e.midi)
    if not acc:
        return None
    biggest = max(len(v) for v in acc.values())
    main = {k: v for k, v in acc.items() if len(v) >= 0.3 * biggest}
    return min(main, key=lambda v: (sum(main[v]) / len(main[v]), -len(main[v])))


def outer_voice_fingerprint(events: list[Event]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """(soprano intervals, bass intervals). Two settings of the same chorale tune share the first
    element but almost never the second."""
    t, b = top_voice(events), bottom_voice(events)
    return (intervals(melody(events, t)) if t else (), intervals(melody(events, b)) if b else ())
