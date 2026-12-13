"""File sets: one transcription made of several MusicXML files played end to end.

Used where a source splits a work that another source holds as one stream, e.g. Tobi's Notenarchiv
gives one file per movement while the OMR layer reads a BGA section as one stream. The set's index.json
lists the files in order ({"files": ["a.musicxml", ...]}, paths relative to the index). Each file is
parsed on its own and joined like OMR pages: a file starts where the previous one ends, measure indices
run on, and each event's provenance names its file.
"""

from __future__ import annotations

import json
from pathlib import Path

from .m21 import parse_music21


def parse_file_set(index_path: str | Path, tid: str):
    index_path = Path(index_path)
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    events, meta = [], {"warnings": [], "errors": [], "files": len(idx["files"])}
    offset, m_off, seq = 0, 0, 0
    for f in idx["files"]:
        ev, m = parse_music21(index_path.parent / f, tid)
        meta["warnings"] += [f"{Path(f).name}: {w}" for w in m.get("warnings", [])][:5]
        meta["errors"] += [f"{Path(f).name}: {e}" for e in m.get("errors", [])][:5]
        if not ev:
            meta["warnings"].append(f"{Path(f).name}: no events")
            continue
        end = max(e.onset + e.duration for e in ev)
        last_m = max(e.measure_index for e in ev)
        for e in ev:
            e.onset += offset
            e.measure_index += m_off
            e.seq = seq
            seq += 1
            e.provenance = f"{e.provenance or ''} [{Path(f).name}]".strip()
            events.append(e)
        offset += end
        m_off += last_m + 1
    return events, meta
