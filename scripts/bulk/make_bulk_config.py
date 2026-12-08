"""Generate bulk/bulk.yaml and the full catalogue (catalogue/*.jsonl) for Phase 1 bulk acquisition.

Order of work (Noah, 2026-12-08): priority 1 = chorales, inventions/sinfonias, WTC, Art of Fugue,
Musical Offering; priority 2 = everything else the open and restricted sources hold.

Method
1. Re-create the pilot catalogue and config exactly (same IDs), then extend it. Pilot IDs never change.
2. Reference sources with a known movement structure define movements:
   Sapp 370 chorales (pivot, BWV from the fingerprint crosswalk), kern WTC (96 files),
   Sapp Art of Fugue (20) and Musical Offering (6), DCML French/English suites and solo string works
   (file name = BWV + movement number), MuseData Brandenburg concertos.
3. Other chorale sources attach via the crosswalk (catalogue/crosswalk_chorales.csv); MuseData's 185
   chorales attach by their !!!SCT BWV number.
4. Every Mutopia piece is rendered once with LilyPond (cached by content digest). Each \\score block is
   fingerprinted (skyline + bass-line intervals, transposition-invariant) and attached to the best
   matching movement of the same BWV number. Blocks that match nothing become new movements, unless
   the piece is an arrangement for another medium (then it is reported, not catalogued).
All decisions with their scores go to reports/bulk/harvest.json for review.

Reads the inspection clones in SRC (default ../src), which are checked against the pinned commits.
Usage: python scripts/bulk/make_bulk_config.py [--src DIR] [--jobs N]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "pilot"))
import make_pilot_config as pilot  # noqa: E402

from bachcorpus.kern import parse_kern  # noqa: E402
from bachcorpus.lily import lily_log, parse_ly  # noqa: E402

SOURCES = dict(pilot.SOURCES)
SOURCES.update({
    "sapp_mo": dict(url="https://github.com/craigsapp/bach-musical-offering",
                    commit="2487a50d62be23d0bfc2ce48406f28c0550622bd", licence="No licence stated",
                    tier="restricted_local"),
    "musedata_chorales": dict(url="https://github.com/musedata/humdrum-bach-chorales-185",
                              commit="1ffbbe6e7b9d17bec711160300355fa364ea799e",
                              licence="CCARH MuseData licence (research use; no redistribution)",
                              tier="restricted_local"),
    "musedata_brandenburg": dict(url="https://github.com/musedata/humdrum-bach-brandenburg",
                                 commit="ec7aa22c9f2748351a9fc2e3015a62a89f157d87",
                                 licence="CCARH MuseData licence (research use; no redistribution)",
                                 tier="restricted_local"),
    "dcml_suites": dict(url="https://github.com/DCMLab/bach_en_fr_suites",
                        commit="9cd6d362ed8246ed8edfc425944862ed88ddf1a5", licence="CC BY-NC-SA 4.0",
                        tier="restricted_local"),
})
# Permission (2026-12-08): Craig Stuart Sapp agreed to reuse of these encodings and considers them public
# domain, no attribution required. Record: sources/permissions/2026-12-08-sapp.md
SAPP_PD = "Public Domain (encoder permission, C. S. Sapp, 2026-12-08; attribution not required)"
for _sid in ("sapp370", "sapp_aof", "sapp_mo"):
    SOURCES[_sid] = {**SOURCES[_sid], "licence": SAPP_PD, "tier": "open_core"}
# Same permission, scope confirmed 2026-12-08 to include the other KernScores/MuseData files.
CCARH_PD = "Public Domain (permission via C. S. Sapp, 2026-12-08; attribution not required)"
for _sid in ("musedata_chorales", "musedata_brandenburg", "kern_wtc", "kern_inventions"):
    SOURCES[_sid] = {**SOURCES[_sid], "licence": CCARH_PD, "tier": "open_core"}

# Encoding lineage: agreement between two transcriptions only counts as verification when they come
# from different lineages. Conservative where provenance is undocumented (see 07-bulk-report.md).
LINEAGE = {"sapp370": "sapp-humdrum", "sapp_aof": "sapp-humdrum", "sapp_mo": "sapp-humdrum",
           "kern_wtc": "ccarh-musedata", "musedata_chorales": "ccarh-musedata",
           "musedata_brandenburg": "ccarh-musedata", "kern_inventions": "huron-humdrum",
           "cc389": "dcml", "dcml_chorales": "dcml", "dcml_suites": "dcml", "dcml_solo": "dcml",
           "music21": "music21-corpus"}
for _sid, _lin in LINEAGE.items():
    SOURCES[_sid] = {**SOURCES[_sid], "lineage": _lin}
CLONES = {"sapp370": "craigsapp_bach-370-chorales", "cc389": "johentsch_389_chorale_settings",
          "dcml_chorales": "DCMLab_bach_chorales", "music21": "m21", "kern_inventions": "humdrum-tools_inventions",
          "kern_wtc": "humdrum-tools_bach-wtc", "sapp_aof": "craigsapp_art-of-the-fugue", "mutopia": "mutopia",
          "dcml_solo": "DCMLab_bach_solo", "sapp_mo": "craigsapp_bach-musical-offering",
          "musedata_chorales": "musedata_humdrum-bach-chorales-185",
          "musedata_brandenburg": "musedata_humdrum-bach-brandenburg", "dcml_suites": "DCMLab_bach_en_fr_suites"}

# Standard voice counts of the WTC fugues (book -> 24 values)
WTC_FUGUE_VOICES = {1: [4, 3, 3, 5, 4, 3, 3, 3, 3, 2, 3, 4, 3, 4, 3, 4, 4, 4, 3, 4, 3, 5, 4, 4],
                    2: [3, 4, 3, 3, 4, 3, 4, 4, 4, 3, 3, 3, 3, 3, 3, 4, 4, 3, 3, 3, 3, 4, 4, 3]}
WTC_KEYS = ["C", "c", "C#", "c#", "D", "d", "E-flat", "e-flat/d#", "E", "e", "F", "f", "F#", "f#", "G", "g",
            "A-flat", "g#", "A", "a", "B-flat", "b-flat", "B", "b"]
SUITE_TITLES = {**{806 + i: f"English Suite {i + 1}" for i in range(6)},
                **{812 + i: f"French Suite {i + 1}" for i in range(6)},
                1001: "Sonata 1 for solo violin", 1002: "Partita 1 for solo violin",
                1003: "Sonata 2 for solo violin", 1004: "Partita 2 for solo violin",
                1005: "Sonata 3 for solo violin", 1006: "Partita 3 for solo violin",
                **{1007 + i: f"Cello Suite {i + 1}" for i in range(6)}, 1013: "Partita for solo flute"}
KEYBOARD_MEDIA = ("harpsichord", "piano", "clavier", "clavichord", "organ", "keyboard", "lute", "lautenwerk")
VOCAL_WORDS = ("voice", "choir", "satb", "soprano", "alto", "tenor", "bass", "chor")
# Main files the heuristics cannot find (the file builds include names from variables)
# Partita 1: the release file builds include names from a Makefile variable; the per-movement violin
# scores N-violin.ly are the same music (the viola/cello files are arrangements).
MAIN_OVERRIDES = {"BWV1002/partita-1": [f"partita-1-lys/{i}-violin.ly" for i in range(1, 9)]}
PART_WORDS = (r"violin|viola|cello|violone|continuo|oboe|flute|flauto|corno|tromba|fagotto|bass|part|cembalo|"
              r"harpsichord|soprano|alto|tenor|keyboard")
FOREIGN = ("guitar", "saxophone", "trombone", "trumpet duet", "recorder", "tab")


# ----------------------------------------------------------------------------- helpers
def bwv_key(s: str) -> str:
    """Normalise a BWV designation: '0036b' -> '36b', 'Anh114' -> 'Anh.114'."""
    s = s.strip()
    m = re.match(r"(?i)^(?:bwv)?\s*(anh\.?\s*)?0*(\d+)([a-z]?)(R?)$", s)
    if not m:
        return s
    return ("Anh." if m.group(1) else "") + m.group(2) + m.group(3) + m.group(4)


def bwv_number(key: str) -> int | None:
    m = re.match(r"^(\d+)", key)
    return int(m.group(1)) if m else None


def medium_class(n: int | None) -> str:
    if n is None:
        return "other"
    if n <= 524:
        return "vocal"
    if n <= 771:
        return "organ"
    if n <= 994:
        return "keyboard"
    if n <= 1000:
        return "lute"
    if n <= 1013:
        return "solo"
    if n <= 1078:
        return "ensemble"
    return "open"  # 1079, 1080, 1087: no fixed scoring


def genre_for(n: int | None) -> str:
    return {"vocal": "vocal", "organ": "organ", "keyboard": "keyboard", "lute": "lute", "solo": "solo instrumental",
            "ensemble": "chamber/orchestral", "open": "keyboard", "other": "unknown"}[medium_class(n)]


def is_arrangement(bwv: str, instr: str | None) -> bool:
    if not instr:
        return False
    i = instr.lower()
    cls = medium_class(bwv_number(bwv))
    if any(w in i for w in FOREIGN):
        return True
    if cls == "vocal":
        return not any(w in i for w in VOCAL_WORDS + ("score", "orchestra", "continuo"))
    if cls == "organ":
        return "organ" not in i
    if cls in ("keyboard", "lute"):
        return not any(w in i for w in KEYBOARD_MEDIA)
    return False


def skyline(events) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Transposition-invariant top and bottom line: intervals between successive onsets' extreme notes."""
    on: dict = {}
    for e in events:
        if e.is_rest or e.midi is None or e.is_grace or e.tie in ("stop", "continue"):
            continue
        lo, hi = on.get(e.onset, (e.midi, e.midi))
        on[e.onset] = (min(lo, e.midi), max(hi, e.midi))
    ts = sorted(on)
    hi = [on[t][1] for t in ts]
    lo = [on[t][0] for t in ts]
    iv = lambda xs: tuple(b - a for a, b in zip(xs, xs[1:], strict=False))  # noqa: E731
    return iv(hi), iv(lo)


def fp_sim(a, b, n=300) -> float:
    s = [SequenceMatcher(None, x[:n], y[:n], autojunk=False).ratio() if x and y else 0.0 for x, y in zip(a, b,
                                                                                                         strict=True)]
    return max(s[0], (s[0] + s[1]) / 2)


def mutopia_header(ly: Path) -> dict:
    txt = ly.read_text(errors="replace")
    out = {}
    for k in ("title", "subtitle", "piece", "opus", "instrument", "mutopiatitle", "license", "copyright",
              "maintainer", "enteredby"):
        m = re.search(rf'\b{k}\s*=\s*"([^"]*)"', txt)
        if m:
            out[k] = m.group(1)
    return out


def _render(args):
    ly, cache = args
    try:
        text, _, errors, _ = lily_log(Path(ly), Path(cache))
        return ly, text is not None, errors[:3]
    except Exception as exc:  # noqa: BLE001
        return ly, False, [str(exc)]


# ----------------------------------------------------------------------------- catalogue state
class Cat:
    def __init__(self):
        pilot.main()  # rewrites pilot/pilot.yaml + catalogue/*.jsonl deterministically
        self.cfg = yaml.safe_load((ROOT / "pilot" / "pilot.yaml").read_text())
        load = lambda n: [json.loads(x) for x in (ROOT / "catalogue" / f"{n}.jsonl").read_text().splitlines()]  # noqa
        self.works, self.versions, self.movements = load("works"), load("versions"), load("movements")
        self.mv_cfg = {m["id"]: m for m in self.cfg["movements"]}
        self.next_w = max(int(w["id"][1:]) for w in self.works) + 1
        self.next_t = max(int(t["id"][1:]) for m in self.cfg["movements"] for t in m["transcriptions"]) + 1
        self.by_bwv = {w["bwv"]: w["id"] for w in self.works}
        self.pilot_items = {(t["source"], t["item"], t.get("file"), t.get("score_no"))
                            for m in self.cfg["movements"] for t in m["transcriptions"]}

    def t_id(self) -> str:
        self.next_t += 1
        return f"T{self.next_t - 1:06d}"

    def work(self, bwv: str, **kw) -> str:
        if bwv in self.by_bwv:
            return self.by_bwv[bwv]
        wid = f"W{self.next_w:05d}"
        self.next_w += 1
        n = bwv_number(bwv)
        w = {"id": wid, "bwv": bwv, "authenticity": "disputed" if bwv.startswith("Anh") else "authentic",
             "completeness": "complete", "genre": genre_for(n), **kw}
        if bwv.startswith("Anh"):
            w["notes"] = (w.get("notes", "") + " BWV Anhang item: attribution to be checked (several are known "
                          "to be by other composers).").strip()
        self.works.append(w)
        self.versions.append({"id": f"{wid}.V1", "work_id": wid, "label": None})
        self.by_bwv[bwv] = wid
        return wid

    def movement(self, wid: str, order: int, title: str, voices: int | None, bwv: str, **kw) -> dict:
        mid = f"{wid}.V1.M{order:02d}"
        if mid in self.mv_cfg:
            return self.mv_cfg[mid]
        self.movements.append({"id": mid, "version_id": f"{wid}.V1", "order": order, "title": title,
                               "nominal_voices": voices, **kw})
        m = {"id": mid, "bwv": bwv, "title": title, "nominal_voices": voices, "transcriptions": []}
        self.cfg["movements"].append(m)
        self.mv_cfg[mid] = m
        return m

    def next_order(self, wid: str) -> int:
        return max((int(m["id"].rsplit("M", 1)[1]) for m in self.cfg["movements"]
                    if m["id"].startswith(wid + ".")), default=0) + 1

    def add_t(self, m: dict, source: str, item: str, fmt: str, **kw) -> str | None:
        key = (source, item, kw.get("file"), kw.get("score_no"))
        if key in self.pilot_items:
            return None
        for t in m["transcriptions"]:
            if (t["source"], t["item"], t.get("file"), t.get("score_no")) == key:
                return t["id"]
        tid = self.t_id()
        m["transcriptions"].append({"id": tid, "source": source, "item": item, "format": fmt, **kw})
        self.pilot_items.add(key)
        return tid


# ----------------------------------------------------------------------------- reference sources
def chorales(cat: Cat, src: Path, log: dict):
    rows = list(csv.DictReader(open(ROOT / "catalogue" / "crosswalk_chorales.csv", encoding="utf-8")))
    dcml_files = {f.name[:3]: f.name for f in (src / CLONES["dcml_chorales"] / "MS3").glob("*.mscx")}
    by_bk: dict[str, dict] = {}
    for r in rows:
        if r["scheme"] != "sapp370":
            continue
        raw = r["pivot_bwv"]
        m = re.match(r"^(\d+)(?:\((\d)\))?(?:/(\d+))?", raw)
        cant, mvt = m.group(1), m.group(3)
        title = r["title"].replace("&ouml;", "ö").replace("&auml;", "ä").replace("&uuml;", "ü")
        if mvt:
            wid = cat.work(cant, title=f"BWV {cant}", genre="vocal", subgenre="cantata/motet/oratorio",
                           notes="Stub: only chorale movements are catalogued so far")
            mv = cat.movement(wid, int(mvt), f"Chorale: {title}", 4, f"{cant}.{mvt}",
                              other_ids={"breitkopf371": r["breitkopf_no"], "bwv_as_given": raw})
        else:
            wid = cat.work(cant, title=title, genre="chorale", subgenre="four-part chorale")
            mv = cat.movement(wid, 1, title, 4, cant, other_ids={"breitkopf371": r["breitkopf_no"]})
        if raw != f"{cant}/{mvt}" and mvt and raw != cant:
            log["chorale_bwv_notes"].append({"breitkopf": r["breitkopf_no"], "bwv_as_given": raw, "movement": mv["id"]})
        by_bk[r["breitkopf_no"]] = mv
        cat.add_t(mv, "sapp370", f"kern/{r['key']}.krn", "kern")
    for r in rows:
        if r["scheme"] == "sapp370" or r["breitkopf_no"] not in by_bk:
            continue
        mv = by_bk[r["breitkopf_no"]]
        extra = {} if r["status"] == "matched" else {"match_status": "review", "match_score": float(r["score"])}
        if r["scheme"] == "music21":
            ext = "mxl" if (src / "m21/music21/corpus/bach" / f"{r['key']}.mxl").exists() else None
            if ext:
                cat.add_t(mv, "music21", f"music21/corpus/bach/{r['key']}.mxl", "mxl", **extra)
        elif r["scheme"] == "chorale_corpus":
            cat.add_t(mv, "cc389", f"vocal_parts_only/MS3/{r['key']}.mscx", "mscx", **extra)
        elif r["scheme"] == "dcml" and r["key"] in dcml_files:
            cat.add_t(mv, "dcml_chorales", f"MS3/{dcml_files[r['key']]}", "mscx", **extra)
    # MuseData 185: attach by BWV number (cantata.movement or plain)
    mv_by_bwv: dict[str, list[dict]] = {}
    for mv in by_bk.values():
        mv_by_bwv.setdefault(mv["bwv"], []).append(mv)
    for f in sorted((src / CLONES["musedata_chorales"] / "kern").glob("*.krn")):
        txt = f.read_text(errors="replace")
        m = re.search(r"^!!!SCT[^:]*:\s*BWV\s*([\d.]+)", txt, re.M)
        key = m.group(1).rstrip(".") if m else None
        cands = mv_by_bwv.get(key or "", [])
        if len(cands) == 1:
            cat.add_t(cands[0], "musedata_chorales", f"kern/{f.name}", "kern")
        else:
            log["unattached"].append({"source": "musedata_chorales", "item": f.name, "bwv": key,
                                      "reason": "no unique chorale movement with this BWV"})


def wtc(cat: Cat, src: Path):
    for book in (1, 2):
        coll = cat.work(f"{846 if book == 1 else 870}-{869 if book == 1 else 893}")
        for no in range(1, 25):
            bwv = (846 if book == 1 else 870) + no - 1
            wid = cat.work(str(bwv), title=f"Prelude and Fugue {no} in {WTC_KEYS[no - 1]} (WTC {book})",
                           parent_work=coll, genre="keyboard", subgenre="prelude and fugue")
            v = WTC_FUGUE_VOICES[book][no - 1]
            p = cat.movement(wid, 1, f"Prelude {no} (WTC {book})", None, f"{bwv}/1")
            f = cat.movement(wid, 2, f"Fugue {no} a {v} (WTC {book})", v, f"{bwv}/2", other_ids={"kern_sct": f"{bwv}b"})
            cat.add_t(p, "kern_wtc", f"kern/wtc{book}p{no:02d}.krn", "kern")
            cat.add_t(f, "kern_wtc", f"kern/wtc{book}f{no:02d}.krn", "kern")


def kern_voices(path: Path) -> int:
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("**"):
            return sum(1 for x in line.split("\t") if x == "**kern")
    return 0


def aof_mo(cat: Cat, src: Path):
    aof = cat.by_bwv["1080"]
    for i, f in enumerate(sorted((src / CLONES["sapp_aof"] / "kern").glob("artfugue-*.krn")), start=1):
        otl = re.search(r"^!!!OTL[^:]*:\s*(.*)$", f.read_text(errors="replace"), re.M)
        title = otl.group(1).strip() if otl and "@" not in otl.group(1) else f"Canon ({f.stem})"
        mv = cat.movement(aof, i, title, kern_voices(f), "1080", other_ids={"sapp_file": f.name})
        cat.add_t(mv, "sapp_aof", f"kern/{f.name}", "kern")
    mo = cat.work("1079", title="Musikalisches Opfer", is_collection=True, genre="keyboard/chamber",
                  notes="Movement order provisional: ricercars, then trio sonata; canons not yet sourced")
    names = {"001": "Ricercar a 3", "002": "Ricercar a 6", "013a": "Trio sonata: Largo",
             "013b": "Trio sonata: Allegro", "013c": "Trio sonata: Andante", "013d": "Trio sonata: Allegro"}
    for i, (k, name) in enumerate(names.items(), start=1):
        f = src / CLONES["sapp_mo"] / "kern" / f"offering-{k}.krn"
        mv = cat.movement(mo, i, name, kern_voices(f), "1079", other_ids={"sapp_file": f.name})
        cat.add_t(mv, "sapp_mo", f"kern/{f.name}", "kern")


def dcml_movements(cat: Cat, src: Path):
    for sid in ("dcml_suites", "dcml_solo"):
        later = []
        for f in sorted((src / CLONES[sid] / "MS3").glob("BWV*.mscx")):
            m = re.match(r"BWV(\d+)_(\d+)([a-z]?)_(.*)\.mscx", f.name)
            bwv, order, name = m.group(1), int(m.group(2)), m.group(4).replace("_", " ")
            wid = cat.work(bwv, title=SUITE_TITLES.get(int(bwv), f"BWV {bwv}"), genre=genre_for(int(bwv)))
            if m.group(3):  # e.g. 04a "Les agréments de la Sarabande": own movement after the regular ones
                later.append((wid, bwv, name, f))
                continue
            mv = cat.movement(wid, order, name, None, f"{bwv}/{order}")
            cat.add_t(mv, sid, f"MS3/{f.name}", "mscx")
        for wid, bwv, name, f in later:
            order = cat.next_order(wid)
            mv = cat.movement(wid, order, name, None, f"{bwv}/{order}", notes=f"ornamented double ({f.name})")
            cat.add_t(mv, sid, f"MS3/{f.name}", "mscx")


def brandenburg(cat: Cat, src: Path):
    for f in sorted((src / CLONES["musedata_brandenburg"] / "kern").glob("bwv*.krn")):
        m = re.match(r"bwv(\d+)([a-z])\.krn", f.name)
        bwv, order = m.group(1), ord(m.group(2)) - 96
        wid = cat.work(bwv, title=f"Brandenburg Concerto {int(bwv) - 1045}", genre="chamber/orchestral",
                       subgenre="concerto")
        otl = re.search(r"^!!!OMV[^:]*:\s*(.*)$|^!!!OTL[^:]*:\s*(.*)$", f.read_text(errors="replace"), re.M)
        name = (otl.group(1) or otl.group(2)).strip() if otl else f"Movement {order}"
        mv = cat.movement(wid, order, name, None, f"{bwv}/{order}")
        cat.add_t(mv, "musedata_brandenburg", f"kern/{f.name}", "kern")


# ----------------------------------------------------------------------------- Mutopia
def reference_fps(cat: Cat, src: Path, cache: Path) -> dict[str, tuple]:
    """Skyline fingerprints for movements that have a kern or MSCX transcription (first one found)."""
    fp_file = cache / "bulk_ref_fps.json"
    have = json.loads(fp_file.read_text()) if fp_file.exists() else {}
    out = {}
    for m in cat.cfg["movements"]:
        for t in m["transcriptions"]:
            if t["format"] not in ("kern", "mscx") or t["source"] in ("sapp370", "cc389", "dcml_chorales",
                                                                     "musedata_chorales"):
                continue
            key = f"{t['source']}:{t['item']}"
            if key not in have:
                p = src / CLONES[t["source"]] / t["item"]
                try:
                    if t["format"] == "kern":
                        ev, _ = parse_kern(p, "X")
                    else:
                        from bachcorpus.mscx import parse_mscx
                        ev, _ = parse_mscx(p, "X")
                    have[key] = [list(x) for x in skyline(ev)]
                except Exception as exc:  # noqa: BLE001
                    have[key] = None
                    print("ref fp failed", key, exc)
            if have[key]:
                out[m["id"]] = tuple(tuple(x) for x in have[key])
                break
    fp_file.write_text(json.dumps(have))
    return out


def mutopia(cat: Cat, src: Path, cache: Path, jobs: int, log: dict):
    base = src / "mutopia" / "ftp" / "BachJS"
    pieces, multi = [], []
    for d in sorted(p for p in base.glob("*/*") if p.is_dir()):
        lys = sorted(d.rglob("*.ly"))
        if not lys:
            continue
        # Main file. Mutopia pieces have one main file; multi-file pieces add part files and includes.
        rel = d.relative_to(base).as_posix()
        if rel in MAIN_OVERRIDES:
            pieces.extend((d, d / f) for f in MAIN_OVERRIDES[rel])
            continue
        lys = [x for x in lys if "midi" not in x.stem.lower()]
        txt = {x: x.read_text(errors="replace") for x in lys}
        mains = [x for x in lys if "\\score" in txt[x] or "\\book" in txt[x]]
        named = ([x for x in mains if x.stem == d.name] or [x for x in mains if x.stem == "score"] or
                 [x for x in mains if "conductor" in x.stem or "full" in x.stem])
        if named:
            pieces.append((d, named[0]))
        elif len(mains) == 1:
            pieces.append((d, mains[0]))
        elif mains:
            multi.append((d, mains))  # decided after rendering: the file with the most notes
        else:
            log["unattached"].append({"source": "mutopia", "item": str(d.relative_to(base)), "reason": "no main .ly"})
    lily_cache = cache / "lily"
    todo = [ly for _, ly in pieces] + [ly for _, lys in multi for ly in lys]
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        for ly, ok, errs in ex.map(_render, [(str(ly), str(lily_cache)) for ly in todo]):
            if not ok:
                log["render_failures"].append({"file": str(Path(ly).relative_to(base)), "errors": errs})
    for d, lys in multi:
        # Roots = files no other file includes. Parts (instrument-named) -> keep the biggest render;
        # otherwise each root is its own movement file. Identical renders (A4/letter copies) collapse.
        incs = set()
        for x in lys:
            incs |= {Path(i).name for i in re.findall(r'\\include\s+"([^"]+)"', x.read_text(errors="replace"))}
        roots = [x for x in lys if x.name not in incs] or lys
        rendered, seen = [], set()
        for ly in sorted(roots):
            text = lily_log(ly, lily_cache)[0] or ""
            notes = [x for x in text.splitlines() if "\tnote\t" in x]
            sig = (len(notes), tuple(x.split("\t")[7] for x in notes[:200]))
            if notes and sig not in seen:
                seen.add(sig)
                rendered.append((len(notes), ly))
        if not rendered:
            continue
        partish = [ly for _, ly in rendered if re.search(PART_WORDS, ly.stem.lower())]
        if len(rendered) == 1 or len(partish) >= len(rendered) / 2:
            n, ly = max(rendered, key=lambda c: c[0])
            pieces.append((d, ly))
            choice = [ly.name]
        else:
            pieces.extend((d, ly) for _, ly in rendered)
            choice = [ly.name for _, ly in rendered]
        log["main_file_choice"].append({"item": str(d.relative_to(base)), "chosen": choice, "candidates": len(lys)})
    pieces.sort()
    refs = reference_fps(cat, src, cache)
    mutopia_fps: dict[str, tuple] = {}
    for d, ly in pieces:
        rel_dir = d.relative_to(src / "mutopia").as_posix()
        hdr = mutopia_header(ly)
        bwv = bwv_key(d.parent.name[3:])
        arr = is_arrangement(bwv, hdr.get("instrument")) or bool(re.search(r"guitar|[-_]g$", d.name + ly.stem))
        try:
            events_all, meta = parse_ly(ly, "X", cache_dir=lily_cache)
        except Exception as exc:  # noqa: BLE001
            log["render_failures"].append({"file": str(ly.relative_to(base)), "errors": [str(exc)]})
            continue
        if not events_all:
            continue
        scores = meta.get("scores") or [None]
        for sno in scores:
            ev = events_all
            if len(scores) > 1:
                ev, _ = parse_ly(ly, "X", score_no=sno, cache_dir=lily_cache)
            notes = [e for e in ev if not e.is_rest]
            if len(notes) < 16:
                log["skipped_blocks"].append({"item": rel_dir, "file": ly.name, "score_no": sno,
                                              "reason": f"only {len(notes)} notes (incipit/example)"})
                continue
            fp = skyline(ev)
            n = bwv_number(bwv)
            wid = cat.by_bwv.get(bwv)
            cands = [m for m in cat.cfg["movements"] if wid and m["id"].startswith(wid + ".")]
            scored = sorted(((fp_sim(fp, refs.get(m["id"]) or mutopia_fps.get(m["id"]) or ((), ())), m)
                             for m in cands), key=lambda x: -x[0])
            best = scored[0] if scored else (0.0, None)
            runner = scored[1][0] if len(scored) > 1 else 0.0
            file_rel = ly.relative_to(d).as_posix()
            enc = (hdr.get("maintainer") or hdr.get("enteredby") or "unknown").strip()
            extra = {"file": file_rel, "lineage": f"mutopia:{enc}"}
            if len(scores) > 1:
                extra["score_no"] = sno
            if arr:
                extra["arrangement"] = hdr.get("instrument") or "guitar (from file name)"
            decision = {"item": rel_dir, "file": file_rel, "score_no": sno, "bwv": bwv,
                        "instrument": hdr.get("instrument"), "licence": hdr.get("license") or hdr.get("copyright"),
                        "best": best[1]["id"] if best[1] else None, "score": round(best[0], 3),
                        "runner_up": round(runner, 3), "arrangement": arr}
            if best[1] is not None and best[0] >= 0.55 and best[0] - runner >= 0.05:
                tid = cat.add_t(best[1], "mutopia", rel_dir, "lilypond", **extra)
                decision.update(action="attached", movement=best[1]["id"], transcription=tid)
            elif arr:
                decision.update(action="not catalogued (arrangement without a matching movement)")
            else:
                if wid is None:
                    title = hdr.get("title") or hdr.get("mutopiatitle") or f"BWV {bwv}"
                    wid = cat.work(bwv, title=title, genre=genre_for(n),
                                   notes="Catalogued from Mutopia metadata; title and scope to be checked "
                                         "against BWV3 / Bach Digital")
                hint = re.search(r"[_-]v?(\d{1,2})(?:[_-][a-z]+)?$", d.name)
                order = cat.next_order(wid)
                if hint and len(scores) == 1 and f"{wid}.V1.M{int(hint.group(1)):02d}" not in cat.mv_cfg:
                    order = int(hint.group(1))
                name = hdr.get("piece") or hdr.get("subtitle") or hdr.get("title") or f"Movement {order}"
                mv = cat.movement(wid, order, name, None, f"{bwv}/{order}", provisional=True)
                tid = cat.add_t(mv, "mutopia", rel_dir, "lilypond", **extra)
                mutopia_fps[mv["id"]] = fp
                decision.update(action="new movement", movement=mv["id"], transcription=tid)
            log["mutopia"].append(decision)


def check_clones(src: Path):
    for sid, d in CLONES.items():
        head = subprocess.run(["git", "-C", str(src / d), "rev-parse", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
        if head != SOURCES[sid]["commit"]:
            raise SystemExit(f"{d}: clone at {head}, pinned {SOURCES[sid]['commit']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=ROOT.parent / "src")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    check_clones(a.src)
    cache = ROOT / "data" / "cache"
    log = {"main_file_choice": [],
           "chorale_bwv_notes": [], "unattached": [], "render_failures": [], "skipped_blocks": [], "mutopia": []}
    cat = Cat()
    chorales(cat, a.src, log)
    wtc(cat, a.src)
    aof_mo(cat, a.src)
    dcml_movements(cat, a.src)
    brandenburg(cat, a.src)
    mutopia(cat, a.src, cache, a.jobs, log)
    for m in cat.cfg["movements"]:  # pilot Mutopia transcriptions get their lineage too
        for t in m["transcriptions"]:
            if t["source"] == "mutopia" and "lineage" not in t:
                hdr = {}
                for ly in sorted((a.src / "mutopia" / t["item"]).rglob("*.ly")):
                    hdr = {**mutopia_header(ly), **hdr}
                t["lineage"] = f"mutopia:{(hdr.get('maintainer') or hdr.get('enteredby') or 'unknown').strip()}"

    cat.cfg.update(version=1, description="Phase 1 bulk corpus (priorities 1 and 2)", sources=SOURCES,
                   report_dir="reports/bulk", results_file="bulk_results.json")
    cat.cfg["movements"].sort(key=lambda m: m["id"])
    (ROOT / "bulk").mkdir(exist_ok=True)
    (ROOT / "bulk" / "bulk.yaml").write_text(yaml.safe_dump(cat.cfg, sort_keys=False, allow_unicode=True))
    for name, rows in (("works", cat.works), ("versions", cat.versions), ("movements", cat.movements)):
        rows.sort(key=lambda r: r["id"])
        with open(ROOT / "catalogue" / f"{name}.jsonl", "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (ROOT / "reports" / "bulk").mkdir(parents=True, exist_ok=True)
    (ROOT / "reports" / "bulk" / "harvest.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    nt = sum(len(m["transcriptions"]) for m in cat.cfg["movements"])
    print(len(cat.works), "works", len(cat.cfg["movements"]), "movements", nt, "transcriptions;",
          len(log["render_failures"]), "render failures")


if __name__ == "__main__":
    main()
