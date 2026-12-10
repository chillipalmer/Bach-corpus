"""OMR page sets: one transcription made of per-page MusicXML files (see scripts/omr/run_omr.py).

index.json lists the pages in order. Each page is parsed on its own and the pages are joined end to end:
a page starts where the previous one ends (latest note or rest end), measure indices run on, and each
event's provenance names its page file. Voice ids are homr's staff voices, marked
`inferred`. Pages that homr could not read are reported as errors, so the
transcription fails validation instead of silently missing music.
"""

from __future__ import annotations

import json
from pathlib import Path

from .m21 import parse_music21


def parse_omr_pages(index_path: str | Path, tid: str):
    index_path = Path(index_path)
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    events, meta = [], {"warnings": [], "errors": [], "pages": len(idx["pages"])}
    offset, m_off, seq = 0, 0, 0
    for pg in idx["pages"]:
        if not pg.get("file") and "No staffs found" in (pg.get("error") or ""):
            meta["warnings"].append(f"page {pg['page_order']}: no staves found (blank or text page)")
            continue
        if not pg.get("file"):
            meta["errors"].append(f"page {pg['page_label'] or pg['page_order']}: no OMR output")
            continue
        if pg.get("shared_with_other_section"):
            meta["warnings"].append(f"page {pg['page_order']} also holds music of another section")
        ev, _ = parse_music21(index_path.parent / pg["file"], tid)
        if not ev:
            meta["warnings"].append(f"page {pg['page_order']}: no events")
            continue
        end = max(e.onset + e.duration for e in ev)
        last_m = max(e.measure_index for e in ev)
        for e in ev:
            e.onset += offset
            e.measure_index += m_off
            e.seq = seq
            seq += 1
            # homr gives one voice per staff (plus a few layer splits); that is not checked contrapuntal
            # voice identity, so it is marked inferred and the voice grade stays below A.
            e.voice_source = "inferred"
            e.provenance = f"omr:homr page {pg['page_order']} ({pg['file']})"
            events.append(e)
        offset += end
        m_off += last_m + 1
    return events, meta
