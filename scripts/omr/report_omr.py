"""Report on the OMR layer: reports/omr/omr_scaleup.md and reports/omr/omr_works.csv.

    python scripts/omr/report_omr.py omr/blb_map.yaml

Per work: BGA source, pages, pages without output, notes, and the bar-fill rate (share of measures
whose notated content fills exactly one bar of the time signature, per staff part). Bar fill is a
cheap, answer-key-free signal: a misread duration, a missed note value or a dropped tuplet usually
leaves a bar too long or too short. It does not see wrong pitches, so it is a screen, not a grade.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def bar_fill(mxl: Path) -> tuple[int, int]:
    from music21 import converter, stream
    s = converter.parse(str(mxl))
    ok = tot = 0
    for part in s.parts:
        for m in part.getElementsByClass(stream.Measure):
            try:
                want = m.barDuration.quarterLength
            except Exception:  # noqa: BLE001
                continue
            tot += 1
            have = max((v.highestTime for v in m.voices), default=0) if m.voices else m.highestTime
            ok += abs(have - want) < 1e-6
    return ok, tot


def main(map_path: Path):
    m = yaml.safe_load(map_path.read_text())
    res_path = ROOT / "reports/omr/omr_results.json"
    res = {mv["bwv"]: mv for mv in json.loads(res_path.read_text())["movements"]} if res_path.exists() else {}
    rows = []
    for w in m["works"]:
        idx_path = ROOT / "data/raw/omr_homr" / w["bwv"] / "index.json"
        if w.get("hold") or not idx_path.exists():
            rows.append({"bwv": w["bwv"], "bga": w["bga"], "section": w["label"], "batch": w.get("batch", 1),
                         "status": "held: " + w["hold"] if w.get("hold") else "not run"})
            continue
        idx = json.loads(idx_path.read_text())
        ok = tot = 0
        for p in idx["pages"]:
            if p.get("file"):
                a, b = bar_fill(idx_path.parent / p["file"])
                ok, tot = ok + a, tot + b
        r = res.get(w["bwv"], {})
        t = (r.get("transcriptions") or [{}])[0]
        v = t.get("validation", {})
        rows.append({"bwv": w["bwv"], "bga": w["bga"], "section": w["label"], "batch": w.get("batch", 1),
                     "status": "done", "transcription": t.get("id"),
                     "pages": len(idx["pages"]),
                     "pages_without_output": sum(1 for p in idx["pages"] if not p.get("file")),
                     "bga_pages": f"{idx['pages'][0]['page_label']}-{idx['pages'][-1]['page_label']}",
                     "notes": v.get("n_notes"), "bars": tot,
                     "bar_fill": round(ok / tot, 3) if tot else None,
                     "quality_grade": (t.get("grades") or {}).get("quality"),
                     "agreement_tobi": (t.get("grades") or {}).get("best_agreement"),
                     "broken_ties": v.get("broken_ties"), "overlaps": v.get("overlaps"),
                     "validation_ok": v.get("ok")})
    out = ROOT / "reports/omr"
    fields = ["bwv", "bga", "section", "batch", "status", "transcription", "pages", "pages_without_output",
              "bga_pages", "notes", "bars", "bar_fill", "quality_grade", "agreement_tobi",
              "broken_ties", "overlaps", "validation_ok"]
    with open(out / "omr_works.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)
    done = [r for r in rows if r["status"] == "done"]
    pages = sum(r["pages"] for r in done)
    notes = sum(r["notes"] or 0 for r in done)
    bars = sum(r["bars"] for r in done)
    fill = sum((r["bar_fill"] or 0) * r["bars"] for r in done) / bars if bars else 0
    lines = ["# OMR scale-up: works transcribed", "",
             f"{len(done)} works, {pages} BGA pages, {notes:,} notes, {bars:,} bars; bar fill {fill:.1%} overall.",
             "Each work is checked against Tobi's Notenarchiv (restricted tier, an independent hand encoding;",
             "its movement files are joined end to end): the grade follows pitch/onset agreement with it",
             "(A >= 99.5%, B >= 97%, C >= 90%, D below; validation errors cap at C). Low agreement can also",
             "come from the comparison itself (repeats written out on one side, alternative versions or",
             "page splits in Tobi's files), so D marks works to look at, not proof of a bad transcription.",
             "Grades: " + ", ".join(f"{g} {sum(1 for r in done if r['quality_grade'] == g)}" for g in "ABCD")
             + f"; {sum(1 for r in done if r['quality_grade'] == 'Unverified')} Unverified.",
             "Bar fill = share of bars whose content fills exactly one bar (a screen for rhythm errors, blind to",
             "pitch). Full table: omr_works.csv.", "",
             f"Validation: {sum(1 for r in done if r['validation_ok'])} pass; "
             f"{sum(1 for r in done if not r['validation_ok'])} fail (grade at most C), almost all on ties that lead "
             f"nowhere ({sum(r['broken_ties'] or 0 for r in done):,} in all; homr often reads a slur as a tie).",
             "",
             "| BWV | BGA | Section | Pages | Notes | Bar fill | Broken ties | Agreement with Tobi | Grade |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(done, key=lambda r: (r["bar_fill"] or 0)):
        fill = "" if r["bar_fill"] is None else format(r["bar_fill"], ".0%")
        lines.append(f"| {r['bwv']} | {r['bga']} | {r['section']} | {r['bga_pages']} | {r['notes'] or ''} | "
                     f"{fill} | {r['broken_ties']} | "
                     f"{'' if r['agreement_tobi'] is None else format(r['agreement_tobi'], '.1%')} | "
                     f"{r['quality_grade']} |")
    other = [r for r in rows if r["status"] != "done"]
    if other:
        lines += ["", "Not transcribed yet:", ""] + [f"- BWV {r['bwv']} (BGA {r['bga']}): {r['status']}" for r in other]
    (out / "omr_scaleup.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:4]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
