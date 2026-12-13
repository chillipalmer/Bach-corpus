"""Coverage of the corpus against a full BWV work list.

Reference list: github.com/albertms10/bachproject data/csv/*.csv (BWV, BC, title, genre per work),
pinned commit below. The repository states no licence, so it is used as a reference only: nothing
from it is committed except BWV numbers and counts. Lost works and fragments (file 38) and collection
ranges (file 39, rows like "1001-1006") are left out of the denominator.

Usage: python scripts/reporting/coverage_vs_bwv.py PATH_TO_BACHPROJECT_CLONE
Writes reports/bulk/coverage_bwv.md and reports/bulk/missing_bwv.csv (BWV numbers and genre only).
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

PINNED = "c2a5b93328848fa092498f0ed6bded30d101f5b5"
ROOT = Path(__file__).resolve().parents[2]
GENRE_EN = {"1": "Cantatas", "2": "Motets", "3": "Masses", "4": "Passions and oratorios", "5": "Chorales",
            "6": "Arias", "7": "Sacred songs", "8": "Quodlibet", "9": "Organ sonatas",
            "10": "Organ preludes and fugues",
            "11": "Organ trios", "12": "Other organ works", "13": "Organ concertos", "14": "Pedal exercise",
            "15": "Organ chorale preludes", "16": "Organ partitas", "17": "Inventions", "18": "Sinfonias",
            "19": "Duets", "20": "English suites", "21": "French suites", "22": "Other keyboard suites",
            "23": "Keyboard partitas", "24": "Keyboard overtures", "25": "Preludes and fugues (incl. WTC)",
            "26": "Keyboard preludes", "27": "Keyboard fugues", "28": "Keyboard sonatas", "29": "Keyboard concertos",
            "30": "Variations", "31": "Chamber, solo instrument", "32": "Chamber, several instruments",
            "33": "Concertos", "34": "Orchestral suites", "35": "Canons", "36": "Musical Offering, Art of Fugue",
            "37": "Later additions (BWV 1081+)"}


def norm(b: str) -> str:
    b = b.strip().split("\n")[0].replace(" ", "")
    m = re.match(r"^(Anh\.)?0*(\d+)([a-z]?)", b)
    return (("Anh." if m.group(1) else "") + m.group(2) + m.group(3)) if m else b


def main(clone: Path):
    head = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    if head != PINNED:
        raise SystemExit(f"reference list at {head}, expected {PINNED}")
    ref = []
    for f in sorted((clone / "data/csv").glob("*.csv")):
        num = f.name.split("-")[0]
        if num == "39":
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            b = r["BWV"]
            if re.search(r"[–-]\d", b.split("\n")[0][1:]):  # a range row, not one work
                continue
            ref.append((norm(b), "BWV Anhang (doubtful, spurious, lost)" if num == "38" else GENRE_EN.get(num, num)))
    works = [json.loads(x) for x in (ROOT / "catalogue/works.jsonl").read_text().splitlines()]
    res = json.loads((ROOT / "reports/bulk/bulk_results.json").read_text())
    omr_path = ROOT / "reports/omr/omr_results.json"  # OMR layer (scripts/omr), open tier, Unverified
    omr = json.loads(omr_path.read_text())["movements"] if omr_path.exists() else []
    tobi_path = ROOT / "reports/tobi/tobi_results.json"  # Tobi's Notenarchiv layer (scripts/tobi), restricted
    tobi = json.loads(tobi_path.read_text())["movements"] if tobi_path.exists() else []
    by_work = defaultdict(list)
    for m in res["movements"] + omr + tobi:
        by_work[m["movement_id"].split(".")[0]].append(m)
    status: dict[str, str] = {}
    omr_only = set()
    for w in works:
        mvs = by_work.get(w["id"], [])
        if not mvs:
            continue
        has_open = any(t.get("tier") == "open_core" and not t.get("arrangement")
                       for m in mvs for t in m["transcriptions"])
        partial = "only chorale movements" in w.get("notes", "")
        s = ("partial" if partial else "full") + ("+open" if has_open else "+restricted only")
        key = norm(w["bwv"])
        status[key] = max(status.get(key, ""), s)
        if all(t.get("source") in ("omr_homr", "tobi") for m in mvs for t in m["transcriptions"]) and \
                any(t.get("source") == "omr_homr" for m in mvs for t in m["transcriptions"]):
            omr_only.add(key)
    per = defaultdict(Counter)
    missing = []
    for b, g in ref:
        s = status.get(b) or status.get(re.sub(r"[a-z]$", "", b))
        per[g]["listed"] += 1
        if s is None:
            per[g]["missing"] += 1
            missing.append({"bwv": b, "genre": g})
        else:
            per[g][s] += 1
    order = list(dict.fromkeys(g for _, g in ref))
    lines = ["# Coverage against the full BWV list", "",
             f"Reference: albertms10/bachproject @ {PINNED[:12]} ({len(ref)} entries, excluding collection",
             "ranges). 'Full' = all movements we know of come from a full-work",
             "source; 'partial' = only some movements (cantatas: chorales only). Movement completeness",
             "within 'full' works is not yet checked against a movement list.", "",
             "| Genre | Listed | Full, open | Full, restricted only | Partial, open | Partial, restricted only "
             "| Missing |",
             "|---|---|---|---|---|---|---|"]
    tot = Counter()
    anh = "BWV Anhang (doubtful, spurious, lost)"
    for g in [g for g in order if g != anh]:
        c = per[g]
        tot.update(c)
        lines.append(f"| {g} | {c['listed']} | {c['full+open']} | {c['full+restricted only']} | {c['partial+open']} | "
                     f"{c['partial+restricted only']} | {c['missing']} |")
    lines.append(f"| **Total** | {tot['listed']} | {tot['full+open']} | {tot['full+restricted only']} | "
                 f"{tot['partial+open']} | {tot['partial+restricted only']} | {tot['missing']} |")
    c = per[anh]
    lines.append(f"| {anh} | {c['listed']} | {c['full+open']} | {c['full+restricted only']} | {c['partial+open']} | "
                 f"{c['partial+restricted only']} | {c['missing']} |")
    omr_listed = sum(1 for b, g in ref if g != anh and b in omr_only)
    lines += ["", f"Of the full, open works, {omr_listed} come only from OMR of the Bach-Gesellschaft Ausgabe "
              "(homr; graded by agreement with Tobi's Notenarchiv, a restricted-tier transcription, "
              "where it has the work); "
              "see reports/omr/omr_scaleup.md."]
    keys = {norm(w["bwv"]) for w in works}
    uncatalogued = [b for b, _ in ref if b not in keys and re.sub(r"[a-z]$", "", b) not in keys]
    seeded = sum(1 for w in works if w.get("acquisition_status") == "none")
    lines += ["", f"Catalogue: {len(works)} works, of which {seeded} are seeded from the BWV list with no "
              f"transcription yet. Listed works without a catalogue entry: {len(uncatalogued)}.",
              "The Anhang row is outside the total: it holds doubtful and spurious works and lost music."]
    out = ROOT / "reports/bulk"
    (out / "coverage_bwv.md").write_text("\n".join(lines) + "\n")
    with open(out / "missing_bwv.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["bwv", "genre"])
        w.writeheader()
        w.writerows(missing)
    print("\n".join(lines))
    unknown = sorted(set(status) - {b for b, _ in ref} - {re.sub(r"[a-z]$", "", b) for b, _ in ref})
    print("catalogued BWV keys not in the reference list:", len(unknown), unknown[:40])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
