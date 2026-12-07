"""Automatic voice separation for polyphonic keyboard music.

Assigns every note to one of N contrapuntal voices (N from the catalogue), for sources whose encoding
does not keep voice identity (e.g. Mutopia fugues engraved with temporary << \\\\ >> voices).

Method (streaming assignment, in the spirit of Chew & Wu's contig approach):
1. Tie chains are merged into single sounding notes; grace notes follow their main note's voice.
2. N streams are seeded at registers taken from the piece's own pitch distribution (quantiles), ordered
   high to low, so a fugal entry in the alto register starts in the alto stream.
3. At each onset, the new notes are assigned to streams that are free at that moment by minimising
   pitch-distance cost over all injective assignments (N <= 6, so exhaustive search is cheap):
     cost = |pitch - stream's last pitch|        (melodic proximity)
          + crossing penalty                     (assignment inverts the stream order of the voices
                                                   sounding at that moment)
          + rest penalty                         (small cost for waking a long-silent stream, which keeps
                                                   voices from hopping into an idle stream)
          - hint bonus                           (the engraving placed this note in the same LilyPond/
                                                   MuseScore voice context as the stream's previous note)
4. Notes that cannot be placed (more simultaneous notes than N, e.g. chords) go to the nearest stream
   and are flagged.

Output voice ids are `sep1` (highest) .. `sepN` with voice_source = "inferred". The engraving's own
voice id is kept in the event provenance. This is a derived layer: it never overwrites archival data.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import permutations

from .events import Event


@dataclass
class Params:
    crossing_penalty: float = 5.0  # defaults tuned by grid search on inventions+sinfonias (2026-12-07)
    rest_penalty_per_whole: float = 1.5
    rest_penalty_cap: float = 6.0
    hint_bonus: float = 8.0          # same engraved voice as the stream's previous note
    continuity_bonus: float = 8.0   # ... and the previous note ends exactly where this one starts
    leap_threshold: int = 9
    leap_extra: float = 0.5
    ema_alpha: float = 0.15          # register memory: exponential moving average of the stream's pitches
    register_weight_idle: float = 0.8  # after a rest, judge proximity mostly by register, not last pitch


@dataclass
class _Stream:
    idx: int
    pitch: float
    ema: float = 60.0
    free_at: Fraction = Fraction(-1)
    last_end: Fraction = Fraction(0)
    last_hint: str | None = None
    notes: list[Event] = field(default_factory=list)


def _quantile(sorted_vals: list[int], q: float) -> float:
    if not sorted_vals:
        return 60.0
    i = min(len(sorted_vals) - 1, max(0, round(q * (len(sorted_vals) - 1))))
    return float(sorted_vals[i])


def separate(events: list[Event], n_voices: int, params: Params | None = None) -> tuple[list[Event], dict]:
    p = params or Params()
    out = [copy.copy(e) for e in events]
    notes = [e for e in out if not e.is_rest and e.midi is not None]
    # 1. tie chains -> heads
    head_of: dict[int, Event] = {}
    open_tie: dict[tuple, Event] = {}
    for e in sorted(notes, key=lambda x: (x.onset, x.midi)):
        key = (e.midi, e.onset)
        head = open_tie.pop(key, None) if e.tie in ("stop", "continue") else None
        if head is not None:
            head_of[id(e)] = head
        if e.tie in ("start", "continue"):
            open_tie[(e.midi, e.end)] = head_of.get(id(e), e)
    heads = [e for e in notes if id(e) not in head_of and not e.is_grace]
    chain_end: dict[int, Fraction] = {id(h): h.end for h in heads}
    for e in notes:
        h = head_of.get(id(e))
        if h is not None:
            chain_end[id(h)] = max(chain_end[id(h)], e.end)

    # 2. seed streams
    pitches = sorted(e.midi for e in heads)
    streams = [_Stream(i, q, q) for i in range(n_voices) for q in [_quantile(pitches, 1 - (i + 0.5) / n_voices)]]
    assign: dict[int, int] = {}
    overflow = 0

    by_onset: dict[Fraction, list[Event]] = {}
    for e in heads:
        by_onset.setdefault(e.onset, []).append(e)
    for t in sorted(by_onset):
        group = sorted(by_onset[t], key=lambda x: -x.midi)
        free = [s for s in streams if s.free_at <= t]
        busy = [s for s in streams if s.free_at > t]
        if len(group) > len(free):
            overflow += len(group) - len(free)
        best, best_cost = None, float("inf")
        k = min(len(group), len(free))
        placed = group[:k] if k < len(group) else group
        for perm in permutations(free, len(placed)):
            cost = 0.0
            for e, s in zip(placed, perm, strict=True):
                w = p.register_weight_idle if (s.notes and t > s.last_end) or not s.notes else 0.0
                d = (1 - w) * abs(e.midi - s.pitch) + w * abs(e.midi - s.ema)
                cost += d + (p.leap_extra * (d - p.leap_threshold) if d > p.leap_threshold else 0)
                gap = t - s.last_end
                if s.notes and gap > 0:
                    cost += min(p.rest_penalty_cap, float(gap) * p.rest_penalty_per_whole)
                if s.last_hint is not None and s.last_hint == e.voice_id:
                    cost -= p.hint_bonus
                    if s.last_end == t:
                        cost -= p.continuity_bonus
            # crossing: voices sounding now (new + sustained) must keep stream order high -> low
            sounding = [(s.idx, e.midi) for e, s in zip(placed, perm, strict=True)] + \
                       [(s.idx, s.notes[-1].midi) for s in busy if s.notes]
            sounding.sort()
            for (_, a), (_, b) in zip(sounding, sounding[1:], strict=False):
                if a < b:
                    cost += p.crossing_penalty
            if cost < best_cost:
                best, best_cost = perm, cost
        for e, s in zip(placed, best or (), strict=False):
            assign[id(e)] = s.idx
            s.notes.append(e)
            s.pitch = e.midi
            s.ema = (1 - p.ema_alpha) * s.ema + p.ema_alpha * e.midi
            s.free_at = chain_end[id(e)]
            s.last_end = chain_end[id(e)]
            s.last_hint = e.voice_id
        for e in group[len(placed):]:  # overflow: nearest stream by pitch, flagged
            s = min(streams, key=lambda s: abs(s.pitch - e.midi))
            assign[id(e)] = s.idx
            e.warnings.append("voicesep: more simultaneous notes than voices")

    # 3. write back (tie continuations and grace notes follow their head / next main note)
    for e in notes:
        h = head_of.get(id(e), e)
        if e.is_grace:
            nxt = min((x for x in heads if x.onset >= e.onset), key=lambda x: (x.onset, abs(x.midi - e.midi)),
                      default=None)
            idx = assign.get(id(nxt), 0) if nxt else 0
        else:
            idx = assign.get(id(h), 0)
        e.provenance = f"{e.provenance} [engraved voice {e.voice_id}]"
        e.voice_id = f"sep{idx + 1}"
        e.part_id = e.voice_id
        e.voice_source = "inferred"
    # rests are not carried over: in a voice-separated layer they are implied by gaps in each voice
    return notes, {"n_voices": n_voices, "overflow_notes": overflow, "params": p.__dict__}
