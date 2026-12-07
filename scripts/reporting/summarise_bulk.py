"""Summarise reports/bulk/bulk_results.json into coverage and quality reports.

Writes reports/bulk/{summary.md, transcriptions.csv, movements.csv, coverage.csv}. Statistics and
locations only; no note content from restricted sources.

Coverage is reported per BWV range (genre group). The denominator is the BWV number range, which is an
approximation: a complete work list (BWV3 / Bach Digital) is not yet machine-readable here.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
R = json.loads((root / "reports/bulk/bulk_results.json").read_text())
works = {w["id"]: w for w in map(json.loads, (root / "catalogue/works.jsonl").read_text().splitlines())}
out = root / "reports/bulk"

GROUPS = [("Cantatas", 1, 224), ("Motets", 225, 231), ("Masses, Passions, Oratorios", 232, 249),
          ("Chorales and songs", 250, 524), ("Organ works", 525, 771), ("Keyboard works", 772, 994),
          ("Lute works", 995, 1000), ("Solo violin, cello, flute", 1001, 1013), ("Chamber music", 1014, 1040),
          ("Concertos", 1041, 1065), ("Orchestral suites", 1066, 1071), ("Canons", 1072, 1078),
          ("Musical Offering, Art of Fugue", 1079, 1080), ("Later additions (BWV 1081+)", 1081, 1200)]


def group_of(bwv: str) -> str:
    if bwv.startswith("Anh"):
        return "BWV Anhang"
    m = re.match(r"(\d+)", bwv)
    n = int(m.group(1)) if m else -1
    for name, lo, hi in GROUPS:
        if lo <= n <= hi:
            return name
    return "Other"


def rank(g):
    return "DCBA".find(g) if g in ("A", "B", "C", "D") else -1


trows, mrows = [], []
for m in R["movements"]:
    wid = m["movement_id"].split(".")[0]
    w = works.get(wid, {})
    wb = w.get("bwv", "")
    ts = m["transcriptions"]
    ok = [t for t in ts if "validation" in t]
    open_ok = [t for t in ok if t.get("tier") == "open_core" and not t.get("arrangement")]
    best = lambda ts_, k: max((t["grades"][k] for t in ts_), key=rank, default=None)  # noqa: E731
    agreements = [c["pitch_onset_agreement"] for c in m["comparisons"]]
    mrows.append({
        "movement_id": m["movement_id"], "bwv": m["bwv"], "work_bwv": wb, "group": group_of(wb), "title": m["title"],
        "nominal_voices": m["nominal_voices"], "transcriptions": len(ts), "converted": len(ok),
        "open_transcriptions": len(open_ok),
        "best_open_quality": best(open_ok, "quality") if open_ok else None,
        "best_open_voice": best(open_ok, "voice") if open_ok else None,
        "best_quality_any": best(ok, "quality") if ok else None,
        "max_agreement": max(agreements) if agreements else None,
        "voice_separated_layer": any("voice_separation" in t for t in ts),
    })
    for t in ts:
        v, g = t.get("validation", {}), t.get("grades", {})
        trows.append({
            "transcription": t["id"], "movement_id": m["movement_id"], "bwv": m["bwv"], "source": t["source"],
            "tier": t.get("tier"), "licence": t.get("licence"), "format": t["format"],
            "arrangement": t.get("arrangement", ""), "match_status": t.get("match_status", ""),
            "notes": v.get("n_notes"), "main_voices": len(v.get("main_voices", [])),
            "errors": len(v.get("errors", [])), "explicit_voice_share": g.get("explicit_voice_share"),
            "best_agreement": g.get("best_agreement"), "voice_consistency": g.get("voice_consistency"),
            "voice_grade": g.get("voice"), "quality_grade": g.get("quality"),
            "timeline_drift": g.get("timeline_drift"),
            "voice_separated": "voice_separation" in t, "error": t.get("error", "")})


def write_csv(name, rows):
    with open(out / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


write_csv("transcriptions.csv", trows)
write_csv("movements.csv", mrows)

cov = defaultdict(lambda: Counter())
for r in mrows:
    c = cov[r["group"]]
    c["movements"] += 1
    c["works"] += 0
    c["with_open"] += r["open_transcriptions"] > 0
    c["open_quality_AB"] += r["best_open_quality"] in ("A", "B")
    c["open_voice_A"] += r["best_open_voice"] == "A"
    c["verified_any"] += r["best_quality_any"] in ("A", "B")
    c["restricted_only"] += r["open_transcriptions"] == 0 and r["converted"] > 0
work_bwvs = defaultdict(set)
for r in mrows:
    work_bwvs[r["group"]].add(r["work_bwv"])
covrows = []
for name, lo, hi in GROUPS + [("BWV Anhang", 0, -1), ("Other", 0, -1)]:
    c = cov.get(name, Counter())
    covrows.append({"group": name, "bwv_range": f"{lo}-{hi}" if hi >= lo else "",
                    "works_with_data": len(work_bwvs[name]),
                    "movements": c["movements"], "movements_with_open_text": c["with_open"],
                    "open_quality_A_or_B": c["open_quality_AB"], "open_voice_grade_A": c["open_voice_A"],
                    "verified_A_or_B_any_tier": c["verified_any"], "restricted_only": c["restricted_only"]})
write_csv("coverage.csv", covrows)

tc = Counter((t["tier"], t["quality_grade"]) for t in trows if t["quality_grade"])
vc = Counter((t["tier"], t["voice_grade"]) for t in trows if t["voice_grade"])
fails = [t for t in trows if t["error"]]
src = Counter(t["source"] for t in trows)
n_open = sum(1 for t in trows if t["tier"] == "open_core")
n_res = sum(1 for t in trows if t["tier"] == "restricted_local")
lines = ["# Phase 1 bulk run: summary", "",
         f"Movements: {len(mrows)}. Transcriptions: {len(trows)} ({n_open} open, {n_res} restricted, "
         f"{len(fails)} failed to convert).",
         f"Comparisons: {sum(len(m['comparisons']) for m in R['movements'])}.", "",
         "## Coverage by BWV range", "",
         "| Group | Works | Movements | With open text | Open quality A/B | Open voice A | Verified A/B (any tier) |",
         "|---|---|---|---|---|---|---|"]
for r in covrows:
    if r["movements"]:
        lines.append(f"| {r['group']} | {r['works_with_data']} | {r['movements']} | {r['movements_with_open_text']} | "
                     f"{r['open_quality_A_or_B']} | {r['open_voice_grade_A']} | {r['verified_A_or_B_any_tier']} |")
lines += ["", "Quality grade A/B needs an independent second transcription that agrees (>=97% pitch+onset);",
          "movements with a single source stay Unverified however clean they are.", "",
          "## Grades by tier", "", "| Tier | Quality A | B | C | D | Unverified | Voice A | B | C |",
          "|---|---|---|---|---|---|---|---|---|"]
for tier in ("open_core", "restricted_local"):
    q = [tc[(tier, g)] for g in ("A", "B", "C", "D", "Unverified")]
    v = [vc[(tier, g)] for g in ("A", "B", "C")]
    lines.append(f"| {tier} | " + " | ".join(map(str, q + v)) + " |")
lines += ["", "## Transcriptions per source", "", "| Source | Transcriptions |", "|---|---|"]
lines += [f"| {s} | {n} |" for s, n in src.most_common()]
lines += ["", "## Conversion failures", ""]
for s, n in Counter(t["source"] for t in fails).most_common():
    lines.append(f"- {s}: {n}")
(out / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
