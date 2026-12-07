"""Evaluate automatic voice separation on open transcriptions against restricted kern answer keys.

Runs locally only (needs data/restricted). Writes statistics, never note content, to
reports/voicesep/eval.json and eval.md. Kern voice labels are used solely to score the output.

Usage: python scripts/evaluation/eval_voicesep.py [ROOT]
"""

import json
import sys
from pathlib import Path

from bachcorpus.compare import compare
from bachcorpus.events import read_events
from bachcorpus.voicesep import Params, separate


def pairs(root: Path):
    res = json.loads((root / "reports/pilot/pilot_results.json").read_text())
    for m in res["movements"]:
        ts = {t["source"]: t for t in m["transcriptions"]}
        if "mutopia" in ts and ("kern_wtc" in ts or "kern_inventions" in ts) and m["nominal_voices"]:
            key = ts.get("kern_wtc") or ts["kern_inventions"]
            open_t = ts["mutopia"]
            restricted = root / "data/restricted/canonical/events"
            tier_dir = root / "data/canonical/events" if open_t.get("tier") == "open_core" else restricted
            yield m, tier_dir / f"{open_t['id']}.tsv", restricted / f"{key['id']}.tsv"


def evaluate(root: Path, params: Params | None = None, verbose=True):
    rows = []
    for m, open_path, key_path in pairs(root):
        if not open_path.exists() or not key_path.exists():
            continue
        ev_open, ev_key = read_events(open_path), read_events(key_path)
        before = compare(ev_key, ev_open, allow_transposition=False)
        sep, meta = separate(ev_open, m["nominal_voices"], params)
        after = compare(ev_key, sep, allow_transposition=False)
        rows.append({"movement_id": m["movement_id"], "bwv": m["bwv"], "title": m["title"],
                     "voices": m["nominal_voices"], "notes": after["matched"],
                     "engraved_consistency": before["voice_consistency"],
                     "separated_consistency": after["voice_consistency"],
                     "one_to_one": not after["merged_voices_in_b"],
                     "overflow_notes": meta["overflow_notes"]})
        if verbose:
            print(rows[-1]["bwv"], rows[-1]["voices"], rows[-1]["engraved_consistency"], "->",
                  rows[-1]["separated_consistency"], "1:1" if rows[-1]["one_to_one"] else "MERGED")
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rows = evaluate(root)
    out = root / "reports/voicesep"
    out.mkdir(parents=True, exist_ok=True)
    (out / "eval.json").write_text(json.dumps(rows, indent=1))
    groups = {"Inventions (BWV 772-786)": lambda r: r["bwv"].isdigit() and 772 <= int(r["bwv"]) <= 786,
              "Sinfonias (BWV 787-801)": lambda r: r["bwv"].isdigit() and 787 <= int(r["bwv"]) <= 801,
              "WTC fugues (held out)": lambda r: "/" in r["bwv"]}
    lines = ["# Automatic voice separation: evaluation", "",
             "Open (Mutopia) transcriptions re-voiced by `bachcorpus.voicesep`, scored against restricted kern",
             "voice labels used only as an answer key. Score = share of matched notes whose voice agrees with",
             "the answer key under the best voice mapping. Defaults were tuned on inventions and sinfonias;",
             "fugues were held out.", "",
             "| Group | Movements | Engraved voices (mean) | Separated (mean) | Separated (min) |",
             "|---|---|---|---|---|"]
    for name, f in groups.items():
        g = [r for r in rows if f(r)]
        if g:
            e = sum(r["engraved_consistency"] for r in g) / len(g)
            s = [r["separated_consistency"] for r in g]
            lines.append(f"| {name} | {len(g)} | {e:.3f} | {sum(s) / len(s):.3f} | {min(s):.3f} |")
    lines += ["", "| BWV | Voices | Notes | Engraved | Separated | One-to-one |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['bwv']} | {r['voices']} | {r['notes']} | {r['engraved_consistency']:.3f} | "
              f"{r['separated_consistency']:.3f} | {'yes' if r['one_to_one'] else 'no'} |" for r in rows]
    (out / "eval.md").write_text("\n".join(lines) + "\n")
