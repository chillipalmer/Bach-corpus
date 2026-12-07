"""Per-transcription validation.

Errors are things that cannot be right in any encoding (overlapping notes inside one voice,
non-positive durations, broken ties). Warnings are things that need a look but may be genuine
(short "voices" that only exist for a few bars, unusual ranges, measures whose voices don't fill the
bar). Theory rules (parallels, dissonance treatment) are deliberately absent: Bach is the authority,
not the textbook.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction

from .events import Event


def main_voices(events: list[Event], min_share: float = 0.05) -> list[str]:
    """Voices carrying at least `min_share` of the notes (excludes momentary split voices)."""
    c = Counter(e.voice_id for e in events if not e.is_rest)
    total = sum(c.values()) or 1
    return sorted(v for v, n in c.items() if n / total >= min_share)


def validate(events: list[Event], nominal_voices: int | None = None) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    by_voice: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        by_voice[e.voice_id].append(e)
        if e.duration < 0 or (e.duration == 0 and not e.is_grace):
            errors.append(f"{e.provenance}: non-positive duration {e.duration}")
        if e.midi is not None and not 21 <= e.midi <= 108:
            warnings.append(f"{e.provenance}: pitch {e.spelled} outside piano range")
        for w in e.warnings:
            warnings.append(f"{e.provenance}: {w}")

    overlaps = 0
    for vid, evs in by_voice.items():
        timeline = sorted((e for e in evs if not e.is_grace), key=lambda e: (e.onset, e.seq))
        # collapse chords: events at the same onset within a voice form one sonority
        groups: list[list[Event]] = []
        for e in timeline:
            if groups and groups[-1][0].onset == e.onset:
                groups[-1].append(e)
            else:
                groups.append([e])
        for g1, g2 in zip(groups, groups[1:], strict=False):
            end1 = max(e.end for e in g1)
            if g2[0].onset < end1:
                overlaps += 1
                if overlaps <= 20:
                    errors.append(f"voice {vid}: overlap at {g2[0].onset} ({g2[0].provenance})")
    if overlaps > 20:
        errors.append(f"... {overlaps - 20} more overlaps")

    # ties: a start/continue must be followed by the same pitch in the same voice at its end time
    index = {(e.voice_id, e.onset, e.midi) for e in events if not e.is_rest}
    broken = [e for e in events if e.tie in ("start", "continue")
              and (e.voice_id, e.end, e.midi) not in index]
    for e in broken[:20]:
        errors.append(f"voice {e.voice_id}: tie from {e.spelled} at {e.onset} has no continuation")

    voices = main_voices(events)
    if nominal_voices is not None and len(voices) != nominal_voices:
        warnings.append(f"main voice count {len(voices)} != catalogue {nominal_voices}: {voices}")

    notes = [e for e in events if not e.is_rest]
    return {
        "n_events": len(events), "n_notes": len(notes),
        "n_voices_all": len(by_voice), "main_voices": voices,
        "voice_source": dict(Counter(e.voice_source for e in notes)),
        "n_ornaments": sum(len(e.ornaments) for e in notes),
        "n_ties": sum(1 for e in notes if e.tie),
        "n_grace": sum(1 for e in notes if e.is_grace),
        "length": str(max((e.end for e in events), default=Fraction(0))),
        "overlaps": overlaps, "broken_ties": len(broken),
        "errors": errors, "warnings": warnings[:50], "n_warnings": len(warnings),
        "ok": not errors,
    }
