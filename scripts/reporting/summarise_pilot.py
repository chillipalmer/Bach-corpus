"""Summarise reports/pilot/pilot_results.json into reports/pilot/summary.{md,csv}.

Only statistics and locations are written; no note content from restricted sources.
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
R = json.loads((root / "reports/pilot/pilot_results.json").read_text())

CHORALE_SOURCES = {"sapp370", "cc389", "dcml_chorales", "music21"}
GROUP = lambda m: ("chorale" if {t["source"] for t in m["transcriptions"]} & CHORALE_SOURCES else
                   "invention" if "Invention" in m["title"] else "sinfonia" if "Sinfonia" in m["title"] else
                   "wtc fugue" if "WTC" in m["title"] else "art of fugue" if "Contrapunctus" in m["title"] else "other")

rows = []
for m in R["movements"]:
    for t in m["transcriptions"]:
        v = t.get("validation", {})
        g = t.get("grades", {})
        rows.append({
            "movement_id": m["movement_id"], "bwv": m["bwv"], "title": m["title"], "group": GROUP(m),
            "transcription": t["id"], "source": t["source"], "tier": t.get("tier"), "format": t["format"],
            "notes": v.get("n_notes"), "main_voices": len(v.get("main_voices", [])),
            "nominal_voices": m["nominal_voices"],
            "explicit_voice_share": g.get("explicit_voice_share"), "errors": len(v.get("errors", [])),
            "ornaments": v.get("n_ornaments"), "ties": v.get("n_ties"),
            "best_agreement": g.get("best_agreement"), "voice_consistency": g.get("voice_consistency"),
            "voice_grade": g.get("voice"), "quality_grade": g.get("quality"), "error": t.get("error", ""),
        })
out = root / "reports/pilot"
with open(out / "summary.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

comp_rows = []
for m in R["movements"]:
    for c in m["comparisons"]:
        comp_rows.append({"movement_id": m["movement_id"], "group": GROUP(m), **{k: c[k] for k in (
            "a", "b", "notes_a", "notes_b", "matched", "transposition", "pitch_onset_agreement",
            "spelling_agreement", "duration_agreement", "tie_agreement", "voice_consistency", "only_a", "only_b")}})
with open(out / "comparisons.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(comp_rows[0]))
    w.writeheader()
    w.writerows(comp_rows)

by = defaultdict(list)
for r in rows:
    by[(r["group"], r["source"])].append(r)
lines = ["| Group | Source | Tier | Transcriptions | Notes | Voice grades | Quality grades | Median agreement "
         "| Median voice consistency |",
         "|---|---|---|---|---|---|---|---|---|"]


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    return xs[len(xs) // 2] if xs else None


for (grp, src), rs in sorted(by.items()):
    vg = Counter(r["voice_grade"] for r in rs)
    qg = Counter(r["quality_grade"] for r in rs)
    lines.append(f"| {grp} | {src} | {rs[0]['tier']} | {len(rs)} | {sum(r['notes'] or 0 for r in rs)} | "
                 f"{', '.join(f'{k}:{v}' for k, v in sorted(vg.items(), key=str))} | "
                 f"{', '.join(f'{k}:{v}' for k, v in sorted(qg.items(), key=str))} | "
                 f"{med([r['best_agreement'] for r in rs])} | {med([r['voice_consistency'] for r in rs])} |")
(out / "summary.md").write_text("# Pilot summary (generated)\n\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
