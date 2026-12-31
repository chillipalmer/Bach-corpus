"""Harmony layer: RomanText (.txt / .rntxt) analyses -> harmony tables on our score timeline.

An analysis addresses chords by bar number and beat. A score table (events.py) addresses notes by onset
in whole-note units. This module
1. parses RomanText into chord entries (`parse_romantext`),
2. spells each chord (root, bass, chord tones) with music21 (`spell`),
3. places the entries on a transcription's timeline by printed bar number (`BarMap`, `place`), and
4. tests the placement against the notes (`check_alignment`): the chord tones should fit the sounding
   notes better where we put them than when the whole analysis, or any stretch of it, is moved by a
   beat or a bar.

Alternative readings (`m11var1 ...`) are kept as their own rows with `variant` > 0.
"""

from __future__ import annotations

import csv
import re
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache
from pathlib import Path

from .events import Event, frac_str

MEASURE_RE = re.compile(r"^m(\d+)(?:var(\d+)|([a-z]))?\s*(.*)$")
COPY_RE = re.compile(r"^m(\d+)(?:-(\d+))?\s*=\s*m(\d+)(?:-(\d+))?\s*$")
HEADER_RE = re.compile(r"^([A-Za-z ]+?)\s*:\s*(.*)$")
BEAT_RE = re.compile(r"^b(\d+(?:\.\d+)?)$")
KEY_RE = re.compile(r"^([A-Ga-g][#b]*):$")
FIELDS = ["harmony_id", "seq", "variant", "measure", "beat", "measure_index", "onset", "duration",
          "metric_position", "key", "numeral", "numeral_as_written", "root", "bass", "chord_tones", "quality",
          "inversion", "applied_to", "is_pivot", "phrase_end", "form", "onset_float", "duration_float"]


@dataclass
class Harmony:
    measure: int
    beat: str  # as written ("1" when the analyst left it out)
    variant: int
    key: str  # music21-free spelling: "G", "e", "Bb", "f#"
    written: str
    time_sig: tuple[int, int, str]
    is_pivot: bool = False  # second reading of the chord just before it, in the new key
    phrase_end: bool = False  # "||" or ":||" follows the chord
    form: str | None = None
    measure_index: int | None = None
    onset: Fraction | None = None
    duration: Fraction | None = None
    metric_position: Fraction | None = None


# --------------------------------------------------------------------------- RomanText

def parse_time_sig(text: str) -> tuple[int, int, str] | None:
    t = text.strip().lower()
    if t in ("c", "common"):
        return 4, 4, ""
    if t == "cut":
        return 2, 2, ""
    m = re.search(r"(\d+)\s*/\s*(\d+)", t)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), "slow" if "slow" in t else "fast" if "fast" in t else ""


def beat_length(ts: tuple[int, int, str]) -> Fraction:
    """Length of one RomanText beat in whole notes: compound metres count dotted beats (6/8 = 2 beats,
    3/8 = 1 beat), except when marked "slow"."""
    num, den, speed = ts
    if speed != "slow" and num % 3 == 0 and (num > 3 or den >= 8):
        return Fraction(3, den)
    return Fraction(1, den)


def beat_fraction(text: str) -> Fraction:
    """"2.5" -> 5/2; two-digit thirds and sixths (".33", ".66", ".17") become exact."""
    x = Fraction(text)
    whole, part = x.numerator // x.denominator, x - x.numerator // x.denominator
    if part.denominator in (1, 2, 4, 8, 16):
        return x
    exact = [Fraction(n, d) for d in (3, 6, 12, 5, 7) for n in range(1, d)]
    best = min(exact, key=lambda f: abs(f - part))
    return whole + best if abs(best - part) <= Fraction(1, 100) else x


def normalise(numeral: str) -> str:
    """One spelling per chord: vii/o7 -> viiø7, V6/5 -> V65 (slashes between figures are optional)."""
    s = numeral.replace("/o", "ø")
    return re.sub(r"(?<=\d)/(?=\d)", "", s)


def parse_romantext(text: str) -> tuple[list[Harmony], dict]:
    text = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    out: list[Harmony] = []
    meta: dict = {"header": {}, "notes": [], "pedals": [], "warnings": [], "time_signatures": []}
    ts, key, form = (4, 4, ""), None, None
    main_key_at: dict[int, str | None] = {}  # key in force when each bar starts (variants restart from it)
    for ln, raw in enumerate(text.split("\n"), 1):
        line = raw.replace("\u00a0", " ").strip()
        if not line:
            continue
        copy = COPY_RE.match(line)
        if copy:
            a, b, c, d = (int(x) if x else None for x in copy.groups())
            b, d = b or a, d or c
            if b - a != d - c:
                meta["warnings"].append(f"line {ln}: {line!r} copies ranges of different length")
                continue
            src = [h for h in out if h.variant == 0 and c <= h.measure <= d]
            if not src:
                meta["warnings"].append(f"line {ln}: {line!r} copies bars with no chords")
                continue
            out += [replace(h, measure=h.measure + a - c, form=form) for h in src]
            key = src[-1].key
            continue
        m = MEASURE_RE.match(line)
        if m:
            measure, body = int(m.group(1)), m.group(4)
            variant = int(m.group(2)) if m.group(2) else 0
            if m.group(3):
                meta["warnings"].append(f"line {ln}: lettered bar m{measure}{m.group(3)} read as m{measure}")
            if variant == 0:
                main_key_at.setdefault(measure, key)
            k = key if variant == 0 else main_key_at.get(measure, key)
            beat, last_beat, new_key = "1", None, False
            for tok in body.split():
                if BEAT_RE.match(tok):
                    beat = tok[1:]
                elif KEY_RE.match(tok):
                    k, new_key = tok[:-1], True
                elif re.fullmatch(r":?\|\|?:?", tok):
                    if out and ":" not in tok[-1:]:
                        out[-1].phrase_end = True
                elif re.match(r"^[#b]*(?:[ivIV]+|It|Fr|Ger|N|Cad)", tok):
                    if k is None:
                        meta["warnings"].append(f"line {ln}: chord {tok} before any key")
                        continue
                    out.append(Harmony(measure, beat, variant, k, tok, ts, form=form,
                                       is_pivot=new_key and last_beat == beat))
                    last_beat, new_key = beat, False
                else:
                    meta["warnings"].append(f"line {ln}: token {tok!r} not understood")
            if variant == 0:
                key = k
            continue
        h = HEADER_RE.match(line)
        if not h:
            meta["warnings"].append(f"line {ln}: {line[:60]!r} not understood")
            continue
        name, value = h.group(1).strip().lower(), h.group(2).strip()
        if name == "time signature":
            new = parse_time_sig(value)
            if new:
                ts = new
                meta["time_signatures"].append(f"{new[0]}/{new[1]}")
            else:
                meta["warnings"].append(f"line {ln}: time signature {value!r} not understood")
        elif name == "form":
            form = value or None
        elif name == "note":
            meta["notes"].append(value)
        elif name == "pedal":
            meta["pedals"].append(value)
        else:
            meta["header"].setdefault(name, value)
    return out, meta


# --------------------------------------------------------------------------- chord spelling

@cache
def spell(numeral: str, key: str) -> dict:
    from music21 import key as m21key
    from music21 import roman

    k = m21key.Key(key.replace("b", "-") if key[0] != "b" else "b" + key[1:].replace("b", "-"))
    rn = roman.RomanNumeral(normalise(numeral), k)

    def name(p):
        return p.name.replace("-", "b")

    return {"root": name(rn.root()), "bass": name(rn.bass()), "quality": rn.commonName, "inversion": rn.inversion(),
            "applied_to": rn.secondaryRomanNumeral.figure if rn.secondaryRomanNumeral else "",
            "chord_tones": [name(p) for p in rn.pitches], "pcs": frozenset(p.pitchClass for p in rn.pitches)}


# --------------------------------------------------------------------------- score timeline

class BarMap:
    """Printed bar number -> start onset. A bar split by a repeat sign keeps its number:
    the unnumbered second half is the continuation of the numbered first half. Bar 0 is the pickup and is
    measured back from bar 1."""

    def __init__(self, events: list[Event]):
        bars: dict[int, list] = {}
        for e in events:
            if e.metric_position is None:
                continue
            b = bars.setdefault(e.measure_index, [e.measure_label, e.onset - e.metric_position])
            b[1] = min(b[1], e.onset - e.metric_position)
        self.starts: dict[int, Fraction] = {}
        self.repeated_labels: list[int] = []
        self.segments = sorted((s, i) for i, (_, s) in bars.items())
        for _, (label, start) in sorted(bars.items()):
            m = re.match(r"^\d+", label or "")
            if m:
                n = int(m.group(0))
                if n in self.starts:
                    self.repeated_labels.append(n)
                else:
                    self.starts[n] = start
        self.end = max((e.end for e in events), default=Fraction(0))

    def index_at(self, onset: Fraction) -> tuple[int, Fraction]:
        i = max(bisect_right(self.segments, (onset, 10**9)) - 1, 0)
        s, idx = self.segments[i]
        return idx, onset - s


def bar_length(ts: tuple[int, int, str]) -> Fraction:
    return Fraction(ts[0], ts[1])


def bar_plan(harmonies: list[Harmony]) -> list[tuple[int, tuple[int, int, str]]]:
    """Every bar the analysis covers, in order, with its time signature (silent bars take the last one)."""
    ts: dict[int, tuple[int, int, str]] = {}
    for h in harmonies:
        ts.setdefault(h.measure, h.time_sig)
    out, cur = [], next(iter(ts.values()))
    for n in range(min(ts), max(ts) + 1):
        cur = ts.get(n, cur)
        out.append((n, cur))
    return out


def starts_by_number(harmonies: list[Harmony], bars: BarMap, scale: Fraction = Fraction(1)) -> dict[int, Fraction]:
    """Analysis bar -> onset of the score bar that carries the same printed number."""
    out = {}
    for n, ts in bar_plan(harmonies):
        if n in bars.starts:
            out[n] = bars.starts[n]
        elif n == 0 and 1 in bars.starts:
            out[n] = bars.starts[1] - bar_length(ts) * scale
    return out


def place(harmonies: list[Harmony], bars: BarMap, starts: dict[int, Fraction] | None = None,
          scale: Fraction = Fraction(1)) -> tuple[list[Harmony], list[str]]:
    """Harmonies with onset, duration and measure_index on this timeline, from each analysis bar's start
    (default: by printed bar number). `scale` converts the analyst's note values to the score's (1/2 when
    the analyst read crotchets where the score has quavers). Harmonies that fall outside the score are
    returned without an onset and reported."""
    starts = starts_by_number(harmonies, bars, scale) if starts is None else starts
    # score time left out by the analysis (a written-out repeat it gives only once) belongs to no chord
    breaks, plan = [], bar_plan(harmonies)
    for (n, ts), (n2, _) in zip(plan, plan[1:], strict=False):
        if n in starts and n2 in starts and starts[n2] > starts[n] + bar_length(ts) * scale:
            breaks.append(starts[n] + bar_length(ts) * scale)
    out, problems = [], []
    for h in harmonies:
        pos = (beat_fraction(h.beat) - 1) * beat_length(h.time_sig)
        n = replace(h)
        on = starts[h.measure] + pos * scale if h.measure in starts else None
        if on is None:
            problems.append(f"m{h.measure}: no such bar in the score")
        elif on < 0 or on >= bars.end:
            problems.append(f"m{h.measure} b{h.beat}: outside the score")
        elif pos >= bar_length(h.time_sig):
            problems.append(f"m{h.measure} b{h.beat}: beat is beyond the bar's {h.time_sig[0]}/{h.time_sig[1]}")
        else:
            n.onset = on
            n.measure_index, n.metric_position = bars.index_at(on)
        out.append(n)
    main = [h.onset for h in out if h.variant == 0 and h.onset is not None]
    if main != sorted(main):
        problems.append("chords are not in time order")
    onsets = sorted(set(main) | {b for b in breaks if b < bars.end})
    bar_starts = sorted(set(starts.values()))
    var_on: dict[tuple[int, int], list[Fraction]] = {}
    for h in out:
        if h.variant and h.onset is not None:
            var_on.setdefault((h.variant, h.measure), []).append(h.onset)
    for h in out:
        if h.onset is None:
            continue
        later = [x for x in (onsets if h.variant == 0 else var_on[(h.variant, h.measure)]) if x > h.onset]
        if h.variant and not later:  # an alternative lasts until the end of its bar
            i = bisect_right(bar_starts, h.onset)
            later = [bar_starts[i] if i < len(bar_starts) else bars.end]
        h.duration = (min(later) if later else bars.end) - h.onset
    return out, problems


PLAUSIBLE_FIT = 0.75  # another place only counts as the right one if the chords really fit there
WEAK_FIT = 0.5  # a stretch below this disagrees with the notes wherever it is put
GRID = 48  # steps per whole note in the realignment search
JUMP_COST = 0.5  # a jump must gain at least this much (whole notes of perfect fit) to be taken


def realign(harmonies: list[Harmony], bars: BarMap, events: list[Event],
            scale: Fraction = Fraction(1)) -> dict[int, Fraction]:
    """Analysis bar -> score onset when printed numbers do not work (an analysis that gives a written-out
    repeat once, or numbers split bars differently). Bars follow one another; between two bars the path may
    jump forward or up to a bar back, at a cost, where that makes the chords fit the notes better."""
    size = int(bars.end * GRID) + 1
    acc = [[0.0] * (size + 1) for _ in range(12)]
    step_notes: list[list[int]] = [[] for _ in range(size)]
    for on, off, pc in sounding(events):
        for g in range(int(on * GRID), min(int(off * GRID), size)):
            step_notes[g].append(pc)
    for g, pcs in enumerate(step_notes):
        for pc in range(12):
            acc[pc][g + 1] = acc[pc][g] + (pcs.count(pc) / len(pcs) if pcs else 0.0)

    plan = bar_plan(harmonies)
    main = [h for h in harmonies if h.variant == 0]
    spans: dict[int, list] = {n: [] for n, _ in plan}
    current = None
    for n, ts in plan:
        length = bar_length(ts) * scale
        here = [h for h in main if h.measure == n]
        marks = [((beat_fraction(h.beat) - 1) * beat_length(ts) * scale, spell(h.written, h.key)["pcs"]) for h in here]
        if current and (not marks or marks[0][0] > 0) and n != plan[0][0]:
            marks.insert(0, (Fraction(0), current))
        for i, (a, pcs) in enumerate(marks):
            b = marks[i + 1][0] if i + 1 < len(marks) else length
            spans[n].append((int(a * GRID), int(b * GRID), pcs))
        if marks:
            current = marks[-1][1]

    unit = int(beat_length(plan[0][1]) * scale * GRID)
    first = int(bars.starts.get(1, Fraction(0)) * GRID) % unit
    low = -int(bar_length(plan[0][1]) * GRID)
    grid = [g for g in range(low, size) if (g - first) % unit == 0]

    def gain(n: int, start: int) -> float:
        tot = 0.0
        for a, b, pcs in spans[n]:
            a2, b2 = min(max(start + a, 0), size), min(max(start + b, 0), size)
            tot += sum(acc[pc][b2] - acc[pc][a2] for pc in pcs)
        return tot / GRID

    default = starts_by_number(harmonies, bars, scale)
    n0 = plan[0][0]
    home = int(default[n0] * GRID) if n0 in default else first
    score = {g: gain(n0, g) - (0 if g == home else 2 * JUMP_COST) for g in grid}
    back: list[dict[int, int]] = []
    for k, ((_, ts), (n2, _)) in enumerate(zip(plan, plan[1:], strict=False)):
        jump = JUMP_COST + 0.005 * (len(plan) - k)  # between equal passes of a repeat, stay with the first
        length = int(bar_length(ts) * scale * GRID)
        new, ptr = {}, {}
        run_best, run_g, i = float("-inf"), None, 0
        for g in grid:
            while i < len(grid) and grid[i] < g:  # the next bar may start anywhere after this one's start
                if score[grid[i]] > run_best:
                    run_best, run_g = score[grid[i]], grid[i]
                i += 1
            cand = [(score.get(g - length, float("-inf")), g - length)]
            if run_g is not None:
                cand.append((run_best - jump, run_g))
            best = max(cand, key=lambda c: c[0])
            if best[0] > float("-inf"):
                new[g], ptr[g] = best[0] + gain(n2, g), best[1]
        for g in grid:
            new.setdefault(g, float("-inf"))
        score = new
        back.append(ptr)
    g = max(score, key=lambda x: score[x])
    path = [g]
    for ptr in reversed(back):
        g = ptr[g]
        path.append(g)
    path.reverse()
    return {n: Fraction(g, GRID) for (n, _), g in zip(plan, path, strict=True)}


# --------------------------------------------------------------------------- alignment check

def sounding(events: list[Event]) -> list[tuple[Fraction, Fraction, int]]:
    return sorted((e.onset, e.end, e.midi % 12) for e in events
                  if not e.is_rest and not e.is_grace and e.midi is not None and e.duration > 0)


def pitch_class_time(spans: list[tuple[Fraction, Fraction]], notes, delta: Fraction = Fraction(0)) -> list[list[float]]:
    """For each span moved by `delta`: how long each pitch class sounds in it."""
    starts = [float(n[0]) for n in notes]
    fast = [(float(on), float(off), pc) for on, off, pc in notes]
    longest = max((off - on for on, off, _ in fast), default=0.0)
    out = []
    for a, b in spans:
        lo, hi = float(a + delta), float(b + delta)
        acc = [0.0] * 12
        for on, off, pc in fast[bisect_left(starts, lo - longest):bisect_right(starts, hi)]:
            ov = min(hi, off) - max(lo, on)
            if ov > 1e-9:
                acc[pc] += ov
        out.append(acc)
    return out


def chord_fits(spans: list[tuple[Fraction, Fraction, frozenset]], notes, delta: Fraction = Fraction(0),
               ) -> list[float | None]:
    """For each chord span moved by `delta`: share of sounding note time that belongs to the chord."""
    times = pitch_class_time([(a, b) for a, b, _ in spans], notes, delta)
    return [sum(t[pc] for pc in pcs) / sum(t) if sum(t) else None
            for t, (_, _, pcs) in zip(times, spans, strict=True)]


def _mean(xs, weights) -> float | None:
    """Weighted mean; None when over a tenth of the weight has no notes to judge by (moved off the score)."""
    pairs = [(x, float(w)) for x, w in zip(xs, weights, strict=True) if x is not None]
    tot, everything = sum(w for _, w in pairs), sum(float(w) for w in weights)
    return sum(x * w for x, w in pairs) / tot if tot and tot >= 0.9 * everything else None


def check_alignment(placed: list[Harmony], events: list[Event], window: int = 12, margin: float = 0.12) -> dict:
    """Fit of the analysis at its place, at other offsets (whole piece), and by stretches of `window`
    chords. A stretch is suspect when another offset fits it better by more than `margin`; it is weak when
    under half of the sounding notes belong to its chords (a different reading, or a slip in the analysis)."""
    main = [h for h in placed if h.variant == 0 and h.onset is not None and h.duration]
    if not main:
        return {"fit": None, "best_shift": None, "best_shift_fit": None, "suspect": [], "weak": []}
    spans = [(h.onset, h.onset + h.duration, spell(h.written, h.key)["pcs"]) for h in main]
    w = [h.duration for h in main]
    notes = sounding(events)
    bl, bar = beat_length(main[0].time_sig), bar_length(main[0].time_sig)
    shifts = {"0": Fraction(0)}
    for n in (1, 2):
        for sign in (1, -1):
            shifts[f"{sign * n:+d} beat"] = sign * n * bl
            shifts[f"{sign * n:+d} bar"] = sign * n * bar
    fits = {k: chord_fits(spans, notes, d) for k, d in shifts.items()}
    total = {k: _mean(v, w) for k, v in fits.items()}
    best = max((k for k in total if total[k] is not None), key=lambda k: (total[k], k == "0"))
    suspect = []
    step = max(window // 2, 1)
    for i in range(0, max(len(main) - window // 2, 1), step):
        part = {k: _mean(v[i:i + window], w[i:i + window]) for k, v in fits.items()}
        here = part["0"]
        alt = max((k for k in part if k != "0" and part[k] is not None), key=lambda k: part[k], default=None)
        if here is not None and alt and part[alt] > here + margin and part[alt] >= PLAUSIBLE_FIT:
            j = min(i + window, len(main)) - 1
            suspect.append({"from": main[i].measure, "to": main[j].measure, "fit": round(here, 3),
                            "better": alt, "better_fit": round(part[alt], 3)})
    weak: list[list[int]] = []
    for i in range(0, max(len(main) - 5, 1), 3):
        part = _mean(fits["0"][i:i + 6], w[i:i + 6])
        if part is not None and part < WEAK_FIT:
            a, b = main[i].measure, main[min(i + 6, len(main)) - 1].measure
            if weak and a <= weak[-1][1] + 1:
                weak[-1][1] = b
            else:
                weak.append([a, b])
    return {"weak": weak, "fit": round(total["0"], 4), "best_shift": best, "best_shift_fit": round(total[best], 4),
            "suspect": suspect}


def align(harmonies: list[Harmony], events: list[Event]) -> tuple[list[Harmony], dict]:
    """Place by printed bar number; if the check finds a misplaced stretch, search for a better path."""
    bars = BarMap(events)
    placed, problems = place(harmonies, bars)
    check = check_alignment(placed, events)
    result = {"method": "bar-numbers", "scale": Fraction(1), "problems": problems, **check}

    def bad(r):
        return len(r["problems"]) + len(r["suspect"]) + (r["best_shift"] != "0")

    if bad(result) or (result["fit"] or 0) < PLAUSIBLE_FIT:
        for scale in (Fraction(1), Fraction(1, 2), Fraction(2, 3), Fraction(2)):
            starts = realign(harmonies, bars, events, scale)
            p2, prob2 = place(harmonies, bars, starts, scale)
            r2 = {"method": "realigned", "scale": scale, "problems": prob2, **check_alignment(p2, events)}
            if (r2["fit"] or 0) > max(PLAUSIBLE_FIT, (result["fit"] or 0) + 0.02) and bad(r2) <= bad(result):
                placed, result = p2, r2
    result["status"] = "aligned" if not bad(result) and (result["fit"] or 0) >= 0.6 else "check"
    return placed, result


def fit_elsewhere(placed: list[Harmony], events: list[Event], reference_fit: float) -> dict:
    """Do the same onsets hold in another transcription of the movement, possibly after a constant offset,
    and possibly transposed (`transposition` = semitones from the analysis up to that transcription)?"""
    main = [h for h in placed if h.variant == 0 and h.onset is not None and h.duration]
    spans = [(h.onset, h.onset + h.duration) for h in main]
    chords = [spell(h.written, h.key)["pcs"] for h in main]
    w, notes, bl = [h.duration for h in main], sounding(events), beat_length(main[0].time_sig)
    fits = {}
    for delta in (n * bl for n in range(-8, 9)):
        times = pitch_class_time(spans, notes, delta)
        for t in range(-5, 7):
            fits[delta, t] = _mean([sum(x[(pc + t) % 12] for pc in pcs) / sum(x) if sum(x) else None
                                    for x, pcs in zip(times, chords, strict=True)], w) or 0.0
    best = max(fits, key=lambda k: (round(fits[k], 3), k == (0, 0), -abs(k[0]), -abs(k[1])))
    return {"offset": best[0], "transposition": best[1], "fit": round(fits[best], 4),
            "usable": fits[best] >= reference_fit - 0.03}


# --------------------------------------------------------------------------- output

def to_rows(harmony_id: str, placed: list[Harmony]) -> list[dict]:
    rows = []
    for i, h in enumerate(placed):
        s = spell(h.written, h.key)
        rows.append({
            "harmony_id": harmony_id, "seq": i, "variant": h.variant, "measure": h.measure, "beat": h.beat,
            "measure_index": "" if h.measure_index is None else h.measure_index,
            "onset": frac_str(h.onset) or "", "duration": frac_str(h.duration) or "",
            "metric_position": frac_str(h.metric_position) or "", "key": h.key, "numeral": normalise(h.written),
            "numeral_as_written": h.written, "root": s["root"], "bass": s["bass"],
            "chord_tones": ",".join(s["chord_tones"]), "quality": s["quality"], "inversion": s["inversion"],
            "applied_to": s["applied_to"], "is_pivot": str(h.is_pivot).lower(),
            "phrase_end": str(h.phrase_end).lower(), "form": h.form or "",
            "onset_float": "" if h.onset is None else float(h.onset),
            "duration_float": "" if h.duration is None else float(h.duration)})
    return rows


def write_harmony(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
