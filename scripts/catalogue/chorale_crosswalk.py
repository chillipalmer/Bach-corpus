"""Build the chorale identifier crosswalk by musical fingerprint.

Usage: python -I scripts/catalogue/chorale_crosswalk.py SAPP_KERN_DIR M21_BACH_DIR CC389_NOTES_DIR \
           CC389_METADATA DCML_NOTES_DIR OUT_CSV

Pivot: the Sapp 370 edition (Breitkopf numbering). For every other set, each item is matched to the
pivot item with the highest combined soprano+bass interval similarity. Matches below 0.9 or with a
near-tie runner-up are marked for review. Identifiers claimed by the sources are compared with the
musical match and disagreements are reported.
"""

import csv
import re
import sys
from pathlib import Path

from bachcorpus.fingerprint import outer_voice_fingerprint, similarity
from bachcorpus.kern import parse_kern
from bachcorpus.m21 import parse_music21
from bachcorpus.mscx import parse_notes_tsv


def fp_score(a, b):
    return 0.5 * similarity(a[0], b[0]) + 0.5 * similarity(a[1], b[1])


def main(sapp_dir, m21_dir, cc_notes, cc_meta, dcml_notes, out_csv):
    pivot = {}
    for f in sorted(Path(sapp_dir).glob("chor*.krn")):
        ev, meta = parse_kern(f, f.stem)
        bwv = (meta["reference"].get("SCT") or [""])[0].replace("BWV", "").strip()
        title = (meta["reference"].get("OTL@@DE") or meta["reference"].get("OTL") or [""])[0]
        pivot[int(f.stem[4:])] = {"bwv": bwv, "title": title, "fp": outer_voice_fingerprint(ev)}
    print("pivot", len(pivot), file=sys.stderr)

    others = {"music21": {}, "chorale_corpus": {}, "dcml": {}}
    claimed = {"music21": {}, "chorale_corpus": {}, "dcml": {}}
    for f in sorted(Path(m21_dir).glob("bwv*")):
        if f.suffix not in (".mxl", ".xml", ".krn"):
            continue
        try:
            ev, _ = parse_music21(f, f.stem)
        except Exception as e:  # noqa: BLE001
            print("m21 fail", f, e, file=sys.stderr)
            continue
        key = f.name.rsplit(".", 1)[0]
        others["music21"][key] = outer_voice_fingerprint(ev)
        claimed["music21"][key] = key.replace("bwv", "")
    meta = {r["piece"]: r for r in csv.DictReader(open(cc_meta, encoding="utf-8"), delimiter="\t")}
    for f in sorted(Path(cc_notes).glob("B*.notes.tsv")):
        key = f.name.split(".")[0]
        ev, _ = parse_notes_tsv(f, key)
        others["chorale_corpus"][key] = outer_voice_fingerprint(ev)
        m = re.search(r"BWV\s*([\d.]+[a-z]?)", (meta.get(key) or {}).get("workTitle", ""))
        claimed["chorale_corpus"][key] = m.group(1) if m else ""
    for f in sorted(Path(dcml_notes).glob("*.notes.tsv")):
        key = f.name.split(" ")[0]
        ev, _ = parse_notes_tsv(f, key)
        others["dcml"][key] = outer_voice_fingerprint(ev)
        claimed["dcml"][key] = key  # DCML/Kaiser numbering; tested against Breitkopf below

    # identical settings inside the pivot edition (the 371 collection prints some chorales twice)
    groups: dict = {}
    for n, p in pivot.items():
        groups.setdefault(p["fp"], []).append(n)
    dup_of = {n: g for g in groups.values() if len(g) > 1 for n in g}

    def norm_id(x: str) -> str:
        return x.replace(" ", "").replace("/", ".").lower()

    rows = []
    for src, items in others.items():
        for key, fp in items.items():
            scored = sorted(((fp_score(fp, p["fp"]), n) for n, p in pivot.items()), reverse=True)
            (s1, n1), (s2, n2) = scored[0], scored[1]
            sop_exact = fp[0] == pivot[n1]["fp"][0]
            same_group = n2 in dup_of.get(n1, [])
            if s1 >= 0.9 and (s1 - s2 >= 0.05 or same_group):
                status = "matched"
            else:
                status = "review"
            cid = norm_id(claimed[src][key])
            pb = norm_id(pivot[n1]["bwv"])
            if src == "dcml":
                id_check = "agree" if re.match(r"\d+", key) and int(re.match(r"\d+", key).group()) == n1 else "differs"
            elif not cid:
                id_check = "no-claim"
            elif cid == pb or cid in pb.split("&"):
                id_check = "agree"
            elif cid.split(".")[0] == pb.split(".")[0]:
                id_check = "agree-work-only" if "." not in cid else "movement-differs"
            else:
                id_check = "differs"
            rows.append({"scheme": src, "key": key, "claimed_id": claimed[src][key],
                         "breitkopf_no": n1, "pivot_bwv": pivot[n1]["bwv"], "title": pivot[n1]["title"],
                         "score": round(s1, 4), "runner_up": round(s2, 4), "soprano_exact": sop_exact,
                         "pivot_duplicates": ";".join(str(x) for x in dup_of.get(n1, []) if x != n1),
                         "id_check": id_check, "status": status})
    for n, p in pivot.items():
        rows.append({"scheme": "sapp370", "key": f"chor{n:03d}", "claimed_id": p["bwv"], "breitkopf_no": n,
                     "pivot_bwv": p["bwv"], "title": p["title"], "score": 1.0, "runner_up": "",
                     "soprano_exact": True,
                     "pivot_duplicates": ";".join(str(x) for x in dup_of.get(n, []) if x != n),
                     "id_check": "", "status": "pivot"})
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:7])
