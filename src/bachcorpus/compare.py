"""Cross-source comparison of two transcriptions of the same movement.

Notes are matched on (exact rational onset, MIDI pitch). For matched notes we then compare spelling,
duration and voice assignment. Voice agreement is measured by mapping each voice of A to the voice of
B that most of its matched notes fall into; `voice_consistency` is the share of matched notes that
follow that mapping. This is the number that tells us whether contrapuntal lines survive from one
encoding to another.

Differences are classified, never "resolved" here: agreement between sources is not proof of
correctness, and editorial differences between editions are expected.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction

from .events import Event


def _notes(events: list[Event]):
    return [e for e in events if not e.is_rest and e.midi is not None and not e.is_grace]


def best_transposition(a: list[Event], b: list[Event]) -> int:
    pa = Counter((e.onset, e.midi) for e in _notes(a))
    best, best_n = 0, -1
    for k in range(-12, 13):
        n = sum((pa & Counter((e.onset, e.midi + k) for e in _notes(b))).values())
        if n > best_n:
            best, best_n = k, n
    return best


def compare(a: list[Event], b: list[Event], allow_transposition: bool = True,
            time_offset: Fraction = Fraction(0)) -> dict:
    na, nb = _notes(a), _notes(b)
    shift = best_transposition(a, b) if allow_transposition else 0
    idx_b: dict[tuple, list[Event]] = defaultdict(list)
    for e in nb:
        idx_b[(e.onset + time_offset, e.midi + shift)].append(e)
    # Pass 1: unambiguous matches (exactly one candidate on each side) establish the voice mapping.
    idx_a: dict[tuple, list[Event]] = defaultdict(list)
    for e in na:
        idx_a[(e.onset, e.midi)].append(e)
    seed: dict[str, Counter] = defaultdict(Counter)
    for k, la in idx_a.items():
        lb = idx_b.get(k)
        if lb and len(la) == 1 and len(lb) == 1:
            seed[la[0].voice_id][lb[0].voice_id] += 1
    pref = {va: c.most_common(1)[0][0] for va, c in seed.items()}
    # Pass 2: match everything; where several candidates exist (unisons, doublings), prefer the
    # candidate in the voice that this voice usually maps to.
    matched: list[tuple[Event, Event]] = []
    only_a: list[Event] = []
    for e in sorted(na, key=lambda x: (x.onset, x.midi)):
        cand = idx_b.get((e.onset, e.midi))
        if cand:
            j = next((i for i, c in enumerate(cand) if c.voice_id == pref.get(e.voice_id)), 0)
            matched.append((e, cand.pop(j)))
        else:
            only_a.append(e)
    only_b = [e for lst in idx_b.values() for e in lst]

    spelling_diff = [(x, y) for x, y in matched if shift == 0 and (x.step, x.alter) != (y.step, y.alter)]
    duration_diff = [(x, y) for x, y in matched if x.duration != y.duration]
    tie_diff = [(x, y) for x, y in matched if bool(x.tie) != bool(y.tie)]

    table: dict[str, Counter] = defaultdict(Counter)
    for x, y in matched:
        table[x.voice_id][y.voice_id] += 1
    mapping = {va: c.most_common(1)[0][0] for va, c in table.items()}
    consistent = sum(table[va][vb] for va, vb in mapping.items())
    # injectivity: two A voices mapped onto the same B voice means B merged lines
    merged = [vb for vb, n in Counter(mapping.values()).items() if n > 1]

    n_match = len(matched)
    denom = max(len(na), len(nb)) or 1

    def ex(pairs, k=10):
        return [f"{x.provenance} {x.spelled}/{y.spelled} d={x.duration}/{y.duration} "
                f"v={x.voice_id}/{y.voice_id}" for x, y in pairs[:k]]

    return {
        "notes_a": len(na), "notes_b": len(nb), "matched": n_match,
        "transposition": -shift,  # semitones that B sounds above A
        "pitch_onset_agreement": round(n_match / denom, 5),
        "spelling_agreement": round(1 - len(spelling_diff) / n_match, 5) if n_match else None,
        "duration_agreement": round(1 - len(duration_diff) / n_match, 5) if n_match else None,
        "tie_agreement": round(1 - len(tie_diff) / n_match, 5) if n_match else None,
        "voice_consistency": round(consistent / n_match, 5) if n_match else None,
        "voice_mapping": mapping, "merged_voices_in_b": merged,
        "only_a": len(only_a), "only_b": len(only_b),
        "examples": {
            "only_a": [f"{e.provenance} {e.spelled} @{e.onset} v={e.voice_id}" for e in only_a[:10]],
            "only_b": [f"{e.provenance} {e.spelled} @{e.onset} v={e.voice_id}" for e in only_b[:10]],
            "spelling": ex(spelling_diff), "duration": ex(duration_diff),
        },
    }
