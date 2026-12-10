"""OMR pilot (milestone M9): run OMR engines on public-domain BGA page scans and score the output
against a checked transcription of the same music.

Usage:
    python scripts/evaluation/omr_benchmark.py omr/pilot.yaml [--engines audiveris,homr,oemer] [--jobs 2]

pilot.yaml lists pages:
    pages:
      - id: bwv772-p1
        image: data/cache/omr/scans/bwv772-p1.png   # page image (300 dpi), not committed
        sha256: ...                                   # of the source PDF/image, from the download manifest
        source: "IMSLP #NNNNN, BGA vol. 3"
        ground_truth: T000123                         # transcription ID with grade A/B in the open core
        bwv: "772"
    engines:
      audiveris: /path/to/Audiveris            # command for each engine
      homr: /path/to/homr
      oemer: /path/to/oemer

Scoring. A page covers only part of a movement, so the ground truth is cut to the stretch the OMR
output covers: both note lists are ordered by (onset, pitch) and aligned with difflib on MIDI pitch.
Reported per page and engine:
  - note_recall: matched notes / ground-truth notes in the covered stretch (first to last matched note)
  - note_precision: matched notes / OMR notes
  - onset_agreement: share of matched notes whose onset, relative to the first matched note, is the same
    in both (rhythm right, not just pitch)
  - voices_found / voices_expected: main voices in the OMR output vs the ground truth
Results go to reports/omr/pilot.json and reports/omr/pilot.md. OMR output files go to
data/cache/omr/out/ (not committed).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from bachcorpus.events import read_events  # noqa: E402
from bachcorpus.m21 import parse_music21  # noqa: E402

OUT = ROOT / "data" / "cache" / "omr" / "out"


def run_engine(engine: str, cmd: str, image: Path, out_dir: Path,
               timeout: int = 1800) -> tuple[Path | None, str, float]:
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if engine == "audiveris":
        args = [cmd, "-batch", "-export", "-output", str(out_dir), str(image)]
        expect = [out_dir / f"{image.stem}.mxl", out_dir / image.stem / f"{image.stem}.mxl"]
        cwd = out_dir
    elif engine == "homr":
        local = out_dir / image.name
        if not local.exists():
            local.symlink_to(image.resolve())
        args = [cmd, str(local)]
        expect = [out_dir / f"{image.stem}.musicxml"]
        cwd = out_dir
    elif engine == "oemer":
        args = [cmd, "-o", str(out_dir), str(image)]
        expect = [out_dir / f"{image.stem}.musicxml"]
        cwd = out_dir
    else:
        raise ValueError(engine)
    try:
        p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        log = (p.stdout + p.stderr)[-2000:]
    except subprocess.TimeoutExpired:
        return None, "timeout", time.time() - t0
    for e in expect:
        if e.exists():
            return e, log, time.time() - t0
    return None, log, time.time() - t0


def _seq(events):
    notes = sorted((e for e in events if not e.is_rest and e.midi is not None and not e.is_grace),
                   key=lambda e: (e.onset, e.midi))
    return notes


def score(omr_events, gt_events) -> dict:
    a, b = _seq(omr_events), _seq(gt_events)
    if not a:
        return {"omr_notes": 0, "note_recall": 0.0, "note_precision": 0.0, "onset_agreement": None}
    sm = SequenceMatcher(None, [n.midi for n in a], [n.midi for n in b], autojunk=False)
    pairs = [(blk.a + k, blk.b + k) for blk in sm.get_matching_blocks() for k in range(blk.size)]
    if not pairs:
        return {"omr_notes": len(a), "note_recall": 0.0, "note_precision": 0.0, "onset_agreement": None}
    # Ground-truth stretch the page covers: drop stray matches far from the main run.
    bi = sorted(j for _, j in pairs)
    lo, hi = bi[len(bi) // 20], bi[-1 - len(bi) // 20]
    pairs = [(i, j) for i, j in pairs if lo <= j <= hi]
    window = hi - lo + 1
    a0, b0 = a[pairs[0][0]].onset, b[pairs[0][1]].onset
    on_ok = sum(1 for i, j in pairs if a[i].onset - a0 == b[j].onset - b0)
    return {"omr_notes": len(a), "gt_notes_in_window": window, "matched": len(pairs),
            "note_recall": round(len(pairs) / window, 4), "note_precision": round(len(pairs) / len(a), 4),
            "onset_agreement": round(on_ok / len(pairs), 4),
            "voices_found": len({e.voice_id for e in omr_events if not e.is_rest}),
            "voices_expected": len({e.voice_id for e in gt_events if not e.is_rest})}


def gt_events(tid: str):
    for d in (ROOT / "data/canonical/events", ROOT / "data/restricted/canonical/events"):
        p = d / f"{tid}.tsv"
        if p.exists():
            return read_events(p)
    raise FileNotFoundError(tid)


def one(job):
    page, engine, cmd = job
    image = (ROOT / page["image"]) if not Path(page["image"]).is_absolute() else Path(page["image"])
    out, log, secs = run_engine(engine, cmd, image, OUT / engine / page["id"])
    res = {"page": page["id"], "engine": engine, "bwv": page.get("bwv"), "seconds": round(secs, 1)}
    if out is None:
        return {**res, "status": "failed", "log_tail": log[-400:]}
    try:
        ev, _ = parse_music21(out, f"OMR-{engine}-{page['id']}")
    except Exception as exc:  # noqa: BLE001
        return {**res, "status": "unreadable output", "error": str(exc)[:300]}
    return {**res, "status": "ok", **score(ev, gt_events(page["ground_truth"]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path)
    ap.add_argument("--engines", default="audiveris,homr,oemer")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    engines = a.engines.split(",")
    jobs = [(p, e, cfg["engines"][e]) for p in cfg["pages"] for e in engines]
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        results = list(ex.map(one, jobs))
    out = ROOT / "reports" / "omr"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pilot.json").write_text(json.dumps({"pages": cfg["pages"], "results": results}, indent=1))
    lines = ["# OMR pilot: accuracy on public-domain BGA pages", "",
             "Scored against checked transcriptions (see scripts/evaluation/omr_benchmark.py for the method).", "",
             "| Page | Engine | Status | Recall | Precision | Onsets right | Voices found / expected | Seconds |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        if r["status"] != "ok":
            lines.append(f"| {r['page']} | {r['engine']} | {r['status']} | | | | | {r['seconds']} |")
            continue
        lines.append(f"| {r['page']} | {r['engine']} | ok | {r['note_recall']:.1%} | {r['note_precision']:.1%} | "
                     f"{(r['onset_agreement'] or 0):.1%} | {r.get('voices_found')} / {r.get('voices_expected')} | "
                     f"{r['seconds']} |")
    lines += ["", "## Mean by engine", "", "| Engine | Pages ok | Recall | Precision | Onsets right |",
              "|---|---|---|---|---|"]
    for e in engines:
        rs = [r for r in results if r["engine"] == e and r["status"] == "ok"]
        if rs:
            def m(k, rs=rs):
                return sum(r[k] or 0 for r in rs) / len(rs)
            lines.append(f"| {e} | {len(rs)}/{sum(1 for r in results if r['engine'] == e)} | "
                         f"{m('note_recall'):.1%} | {m('note_precision'):.1%} | {m('onset_agreement'):.1%} |")
        else:
            lines.append(f"| {e} | 0 | | | |")
    (out / "pilot.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
