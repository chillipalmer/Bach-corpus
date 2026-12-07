"""MuseScore 3 (.mscx) -> Event, via the DCML `ms3` parser.

ms3 is GPL-3 and is used as an optional dependency (`pip install bachcorpus[convert]`).

Voice identity: MuseScore stores up to four voices per staff. The voice id is `s{staff}v{voice}`;
it is `explicit` because the encoder chose the voice, but whether a MuseScore voice equals a
contrapuntal voice depends on the encoder (e.g. two SATB voices sharing a staff), so the
transcription-level voice grade, not this field, carries that judgement.

Not yet extracted (recorded as a warning on the first event): ornaments, articulations, lyrics.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .events import Event, midi_from_spelling

FIFTHS = ["F", "C", "G", "D", "A", "E", "B"]


def tpc_to_spelling(tpc: int) -> tuple[str, int]:
    idx = (tpc + 1) % 7
    alter = (tpc + 1) // 7
    return FIFTHS[idx], alter


def _frac(x) -> Fraction:
    return Fraction(str(x))


def parse_mscx(path: str | Path, transcription_id: str) -> tuple[list[Event], dict]:
    import logging

    import ms3

    logging.getLogger("ms3").setLevel(logging.ERROR)
    score = ms3.Score(str(path), level="c")
    notes = score.mscx.notes()
    rests = score.mscx.rests()
    measures = score.mscx.measures()
    meta = {"warnings": ["ms3 path: ornaments, articulations and lyrics not extracted in pilot"]}
    rows = []
    for kind, df in (("note", notes), ("rest", rests)):
        if df is None:
            continue
        for r in df.to_dicts() if hasattr(df, "to_dicts") else df.to_dict("records"):
            rows.append((kind, r))
    events = rows_to_events(rows, transcription_id)
    meta["n_measures"] = len(measures) if measures is not None else None
    return events, meta


def parse_notes_tsv(path: str | Path, transcription_id: str) -> tuple[list[Event], dict]:
    """Read a pre-extracted ms3 `*.notes.tsv` (as published by DCML / Chorale Corpus). Notes only."""
    import csv

    with open(path, encoding="utf-8") as fh:
        rows = [("note", r) for r in csv.DictReader(fh, delimiter="\t")]
    return rows_to_events(rows, transcription_id), {"warnings": ["published notes.tsv: no rests"]}


def rows_to_events(rows, transcription_id: str) -> list[Event]:
    # quarterbeats_all_endings is the written-order timeline (all volta endings laid out in sequence);
    # plain `quarterbeats` is empty for notes in first endings.
    def qb(r):
        v = r.get("quarterbeats_all_endings")
        return _frac(v if v not in (None, "") else r["quarterbeats"])

    rows.sort(key=lambda kr: (qb(kr[1]), int(kr[1]["staff"]), int(kr[1]["voice"])))
    events: list[Event] = []
    for seq, (kind, r) in enumerate(rows):
        onset = qb(r) / 4
        dur = _frac(r["duration"])
        ev = Event(
            transcription_id=transcription_id, seq=seq, part_id=f"s{r['staff']}", staff=str(r["staff"]),
            voice_id=f"s{r['staff']}v{r['voice']}", voice_source="explicit",
            measure_label=str(r["mn"]), measure_index=int(r["mc"]), onset=onset, duration=dur,
            metric_position=_frac(r["mn_onset"]), is_rest=(kind == "rest"),
            time_sig=str(r.get("timesig")), provenance=f"mc {r['mc']} staff {r['staff']} voice {r['voice']}",
        )
        if kind == "note":
            step, alter = tpc_to_spelling(int(r["tpc"]))
            ev.step, ev.alter = step, alter
            ev.octave = int(r["octave"])
            ev.midi = midi_from_spelling(step, alter, ev.octave)
            if ev.midi != int(r["midi"]):
                ev.warnings.append(f"spelling/midi mismatch: {ev.spelled} vs midi {r['midi']}")
            t = r.get("tied")
            if t is not None and str(t) not in ("<NA>", "nan", "None", ""):
                ev.tie = {1: "start", 0: "continue", -1: "stop"}.get(int(t))
            ev.is_chord_member = False
        events.append(ev)
    return events
