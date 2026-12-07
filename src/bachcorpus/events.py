"""Canonical event representation.

One row per note or rest. Time is exact (fractions.Fraction, whole-note units) and is serialised
as "n/d" strings; floats are only provided as a convenience column.

`voice_id` is the contrapuntal voice as encoded by the source, never a staff, instrument or MIDI
channel. `voice_source` says whether that identity was explicit in the encoding, inferred, or
ambiguous.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from fractions import Fraction

STEP_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def frac_str(x: Fraction | None) -> str | None:
    if x is None:
        return None
    return f"{x.numerator}/{x.denominator}"


def midi_from_spelling(step: str, alter: int, octave: int) -> int:
    return 12 * (octave + 1) + STEP_PC[step] + alter


@dataclass
class Event:
    transcription_id: str
    seq: int
    part_id: str
    staff: str | None
    voice_id: str
    voice_source: str  # explicit | inferred | ambiguous
    measure_label: str | None
    measure_index: int
    onset: Fraction
    duration: Fraction
    metric_position: Fraction | None
    is_rest: bool
    is_grace: bool = False
    is_chord_member: bool = False
    step: str | None = None
    alter: int | None = None
    octave: int | None = None
    midi: int | None = None
    tie: str | None = None  # start | stop | continue
    ornaments: list[str] = field(default_factory=list)
    articulations: list[str] = field(default_factory=list)
    fermata: bool = False
    lyric: str | None = None
    key_sig: str | None = None
    time_sig: str | None = None
    clef: str | None = None
    editorial: bool = False
    provenance: str | None = None
    warnings: list[str] = field(default_factory=list)

    @property
    def end(self) -> Fraction:
        return self.onset + self.duration

    @property
    def spelled(self) -> str | None:
        if self.step is None:
            return None
        acc = {-2: "--", -1: "-", 0: "", 1: "#", 2: "##"}.get(self.alter or 0, "?")
        return f"{self.step}{acc}{self.octave}"

    def to_row(self) -> dict:
        d = asdict(self)
        d["event_id"] = f"{self.transcription_id}:{self.seq}"
        for k in ("onset", "duration", "metric_position"):
            d[k] = frac_str(d[k])
        d["onset_float"] = float(self.onset)
        d["duration_float"] = float(self.duration)
        d["ornaments"] = ",".join(self.ornaments)
        d["articulations"] = ",".join(self.articulations)
        d["warnings"] = ";".join(self.warnings)
        return d


def write_events(events: list[Event], path) -> None:
    import polars as pl

    rows = [e.to_row() for e in events]
    df = pl.DataFrame(rows, infer_schema_length=None)
    path.parent.mkdir(parents=True, exist_ok=True)
    if str(path).endswith(".parquet"):
        df.write_parquet(path)
    else:
        df.write_csv(path, separator="\t")


def read_events(path) -> list[Event]:
    """Inverse of write_events for TSV files."""
    import csv

    def opt_int(x):
        return int(x) if x not in (None, "") else None

    def opt_frac(x):
        return Fraction(x) if x not in (None, "") else None

    out: list[Event] = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            out.append(Event(
                transcription_id=r["transcription_id"], seq=int(r["seq"]), part_id=r["part_id"],
                staff=r["staff"] or None, voice_id=r["voice_id"], voice_source=r["voice_source"],
                measure_label=r["measure_label"] or None, measure_index=int(r["measure_index"]),
                onset=Fraction(r["onset"]), duration=Fraction(r["duration"]),
                metric_position=opt_frac(r["metric_position"]), is_rest=r["is_rest"] == "true",
                is_grace=r["is_grace"] == "true", is_chord_member=r["is_chord_member"] == "true",
                step=r["step"] or None, alter=opt_int(r["alter"]), octave=opt_int(r["octave"]),
                midi=opt_int(r["midi"]), tie=r["tie"] or None,
                ornaments=[x for x in r["ornaments"].split(",") if x],
                articulations=[x for x in r["articulations"].split(",") if x],
                fermata=r["fermata"] == "true", lyric=r["lyric"] or None, key_sig=r["key_sig"] or None,
                time_sig=r["time_sig"] or None, clef=r["clef"] or None, editorial=r["editorial"] == "true",
                provenance=r["provenance"] or None,
                warnings=[x for x in r["warnings"].split(";") if x],
            ))
    return out
