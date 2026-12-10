"""OMR candidate list (milestone M9): instrumental works with no transcription anywhere reachable.

Reads reports/bulk/missing_bwv.csv (from coverage_vs_bwv.py) and writes reports/omr/candidates.csv and
reports/omr/candidates.md. Vocal works are left out (they wait on KernScores), as are the Anhang and the
later additions. The BGA volume column is a genre-level hint of where to look in the Bach-Gesellschaft
Ausgabe; it must be checked against the volume index before scans are fetched.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PLAN = {  # genre: (priority, BGA volume hint, why)
    "Organ preludes and fugues": (1, "15, 38", "large free organ works; no open text at all"),
    "Organ trios": (1, "15, 38", "three independent voices, good test of voice separation"),
    "Organ sonatas": (1, "15", "trio texture, clean engraving"),
    "Other organ works": (1, "38", ""),
    "Organ partitas": (1, "40", ""),
    "Organ concertos": (1, "38", "arrangements of other composers' concertos: mark as bach_arrangement"),
    "Pedal exercise": (3, "38", ""),
    "Chamber, solo instrument": (1, "9, 27/1, 43/1", ""),
    "Chamber, several instruments": (1, "9, 43/1", ""),
    "Concertos": (1, "17, 21/1, 43/1", "orchestral scores: hardest for OMR"),
    "Keyboard concertos": (1, "17, 43/1", "orchestral scores: hardest for OMR"),
    "Orchestral suites": (2, "31/1", "orchestral scores: hardest for OMR"),
    "Organ chorale preludes": (2, "25/2, 40, 3", "many short pieces; quick wins once OMR is trusted"),
    "Keyboard fugues": (2, "36, 42", ""),
    "Preludes and fugues (incl. WTC)": (2, "36, 42", "non-WTC preludes and fugues"),
    "Keyboard preludes": (2, "36", ""),
    "Keyboard overtures": (2, "36, 42", ""),
    "Other keyboard suites": (2, "36, 42", ""),
    "Keyboard sonatas": (2, "42", ""),
    "Variations": (2, "36, 42", ""),
    "Canons": (3, "45/1", "short; often puzzle notation that needs resolving by hand"),
}


def main():
    rows = list(csv.DictReader(open(ROOT / "reports/bulk/missing_bwv.csv", encoding="utf-8")))
    out = []
    for r in rows:
        p = PLAN.get(r["genre"])
        if p:
            out.append({"bwv": r["bwv"], "genre": r["genre"], "priority": p[0], "bga_volume_hint": p[1],
                        "note": p[2]})
    out.sort(key=lambda r: (r["priority"], r["genre"], int("".join(c for c in r["bwv"] if c.isdigit()) or 0)))
    d = ROOT / "reports" / "omr"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "candidates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    c = Counter((r["priority"], r["genre"]) for r in out)
    lines = ["# OMR candidates: instrumental works with no transcription", "",
             f"{len(out)} works. Vocal works wait on KernScores; the Anhang and later additions are left out.",
             "BGA volume = genre-level hint, to be checked against the volume index.", "",
             "| Priority | Genre | Works | BGA volumes (hint) | Note |", "|---|---|---|---|---|"]
    for (prio, genre), n in sorted(c.items()):
        lines.append(f"| {prio} | {genre} | {n} | {PLAN[genre][1]} | {PLAN[genre][2]} |")
    (d / "candidates.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
