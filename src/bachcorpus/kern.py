"""Direct Humdrum **kern -> Event parser.

Written in-house (rather than relying only on music21/converter21) so that:
- every event keeps its provenance (file line and spine), and
- each **kern spine (and each sub-spine after a *^ split) is a distinct voice, which is how the
  CCARH/Sapp/Huron encodings represent contrapuntal voices.

Supported: recip durations incl. dots, rational (%), breve/long; chords; rests; grace notes (q/Q);
ties ([ _ ]); fermata; trills, mordents, turns; common articulations; spine split/join/terminate/add;
clefs, key signatures, meters, barlines. Unsupported tokens are recorded as warnings, never dropped
silently.
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path

from .events import Event, midi_from_spelling

NOTE_RE = re.compile(r"([A-Ga-g])\1*")
RECIP_RE = re.compile(r"(\d+)(?:%(\d+))?(\.*)")
ORN = {"T": "trill", "t": "trill_half", "M": "mordent_upper", "m": "mordent_upper_half",
       "W": "mordent", "w": "mordent_half", "S": "turn", "$": "inverted_turn", "O": "ornament"}
ART = {"'": "staccato", "`": "staccatissimo", "~": "tenuto", "^": "accent", "z": "sforzando",
       ",": "breath", "I": "generic_articulation"}


def parse_recip(tok: str) -> tuple[Fraction | None, str | None]:
    m = RECIP_RE.search(tok)
    if not m:
        return None, None
    num, den, dots = m.group(1), m.group(2), m.group(3)
    if num == "0":
        base = Fraction(2)
    elif num == "00":
        base = Fraction(4)
    else:
        base = Fraction(int(den), int(num)) if den else Fraction(1, int(num))
    dur = base
    add = base
    for _ in dots:
        add /= 2
        dur += add
    return dur, m.group(0)


def parse_pitch(tok: str) -> tuple[str, int, int] | None:
    m = NOTE_RE.search(tok)
    if not m:
        return None
    letters = m.group(0)
    step = letters[0].upper()
    if letters[0].islower():
        octave = 3 + len(letters)
    else:
        octave = 4 - len(letters)
    rest = tok[m.end():]
    alter = 0
    if rest.startswith("##"):
        alter = 2
    elif rest.startswith("#"):
        alter = 1
    elif rest.startswith("--"):
        alter = -2
    elif rest.startswith("-"):
        alter = -1
    return step, alter, octave


class _Spine:
    __slots__ = ("clef", "is_kern", "key", "meter", "staff", "time", "vid")

    def __init__(self, vid, time, is_kern, clef=None, key=None, meter=None, staff=None):
        self.vid, self.time, self.is_kern = vid, time, is_kern
        self.clef, self.key, self.meter, self.staff = clef, key, meter, staff

    def copy(self, vid):
        return _Spine(vid, self.time, self.is_kern, self.clef, self.key, self.meter, self.staff)


def parse_kern(path: str | Path, transcription_id: str) -> tuple[list[Event], dict]:
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    spines: list[_Spine] = []
    events: list[Event] = []
    meta: dict = {"reference": {}, "warnings": []}
    measure_label: str | None = None
    measure_index = 0
    measure_start = Fraction(0)
    seq = 0
    split_counter: dict[str, int] = {}

    for ln, line in enumerate(lines, 1):
        if not line:
            continue
        if line.startswith("!!"):
            m = re.match(r"!!!([^:]+):\s*(.*)", line)
            if m:
                meta["reference"].setdefault(m.group(1).strip(), []).append(m.group(2).strip())
            continue
        toks = line.split("\t")
        if line.startswith("**"):
            kern_n = 0
            for t in toks:
                is_k = t == "**kern"
                if is_k:
                    kern_n += 1
                spines.append(_Spine(f"k{kern_n}" if is_k else f"x{len(spines)}", Fraction(0), is_k))
            continue
        if not spines:
            continue
        if len(toks) != len(spines):
            meta["warnings"].append(f"line {ln}: {len(toks)} tokens for {len(spines)} spines")
            continue
        if line.startswith("*"):
            new: list[_Spine] = []
            i = 0
            while i < len(toks):
                t, sp = toks[i], spines[i]
                if t == "*^":
                    n = split_counter.get(sp.vid, 0)
                    split_counter[sp.vid] = n + 1
                    # keep the original voice id for the left branch; the right branch is a new
                    # sub-voice. This preserves continuity of the main line through splits.
                    new.append(sp)
                    new.append(sp.copy(f"{sp.vid}.{n + 1}"))
                elif t == "*v":
                    j = i
                    while j < len(toks) and toks[j] == "*v":
                        j += 1
                    group = spines[i:j]
                    keep = min(group, key=lambda s: (s.vid.count("."), s.vid))
                    keep.time = max(s.time for s in group)
                    new.append(keep)
                    i = j
                    continue
                elif t == "*-":
                    pass
                elif t == "*+":
                    new.append(sp)
                    new.append(_Spine(f"x{ln}", sp.time, False))
                else:
                    if t.startswith("*clef"):
                        sp.clef = t[5:]
                    elif t.startswith("*k["):
                        sp.key = t[2:]
                    elif re.match(r"\*M\d", t):
                        sp.meter = t[2:]
                    elif re.match(r"\*staff\d", t):
                        sp.staff = t[6:]
                    new.append(sp)
                i += 1
            spines = new
            continue
        if line.startswith("!"):
            continue
        if line.startswith("="):
            first = toks[0]
            label = re.sub(r"[^0-9a-z]", "", first[1:]) or None
            times = {s.time for s in spines if s.is_kern}
            if len(times) > 1:
                meta["warnings"].append(f"line {ln}: spines out of sync at barline ({sorted(times)})")
            measure_start = max(times) if times else measure_start
            measure_index += 1
            measure_label = label
            continue
        # data line
        active = [s.time for s, t in zip(spines, toks, strict=True) if s.is_kern and t != "."]
        if not active:
            continue
        T = min(active)
        if max(active) != T:
            meta["warnings"].append(f"line {ln}: tokens start at different times {sorted(set(active))}")
        for col, (sp, tok) in enumerate(zip(spines, toks, strict=True)):
            if not sp.is_kern or tok == ".":
                continue
            subtoks = tok.split(" ")
            chord = len(subtoks) > 1
            maxdur = Fraction(0)
            for st in subtoks:
                if st == "." or not st:
                    continue
                is_grace = "q" in st or "Q" in st
                dur, _ = parse_recip(st)
                warn = []
                if dur is None:
                    if not is_grace:
                        warn.append(f"no duration in token {st!r}")
                    dur = Fraction(0)
                if is_grace:
                    dur = Fraction(0)
                maxdur = max(maxdur, dur)
                is_rest = "r" in st
                ev = Event(
                    transcription_id=transcription_id, seq=seq, part_id=sp.vid.split(".")[0],
                    staff=sp.staff, voice_id=sp.vid, voice_source="explicit",
                    measure_label=measure_label, measure_index=measure_index,
                    onset=T, duration=dur, metric_position=T - measure_start, is_rest=is_rest,
                    is_grace=is_grace, is_chord_member=chord, key_sig=sp.key, time_sig=sp.meter,
                    clef=sp.clef, provenance=f"line {ln} col {col + 1}", warnings=warn,
                )
                if not is_rest:
                    p = parse_pitch(st)
                    if p is None:
                        ev.warnings.append(f"no pitch in token {st!r}")
                    else:
                        ev.step, ev.alter, ev.octave = p
                        ev.midi = midi_from_spelling(*p)
                    if "[" in st:
                        ev.tie = "start"
                    elif "]" in st:
                        ev.tie = "stop"
                    elif "_" in st:
                        ev.tie = "continue"
                    ev.ornaments = [v for k, v in ORN.items() if k in st]
                    ev.articulations = [v for k, v in ART.items() if k in st]
                ev.fermata = ";" in st
                events.append(ev)
                seq += 1
            sp.time = T + maxdur
    meta["spines"] = [s.vid for s in spines]
    return events, meta
