"""List the Bach analyses in When in Rome and match each to a catalogue movement and a reference score.

    python scripts/harmony/make_harmony_config.py <When-in-Rome clone at the pinned commit>

Writes harmony/harmony.yaml. Matching uses each collection's own numbering: chorales by Riemenschneider
number (= the Sapp 370 file number), the Well-Tempered Clavier by book and number, the Ciaccona by movement.
Harmony ids are fixed by these numbers, so they never move:
H00001-H00371 chorales (Tymoczko), H01001-H01371 chorales (BCMH), H02001-24 WTC I preludes,
H02101-24 WTC I fugues, H02201-24 WTC II fugues, H03001 Ciaccona, H03002 Crucifixus.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "1c61fe41b8c2910296d7d2bcbf6476c7c1f2fe35"
URL = "https://github.com/MarkGotham/When-in-Rome"
CHORALES = "Corpus/Early_Choral/Bach,_Johann_Sebastian/Chorales"
WTC = "Corpus/Keyboard_Other/Bach,_Johann_Sebastian/The_Well-Tempered_Clavier_"
GROUNDS = "Corpus/Variations_and_Grounds/Bach,_Johann_Sebastian"
SOURCES = {
    "wir_gotham": {
        "url": URL, "commit": COMMIT, "tier": "open_core", "licence": "CC BY-SA 4.0",
        "attribution": "When in Rome (Mark Gotham and colleagues), https://github.com/MarkGotham/When-in-Rome"},
    "wir_bcmh": {
        "url": URL, "commit": COMMIT, "tier": "open_core",
        "licence": "CC BY 4.0 (BCMH); RomanText conversion CC BY-SA 4.0 (When in Rome)",
        "attribution": "Bach Chorales Melody-Harmony Corpus (Sears, Verbeten & Percival 2023, "
                       "doi:10.1037/xhp0001103), converted to RomanText by Néstor Nápoles López for When in Rome"},
    "wir_tymoczko": {
        "url": URL, "commit": COMMIT, "tier": "open_core",
        "licence": "CC BY-SA 4.0 (as part of When in Rome; the analysts state no separate licence)",
        "attribution": "Analyses by Dmitri Tymoczko and colleagues (analyst named per file), published in "
                       "When in Rome, https://github.com/MarkGotham/When-in-Rome"},
}


def main(clone: Path) -> None:
    files = subprocess.run(["git", "ls-tree", "-r", "--name-only", "-z", COMMIT, "Corpus"], cwd=clone, check=True,
                           capture_output=True, text=True).stdout.split("\0")
    files = {f for f in files if "Bach,_Johann_Sebastian" in f and f.endswith(".txt")}
    bulk = yaml.load((ROOT / "bulk/bulk.yaml").read_text(), Loader=yaml.CSafeLoader)
    by_item, labels = {}, {}
    for mv in bulk["movements"]:
        labels[mv["id"]] = str(mv["bwv"])
        for t in mv["transcriptions"]:
            by_item[(t["source"], t["item"])] = (mv["id"], t["id"])
    tobi = yaml.load((ROOT / "tobi/tobi.yaml").read_text(), Loader=yaml.CSafeLoader)
    for mv in tobi["movements"]:
        labels[mv["id"]] = str(mv["bwv"])
        for t in mv["transcriptions"]:
            by_item[("tobi", Path(t["item"]).stem)] = (mv["id"], t["id"])
    out = []

    def add(hid, source, item, ref, title, bwv=None):
        assert item in files, item
        files.discard(item)
        mid, tid = by_item.get(ref, (None, None))
        out.append({"id": hid, "source": source, "item": item, "movement_id": mid,
                    "bwv": labels[mid] if mid else bwv, "title": title, "reference": tid})

    for n in range(1, 372):
        ref = ("sapp370", f"kern/chor{n:03d}.krn")
        if n == 150:  # five-voice chorale by Rosenmüller, not in the Sapp set; Tobi's BWV 27/6
            ref = ("tobi", "BWV_0027_06")
        add(f"H{n:05d}", "wir_tymoczko", f"{CHORALES}/{n:03d}/analysis.txt", ref, f"Chorale {n}")
        bcmh = f"{CHORALES}/{n:03d}/analysis_BCMH.txt"
        if bcmh in files:
            add(f"H{1000 + n:05d}", "wir_bcmh", bcmh, ref, f"Chorale {n}")
    for n in range(1, 25):
        add(f"H{2000 + n:05d}", "wir_gotham", f"{WTC}I/{n:02d}/analysis.txt", ("kern_wtc", f"kern/wtc1p{n:02d}.krn"),
            f"WTC I Prelude {n}")
    for book, base in (("I", 2100), ("II", 2200)):
        for f in sorted(x for x in files if x.startswith(f"{WTC}{book}/")):
            n = int(re.search(r"/(\d\d)_fugue/", f).group(1))
            add(f"H{base + n:05d}", "wir_tymoczko", f, ("kern_wtc", f"kern/wtc{len(book)}f{n:02d}.krn"),
                f"WTC {book} Fugue {n}")
    add("H03001", "wir_gotham", f"{GROUNDS}/Partita_No2,_BWV1004/5_Chaconne/analysis.txt",
        ("mutopia", "ftp/BachJS/BWV1004/bwv-1004_5"), "Ciaccona")
    add("H03002", "wir_gotham", f"{GROUNDS}/B_Minor_mass,_BWV232/Crucifixus/analysis.txt", ("tobi", "BWV_0232_16"),
        "Crucifixus (Mass in B minor)")
    assert not files, f"analyses not listed: {sorted(files)}"
    (ROOT / "harmony").mkdir(exist_ok=True)
    head = "# Written by scripts/harmony/make_harmony_config.py. Do not edit by hand.\n"
    (ROOT / "harmony/harmony.yaml").write_text(head + yaml.safe_dump(
        {"version": 1, "sources": SOURCES, "analyses": out}, sort_keys=False, allow_unicode=True, width=120))
    print(json.dumps({s: sum(a["source"] == s for a in out) for s in SOURCES}),
          "without a score:", [a["id"] for a in out if not a["reference"]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
